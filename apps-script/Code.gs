/**
 * Fire Rescue Robot - score endpoint.
 * The GitHub Pages game posts a finished game here; this script appends it to
 * scores.json in the public leaderboard repo. The GitHub token lives in Script
 * Properties, so it is never in the page.
 */
var REPO = 'SherifAzb/fire-rescue-leaderboard';
var PATH = 'scores.json';
var API = 'https://api.github.com/repos/' + REPO + '/contents/' + PATH;
var MAX_ROWS = 300;

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function doGet() {
  return json_({ ok: true, service: 'fire-rescue-leaderboard' });
}

function doPost(e) {
  try {
    var body = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    var row = {
      name: String(body.name || '').replace(/\s+/g, ' ').trim().slice(0, 16),
      points: parseInt(body.points, 10) || 0,
      saved: parseInt(body.saved, 10) || 0,
      total: parseInt(body.total, 10) || 0,
      turns: parseInt(body.turns, 10) || 0,
      level: String(body.level || '').slice(0, 10),
      mode: String(body.mode || '').slice(0, 10),
      algo: String(body.algo || '').slice(0, 10),
      ts: Math.floor(Date.now() / 1000)
    };
    if (!row.name) { throw new Error('name is required'); }
    if (row.turns < 1 || row.turns > 300) { throw new Error('bad turn count'); }
    if (row.total < 1 || row.total > 8 || row.saved < 0 || row.saved > row.total) { throw new Error('bad score'); }
    if (row.points < 0 || row.points > 6000) { throw new Error('bad points'); }

    var cache = CacheService.getScriptCache();
    var sig = 'dup_' + Utilities.base64Encode(row.name + '|' + row.points + '|' + row.turns).slice(0, 40);
    if (cache.get(sig)) { return json_({ ok: true, duplicate: true }); }
    cache.put(sig, '1', 60);

    var token = PropertiesService.getScriptProperties().getProperty('GH_TOKEN');
    if (!token) { throw new Error('no token configured'); }

    var rows = readRows_(token);
    rows.push(row);
    if (rows.length > MAX_ROWS) { rows = rows.slice(rows.length - MAX_ROWS); }
    writeRows_(token, rows);
    return json_({ ok: true, count: rows.length, row: row });
  } catch (err) {
    return json_({ ok: false, error: String(err && err.message ? err.message : err) });
  }
}

function readRows_(token) {
  var res = UrlFetchApp.fetch(API, {
    headers: { Authorization: 'token ' + token, Accept: 'application/vnd.github+json' },
    muteHttpExceptions: true
  });
  if (res.getResponseCode() !== 200) { throw new Error('github read ' + res.getResponseCode()); }
  var data = JSON.parse(res.getContentText());
  var text = Utilities.newBlob(Utilities.base64Decode(data.content.replace(/\s/g, ''))).getDataAsString();
  var parsed = JSON.parse(text);
  return parsed.scores || [];
}

function writeRows_(token, rows) {
  var head = UrlFetchApp.fetch(API, {
    headers: { Authorization: 'token ' + token, Accept: 'application/vnd.github+json' },
    muteHttpExceptions: true
  });
  var sha = JSON.parse(head.getContentText()).sha;
  var payload = {
    message: 'score via web app',
    content: Utilities.base64Encode(JSON.stringify({ scores: rows }, null, 2)),
    sha: sha
  };
  var put = UrlFetchApp.fetch(API, {
    method: 'put',
    contentType: 'application/json',
    headers: { Authorization: 'token ' + token, Accept: 'application/vnd.github+json' },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true
  });
  var code = put.getResponseCode();
  if (code !== 200 && code !== 201) {
    throw new Error('github write ' + code + ' ' + put.getContentText().slice(0, 120));
  }
}
