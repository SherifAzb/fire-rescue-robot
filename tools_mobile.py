"""Mobile (iPhone 13) screenshots of the local app - dev tool, not part of the game."""

import sys
import time

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8530/'
OUT = '/workspace/fire-rescue-robot/screenshots'
IPHONE = {'width': 390, 'height': 844}
UA = ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 '
      '(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # --- iPhone 13, exact viewport
    page = browser.new_page(viewport=IPHONE, device_scale_factor=3, is_mobile=True,
                            has_touch=True, user_agent=UA)
    page.goto(URL, wait_until='networkidle', timeout=60000)
    page.wait_for_selector('.fr-board', timeout=60000)
    time.sleep(4)
    metrics = page.evaluate("""() => ({
        scrollWidth: document.documentElement.scrollWidth,
        innerWidth: window.innerWidth,
        board: (() => { const b = document.querySelector('.fr-board');
                        const r = b.getBoundingClientRect();
                        return {w: Math.round(r.width), h: Math.round(r.height)}; })(),
        cell: (() => { const c = document.querySelector('.fr-cell');
                       const r = c.getBoundingClientRect();
                       return {w: Math.round(r.width * 10) / 10, fs: getComputedStyle(c).fontSize}; })()
    })""")
    print('metrics', metrics)
    pos = page.evaluate('''() => {
        const out = {};
        const find = (t) => [...document.querySelectorAll('button')].find(b => b.innerText.trim() === t);
        ['▲','◀','⏸','▶','▼','Hint','Restart','New map'].forEach(t => {
            const b = find(t); if (b) { const r = b.getBoundingClientRect();
                out[t] = {top: Math.round(r.top), bottom: Math.round(r.bottom)}; }
        });
        return out;
    }''')
    print('button positions', pos)
    page.screenshot(path=f'{OUT}/mobile-top.png')

    # tap the down arrow twice with a finger
    page.get_by_role('button', name='▼').tap()
    time.sleep(1.6)
    page.get_by_role('button', name='▼').tap()
    time.sleep(2.2)
    page.screenshot(path=f'{OUT}/mobile-play.png')

    # whole page in one tall shot (same width, taller viewport)
    tall = browser.new_page(viewport={'width': 390, 'height': 1900}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, user_agent=UA)
    tall.goto(URL, wait_until='networkidle', timeout=60000)
    tall.wait_for_selector('.fr-board', timeout=60000)
    time.sleep(4)
    print('tall metrics', tall.evaluate(
        "() => ({scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth})"))
    tall.screenshot(path=f'{OUT}/mobile-full.png')

    # desktop sanity check
    desk = browser.new_page(viewport={'width': 1280, 'height': 1120}, device_scale_factor=2)
    desk.goto(URL, wait_until='networkidle', timeout=60000)
    desk.wait_for_selector('.fr-board', timeout=60000)
    time.sleep(4)
    desk.screenshot(path=f'{OUT}/desktop.png')
    browser.close()
print('done')
