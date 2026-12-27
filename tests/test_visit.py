"""Browser checks for SILVER KEY VISIT v1: one big goal for every shift.

- The title screen leads with the Silver Key visit card and one main "Start shift" button.
- A shift moves the fifth key, posts a Starling review, reveals a secret shopper and teases the next shift.
- Tips, gifts, clues and the career strip fold into "More from tonight".
- On the visit shift the inspector gives a verdict: pass earns the fifth key; a miss is gentle and keeps progress.
- Manor Radio reads your best Starling review.

Run: python tests/test_visit.py
Set CHROMIUM_PATH if Chromium is not installed at /usr/bin/chromium.
Shares the isolated-storage, no-network harness from test_growth.py.
"""
import json
import unittest

import test_growth as base

INSPECTOR = """
Object.defineProperty(window,'skvTest',{get:()=>({skv:structuredClone(skv),radio:livSegmentHTML({kind:'you'}),text:SKV_TEXT})});
"""
base.TEST_HTML = base.TEST_HTML.replace('\n})();\n</script>', '\n' + INSPECTOR + '\n})();\n</script>')


def seed(visit, growth=None):
    data = {'mapachez_visit_v1': json.dumps(visit)}
    if growth:
        data['mapachez_growth_v1'] = json.dumps(growth)
        data['mapachez_profile_v1'] = json.dumps({'version': 1, 'mode': 'solo', 'lang': 'en', 'hooked': True})
    return "try{if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');" + ''.join(
        f"localStorage.setItem({json.dumps(k)},{json.dumps(v)});" for k, v in data.items()) + "}}catch(e){}"


GROWN = {'version': 1, 'pts': {'trust': 70, 'care': 45, 'team': 30}, 'answers': 30, 'shifts': 6, 'seen': {}}


class Visit(base.Growth):
    def setUp(self, viewport=None, init=None):
        self.context = self.browser.new_context(viewport=viewport or {'width': 390, 'height': 844}, reduced_motion='reduce')
        if init:
            self.context.add_init_script(init)
        self.page = self.context.new_page()
        self.errors, self.requests = [], []
        self.page.on('pageerror', lambda error: self.errors.append(str(error)))
        self.page.route('**/*', self.route)
        self.page.goto(self.url)

    def reopen(self, init):
        self.context.close()
        self.setUp(init=init)

    def S(self):
        return self.page.evaluate('window.skvTest.skv')

    def play_shift(self, best=True):
        for _ in range(5):
            if self.page.locator('#modal-body .fun-rush').count():
                self.page.locator('.fun-rush-card').first.click()
            self.answer(best=best)
            self.page.locator('#modal-body .gm-result .action-row .primary-button').click()
            self.desk_break()
        self.page.wait_for_selector('.skv-pay')

    def test_01_title_leads_with_the_goal_and_one_main_button(self):
        self.page.locator('#mode-solo').click()
        self.page.keyboard.press('Escape')
        card = self.page.locator('#skv-title').inner_text()
        self.assertIn('THE SILVER KEY VISIT', card.upper())
        self.assertIn('The inspector arrives in 6 shifts', card)
        self.assertIn('Fifth key: 0% ready', card)
        self.assertIn('four Silver Keys', card, 'Delores explains the goal to a new player')
        self.assertEqual(self.page.locator('#skv-title .skv-key').count(), 5)
        q = self.page.locator('#title-quick')
        self.assertIn('Start shift 1', q.inner_text())
        box = q.bounding_box()
        self.assertLessEqual(box['y'] + box['height'], 844, 'The main button is on the first phone screen')
        self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'), 390)

    def start_fresh(self):
        self.page.locator('#mode-solo').click()
        self.page.keyboard.press('Escape')
        self.page.locator('#title-quick').click()

    def test_02_a_perfect_shift_moves_the_key_and_pays_off(self):
        self.start_fresh()
        self.play_shift(best=True)
        s = self.S()
        self.assertEqual(s['pct'], 17, '5 five-star guests (+3 each) and a happy secret shopper (+2)')
        self.assertEqual(s['left'], 5)
        self.assertEqual(s['stars'], [5, 5, 5, 5, 5])
        pay = self.page.locator('.skv-pay').inner_text()
        self.assertIn('+17% to your fifth key', pay)
        self.assertIn('5 shifts until the visit', pay)
        self.assertIn('STARLING REVIEWS', pay.upper())
        self.assertIn('SECRET SHOPPER', pay.upper())
        self.assertIn('Silver Key way', pay)
        self.assertIn('Rumor has it', pay)
        self.assertIn('5 / 5', self.page.locator('.gm-summary').inner_text())
        self.assertIn('17%', self.page.locator('.gm-summary').inner_text())
        more = self.page.locator('#skv-more')
        self.assertFalse(more.evaluate('d => d.open'), 'Extras start folded')
        self.assertTrue(more.locator('.gm-card').count(), 'The comment card is in More from tonight')
        self.assertTrue(more.locator('#cr-shift').count(), 'So is the career strip')
        buttons = self.page.locator('#shift-actions button').all_inner_texts()
        self.assertEqual(buttons, ['Done for today', 'Next shift →'])
        self.page.locator('#shift-actions .skv-next').click()
        self.page.wait_for_selector('#modal-body .choice, #modal-body .qs, #modal-body .fun-rush, #co-name')
        self.assertEqual(self.errors, [])

    def test_03_manor_card_and_radio_follow_the_goal(self):
        self.start_fresh()
        self.play_shift(best=True)
        self.page.locator('#shift-actions .secondary-button').click()
        self.assertIn('Start shift 2', self.page.locator('#title-quick').inner_text())
        self.assertIn('Starling Reviews: 5.0', self.page.locator('#skv-title').inner_text())
        radio = self.page.evaluate('window.skvTest.radio')
        self.assertIn('Starling Reviews', radio)
        self.assertIn(self.S()['best']['text'], radio.replace('&#39;', "'"))
        self.page.locator('#begin').click()
        self.page.wait_for_selector('#skv-side .skv-chk')
        self.assertIn('The inspector arrives in 5 shifts', self.page.locator('#skv-side').inner_text())
        self.assertIn('Start shift 2', self.page.locator('#growth-shift').inner_text())

    def test_04_the_visit_shift_earns_the_fifth_key(self):
        self.reopen(seed({'version': 1, 'keys': 4, 'pct': 66, 'left': 0, 'cycle': 6, 'stars': [5, 4, 5]}, GROWN))
        self.assertIn('The inspector is here tonight', self.page.locator('#skv-title').inner_text())
        self.assertIn('Start the visit shift', self.page.locator('#title-quick').inner_text())
        self.page.locator('#title-quick').click()
        self.page.wait_for_selector('#modal-body .choice, #modal-body .qs, #modal-body .fun-rush')
        self.assertIn('THE VISIT', self.page.locator('#modal-body .overline').first.inner_text().upper())
        self.play_shift(best=True)
        s = self.S()
        self.assertEqual((s['keys'], s['pct'], s['left'], s['passed'], s['visits']), (5, 0, 6, 1, 1))
        verdict = self.page.locator('.skv-verdict').inner_text()
        self.assertIn('The fifth Silver Key is ours!', verdict)
        self.assertIn('kind heart', verdict)

    def test_05_a_missed_visit_is_gentle_and_keeps_progress(self):
        self.reopen(seed({'version': 1, 'keys': 4, 'pct': 30, 'left': 0, 'cycle': 6, 'stars': [4, 3]}, GROWN))
        self.page.locator('#title-quick').click()
        self.play_shift(best=False)
        s = self.S()
        self.assertEqual((s['keys'], s['left'], s['visits'], s['passed']), (4, 3, 1, 0))
        self.assertGreaterEqual(s['pct'], 30, 'Progress is never taken away')
        verdict = self.page.locator('.skv-verdict').inner_text()
        self.assertIn('come back soon', verdict)
        self.assertIn('perfectly all right', verdict)
        self.assertIn('★★★', self.page.locator('.skv-review').inner_text(), 'A tough shift still gets a kind three-star review')

    def test_06_spanish_and_broken_saves(self):
        self.reopen("localStorage.setItem('mapachez_visit_v1','{oops');"
                    "localStorage.setItem('mapachez_profile_v1',JSON.stringify({version:1,mode:'solo',lang:'es',hooked:true}))")
        self.assertEqual(self.S()['keys'], 4)
        self.assertIn('El inspector llega en 6 turnos', self.page.locator('#skv-title').inner_text())
        self.assertIn('Empezar el turno 1', self.page.locator('#title-quick').inner_text())
        t = self.page.evaluate('window.skvTest.text')
        self.assertEqual(set(t['en']), set(t['es']), 'Every English line has a Spanish line')
        self.assertEqual(set(t['en']['reviews']), set(t['es']['reviews']))
        self.assertEqual(len(t['en']['rumors']), len(t['es']['rumors']))

    def test_07_no_real_brand_names(self):
        html = base.HTML.lower()
        for name in ('forbes', 'tripadvisor', 'yelp', 'michelin'):
            self.assertNotIn(name, html)


# Reuse the growth harness, but none of its tests.
for _name in dir(base.Growth):
    if _name.startswith('test') and _name not in Visit.__dict__:
        setattr(Visit, _name, None)

if __name__ == '__main__':
    unittest.main(verbosity=2)
