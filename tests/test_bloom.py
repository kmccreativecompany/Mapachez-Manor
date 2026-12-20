"""Checks for BLOOM v1: flowering hedges, fairy lights, arch vines, lighter dusk and drifting motes.

Run: python tests/test_bloom.py
Set CHROMIUM_PATH if Chromium is not installed at /usr/bin/chromium.
"""
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import threading
import unittest

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'index.html').read_text(encoding='utf-8')
BLOOM = HTML[HTML.index('/* BLOOM v1'):HTML.index('function windowLight(g,x){')]
INSPECTOR = "window.bloomTest={paintHedges,paintFairyLights,archVine,bloomMotes,fairyBulbs,rooms};"
TEST_HTML = HTML.replace('\n})();\n</script>', '\n' + INSPECTOR + '\n})();\n</script>')


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Bloom(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(ROOT)))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}/index.html'
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH', '/usr/bin/chromium'), headless=True, args=['--no-sandbox'])

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce')
        self.context.add_init_script("try{localStorage.setItem('mapachez_profile_v1',JSON.stringify({version:1,mode:'solo',lang:'en',hooked:true}));localStorage.setItem('mapachez_nights_v1',JSON.stringify({all:true,seen:10,fresh:[]}))}catch(e){}")
        self.page = self.context.new_page()
        self.errors = []
        self.page.on('pageerror', lambda error: self.errors.append(str(error)))
        self.page.route('**/*', self.route)
        self.page.goto(self.url)

    def route(self, route):
        if route.request.url == self.url:
            route.fulfill(status=200, content_type='text/html', body=TEST_HTML)
        elif route.request.url.startswith(f'http://127.0.0.1:{self.server.server_port}/'):
            route.continue_()
        else:
            route.abort()

    def tearDown(self):
        errors = self.errors[:]
        self.context.close()
        self.assertEqual(errors, [], 'Uncaught browser errors')

    def test_01_drawn_with_code_only(self):
        self.assertNotIn('data:image', BLOOM, 'Bloom is drawn with code, never pictures')
        self.assertNotIn('new Image', BLOOM)
        self.assertLess(len(BLOOM.encode('utf-8')), 8_000, 'Bloom stays small')

    def test_02_hedges_lights_and_vines_are_in_the_cached_layer(self):
        layer = HTML[HTML.index('if(!this.layer||this.layerK'):HTML.index('this.layer=o;this.layerK')]
        grounds = HTML[HTML.index('function paintGrounds(g){'):HTML.index('function windowLight(g,x){')]
        self.assertIn('paintHedges(g)', grounds)
        self.assertIn('archVine(g,', layer)
        self.assertIn('paintFairyLights(g)', layer)
        self.assertIn('rooms.forEach((x,i)=>room(', layer, 'Reorganize, never remove: the rooms are still painted')

    def test_03_lighter_dusk_and_bulb_glow_live_in_the_shade_cache(self):
        light = HTML[HTML.index('  light(c,time,calm){'):HTML.index('this.shade=o;')]
        self.assertIn("rgba(14,24,44,.17)", light, 'Dusk is lighter so the candy colours pop')
        self.assertNotIn("rgba(14,24,44,.24)", light)
        self.assertIn('fairyBulbs()', light, 'Fairy-light glow is baked into the cached shade')

    def test_04_motes_only_with_motion_and_everything_draws(self):
        self.assertIn('if(!calm)bloomMotes(c,time);', HTML, 'Motes rest when reduced motion is on')
        ok = self.page.evaluate("""(()=>{const {paintHedges,paintFairyLights,archVine,bloomMotes,fairyBulbs,rooms}=window.bloomTest;const o=document.createElement('canvas');o.width=1280;o.height=800;const g=o.getContext('2d');
          paintHedges(g);paintFairyLights(g);for(const x of rooms)archVine(g,x,'#f3c6d3');for(let t=0;t<5000;t+=700)bloomMotes(g,t);
          const m=g.getTransform();return m.a===1&&m.e===0&&fairyBulbs().length>40;})()""")
        self.assertTrue(ok)
        self.page.locator('#begin').click()
        self.page.wait_for_timeout(1200)

    def test_05_festival_path_stays_open(self):
        clear = self.page.evaluate("""(()=>{const {paintHedges,paintFairyLights,archVine,bloomMotes,fairyBulbs,rooms}=window.bloomTest;const o=document.createElement('canvas');o.width=1280;o.height=800;const g=o.getContext('2d');
          paintHedges(g);const d=g.getImageData(240,772,1,1).data;return d[3]===0;})()""")
        self.assertTrue(clear, 'No hedge across the festival path')


if __name__ == '__main__':
    unittest.main()
