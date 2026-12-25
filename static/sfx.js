(function () {
  // the state lives either in this document (st.html) or in the parent (component frame)
  var doc = document, win = window;
  try {
    if (!doc.querySelector('[data-fr-state]') && window.parent && window.parent.document
        && window.parent.document.querySelector('[data-fr-state]')) {
      doc = window.parent.document; win = window.parent;
    }
  } catch (e) {}
  if (win.__frLive && win.__frLive.bound) { return; }
  var S = win.__frLive || (win.__frLive = { ctx: null, muted: false, last: null });
  S.bound = true;

  function unlock() {
    try {
      if (!S.ctx) {
        var AC = window.AudioContext || window.webkitAudioContext;
        if (AC) { S.ctx = new AC(); }
      }
      if (S.ctx && S.ctx.state === 'suspended') { S.ctx.resume(); }
    } catch (e) {}
  }
  ['pointerdown', 'touchstart', 'keydown', 'click'].forEach(function (ev) {
    try { doc.addEventListener(ev, unlock, true); } catch (e) {}
  });

  function tone(freq, at, dur, type, gain, sweep) {
    if (!S.ctx) return;
    var t0 = S.ctx.currentTime + at;
    var o = S.ctx.createOscillator();
    var g = S.ctx.createGain();
    o.type = type || 'sine';
    o.frequency.setValueAtTime(freq, t0);
    if (sweep) { o.frequency.exponentialRampToValueAtTime(sweep, t0 + dur); }
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(gain, t0 + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g);
    g.connect(S.ctx.destination);
    o.start(t0);
    o.stop(t0 + dur + 0.03);
  }

  var SOUNDS = {
    move: function () { tone(392, 0, 0.09, 'triangle', 0.05, 300); },
    pickup: function () { tone(523, 0, 0.08, 'sine', 0.05); tone(700, 0.07, 0.1, 'sine', 0.05); },
    rescue: function () { tone(659, 0, 0.1, 'sine', 0.06); tone(880, 0.09, 0.1, 'sine', 0.06);
                          tone(1175, 0.18, 0.18, 'sine', 0.06); },
    lost: function () { tone(300, 0, 0.35, 'sawtooth', 0.05, 90); },
    hint: function () { tone(988, 0, 0.06, 'sine', 0.035); },
    win: function () { tone(523, 0, 0.12, 'triangle', 0.06); tone(659, 0.12, 0.12, 'triangle', 0.06);
                       tone(784, 0.24, 0.12, 'triangle', 0.06); tone(1047, 0.36, 0.26, 'triangle', 0.06); },
    lose: function () { tone(392, 0, 0.2, 'triangle', 0.06, 300); tone(196, 0.18, 0.45, 'triangle', 0.06, 110); }
  };

  function play(name) {
    if (S.muted || !S.ctx) return;
    var fn = SOUNDS[name];
    if (fn) { try { fn(); } catch (e) {} }
  }

  function readState() {
    var el = doc.querySelector('[data-fr-state]');
    if (!el) return null;
    var d = el.dataset;
    return {
      turn: parseInt(d.turn, 10) || 0,
      saved: parseInt(d.saved, 10) || 0,
      lost: parseInt(d.lost, 10) || 0,
      total: parseInt(d.total, 10) || 0,
      hint: parseInt(d.hint, 10) || 0,
      over: d.over === '1',
      carry: d.carry === '1',
      muted: d.muted === '1'
    };
  }

  function check() {
    var cur = readState();
    if (!cur) return;
    S.muted = cur.muted;
    var prev = S.last;
    S.last = cur;
    if (!prev) return;
    if (cur.over && !prev.over) { play(cur.saved >= cur.total ? 'win' : 'lose'); return; }
    if (cur.saved > prev.saved) { play('rescue'); return; }
    if (cur.lost > prev.lost) { play('lost'); return; }
    if (cur.hint > prev.hint) { play('hint'); return; }
    if (cur.turn > prev.turn) { play(cur.carry !== prev.carry ? 'pickup' : 'move'); }
  }

  var timer = null;
  try {
    var obs = new MutationObserver(function () {
      clearTimeout(timer);
      timer = setTimeout(check, 40);
    });
    obs.observe(doc.body, {
      childList: true, subtree: true, attributes: true,
      attributeFilter: ['data-turn', 'data-saved', 'data-lost', 'data-over', 'data-hint',
                        'data-muted', 'data-carry']
    });
  } catch (e) {}
  setTimeout(check, 500);

  var keys = { ArrowUp: '▲', KeyW: '▲', ArrowDown: '▼', KeyS: '▼', ArrowLeft: '◀', KeyA: '◀',
               ArrowRight: '▶', KeyD: '▶', Space: '⏸', KeyX: '⏸', KeyH: 'Hint', KeyM: 'mute' };
  try {
    doc.addEventListener('keydown', function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
      var t = e.target, tag = ((t && t.tagName) || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select' || (t && t.isContentEditable)) return;
      var label = keys[e.code];
      if (!label) return;
      var hit = Array.prototype.slice.call(doc.querySelectorAll('button')).filter(function (b) {
        var txt = (b.innerText || '').trim();
        if (label === 'mute') return txt === '🔊' || txt === '🔇';
        return txt === label && !b.disabled;
      });
      if (!hit.length) return;
      e.preventDefault();
      e.stopPropagation();
      hit[hit.length - 1].click();
    }, true);
  } catch (e) {}
})();
