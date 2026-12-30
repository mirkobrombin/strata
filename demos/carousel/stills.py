#!/usr/bin/env python3
"""Draws the still pictures of the cards into page/stills: one for each card in each look.

usage: stills.py PAGE    PAGE is the folder that tools/web built. Needs Playwright and a browser with a graphics card.
BROWSER is the path of the browser, and ARGS what it gets."""
import base64, functools, http.server, os, pathlib, sys, threading
from playwright.sync_api import sync_playwright

page_folder, out = sys.argv[1], pathlib.Path(__file__).parent / 'page' / 'stills'
out.mkdir(exist_ok=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_): pass


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=page_folder))
threading.Thread(target=server.serve_forever, daemon=True).start()
# Draws until nothing changes and the picture is fine, then takes it before the browser clears it.
TAKE = '''async ([card, look]) => {
    const view = document.getElementById('view')
    carousel.fit(view.width = 2160, view.height = 1200, 1)
    carousel.dress(look)
    carousel.turn(card - carousel.tell(0), 0)
    for (let i = 0; i < 620; i++) {
        carousel.step(view.width / view.height, 0.016)
        if (i > 550 || i % 16 === 0) { carousel.draw(); await new Promise(requestAnimationFrame) }
    }
    carousel.draw()
    return view.toDataURL('image/webp', 0.82).split(',')[1]
}'''
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('BROWSER'), args=os.environ.get('ARGS', '').split())
    page = browser.new_page(viewport={'width': 1080, 'height': 600})
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    page.wait_for_function('window.carousel', timeout=60000)
    # The page draws nothing by itself from here on.
    page.evaluate('() => { postMessage({ show: false }, location.origin); carousel.turn(0, 0); carousel.point(0, 9) }')
    page.wait_for_timeout(300)
    for look in range(4):
        for card in range(7):
            picture = base64.b64decode(page.evaluate(TAKE, [card, look]))
            (out / f'{card}-{look}.webp').write_bytes(picture)
            print(card, look, len(picture), flush=True)
    browser.close()
