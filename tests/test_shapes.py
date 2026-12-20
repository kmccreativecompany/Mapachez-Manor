"""Browser checks for QUESTION SHAPES v1: sort it, put it in order, spot the slip and the timed "who can help?".

Run: python tests/test_shapes.py
Set CHROMIUM_PATH if Chromium is not installed at /usr/bin/chromium.
Shares the isolated-storage, no-network harness from test_growth.py.
"""
import json
import unittest

import test_growth as base
from test_fun_v2 import FunV2, growth_save

SHAPES = """
Object.defineProperty(window,'qsTest',{get:()=>({qs:structuredClone(qs),run:qsRun,
 open:(kind,n)=>qsOpen('world',{kind,set:QS[kind].sets[n||0]}),
 sets:Object.fromEntries(Object.entries(QS).map(([k,v])=>[k,v.sets.length])),tips:joy.tips,help:()=>openGuestMoment(),growth:structuredClone(growth)})});
"""
base.TEST_HTML = base.TEST_HTML.replace('\n})();\n</script>', '\n' + SHAPES + '\n})();\n</script>')


class Shapes(FunV2):
    seed = {'mapachez_growth_v1': growth_save(shifts=1)}

    def enter_manor(self):
        self.page.locator('#begin').click()
        self.page.wait_for_selector('#growth-shift')

    def solve(self):
        for _ in range(40):
            if self.page.locator('#modal-body .qs-done').count():
                return
            self.page.evaluate('window.qsTestStep()')
            self.page.wait_for_timeout(150)
        self.fail('Shape never finished')

    def fits_phone(self, selector):
        for box in [self.page.locator(selector).nth(k).bounding_box() for k in range(self.page.locator(selector).count())]:
            self.assertLessEqual(box['x'] + box['width'], 391, selector + ' fits a phone')
            self.assertGreaterEqual(box['height'], 40, selector + ' is big enough to tap')


class SecondShift(Shapes):
    def test_01_guest_three_of_a_calm_second_shift_is_a_new_shape(self):
        tips = self.page.evaluate('window.qsTest.tips')
        self.page.locator('#title-quick').click()
        for n in range(5):
            if n == 2:
                qs = self.page.locator('#modal-body .qs')
                self.assertTrue(qs.is_visible(), 'Guest 3 is a new kind of question')
                self.assertEqual(qs.get_attribute('data-kind'), 'sort', 'The first one is Sort it')
                self.assertIn('GUEST 3 OF 5', qs.inner_text())
                self.assertIn('SORT IT', qs.inner_text())
                self.assertEqual(self.page.locator('#modal-body .choice').count(), 0, 'No pick-the-best-reply list here')
                self.fits_phone('#modal-body .qs-bin')
            self.answer(best=True)
            self.next_button()
        self.page.wait_for_selector('.gm-summary')
        self.assertIn('5 / 5', self.page.locator('.gm-summary').inner_text(), 'A perfect shape counts as a best answer')
        save = json.loads(self.page.evaluate("localStorage.getItem('mapachez_shapes_v1')"))
        self.assertEqual(save['played'], 1)
        self.assertEqual(save['perfect'], 1)
        self.assertGreater(self.page.evaluate('window.qsTest.tips'), tips)


class FirstShift(Shapes):
    seed = {}

    def test_01_the_very_first_shift_stays_classic(self):
        self.page.locator('#title-quick').click()
        for _ in range(5):
            self.assertEqual(self.page.locator('#modal-body .qs').count(), 0)
            self.answer(best=True)
            self.page.locator('#modal-body .gm-result .action-row .primary-button').click()
        self.page.wait_for_selector('.gm-summary')


class TakeTurns(Shapes):
    seed = {'mapachez_growth_v1': growth_save(shifts=1), 'mapachez_shapes_v1': {'played': 1, 'perfect': 0, 'since': 0, 'next': {'sort': 1}}}

    def test_01_shapes_take_turns_in_quick_shifts(self):
        self.page.locator('#title-quick').click()
        for _ in range(2):
            self.answer(best=True)
            self.next_button()
        self.assertEqual(self.page.locator('#modal-body .qs').get_attribute('data-kind'), 'order')


class Sort(Shapes):
    def test_01_a_wrong_bin_is_gentle_and_the_why_is_shown(self):
        self.enter_manor()
        self.page.evaluate("window.qsTest.open('sort',0)")
        card = self.page.locator('#modal-body .qs-card').inner_text()
        privacy = 'room' in card.lower() or 'checked in' in card.lower()
        wrong = self.page.locator('#modal-body .qs-bin').nth(0 if privacy else 1)
        wrong.click()
        self.assertTrue(wrong.is_disabled())
        self.assertIn('Facts about a guest', self.page.locator('#modal-body .qs-hint').inner_text())
        self.solve()
        done = self.page.locator('#modal-body .qs-done').inner_text()
        self.assertIn('4 of 5 right the first time', done)
        self.assertIn('take a message', done)
        self.assertIn('GUEST TRUST +6', done)


class Order(Shapes):
    def test_01_steps_fill_the_numbered_list(self):
        self.enter_manor()
        self.page.evaluate("window.qsTest.open('order',0)")
        self.fits_phone('#modal-body .qs-step')
        self.page.locator('#modal-body .qs-step', has_text='Hand over the keys').click()
        self.assertIn('keys always come last', self.page.locator('#modal-body .qs-hint').inner_text())
        self.page.locator('#modal-body .qs-step', has_text='Welcome her').click()
        self.assertIn('Welcome her by name', self.page.locator('#modal-body .qs-slots li').first.inner_text())
        self.page.wait_for_timeout(50)
        self.solve()
        self.assertIn('area code', self.page.locator('#modal-body .qs-done').inner_text())


class Slip(Shapes):
    def test_01_spot_the_room_number_said_out_loud(self):
        self.enter_manor()
        self.page.evaluate("window.qsTest.open('slip',1)")
        self.page.locator('#modal-body .qs-part', has_text='Breakfast').click()
        self.assertIn('That part is fine', self.page.locator('#modal-body .qs-hint').inner_text())
        self.page.locator('#modal-body .qs-part', has_text='203').click()
        self.assertIn('key folder', self.page.locator('#modal-body .qs-fix').inner_text())
        self.page.wait_for_selector('#modal-body .qs-done')
        self.assertIn('0 of 1', self.page.locator('#modal-body .qs-done').inner_text())

    def test_02_do_not_disturb_means_text_first(self):
        self.enter_manor()
        self.page.evaluate("window.qsTest.open('slip',2)")
        self.page.locator('#modal-body .qs-part', has_text='Call the room').click()
        self.assertIn('Text first', self.page.locator('#modal-body .qs-fix').inner_text())


class Route(Shapes):
    def test_01_four_calls_four_teams_with_an_optional_candle(self):
        self.enter_manor()
        self.page.evaluate("window.qsTest.open('route',0)")
        self.assertEqual(self.page.locator('#modal-body .qs-team').count(), 4)
        self.fits_phone('#modal-body .qs-team')
        self.assertEqual(self.page.locator('#modal-body .qs-time').count(), 1, 'Candle timer shows unless relaxed')
        self.solve()
        done = self.page.locator('#modal-body .qs-done').inner_text()
        self.assertIn('4 of 4', done)
        self.assertIn('Speedy', done)
        self.assertIn('TEAMWORK +10', done)


class World(Shapes):
    def test_01_every_third_extra_guest_in_the_manor_is_a_shape(self):
        self.enter_manor()
        seen = []
        for _ in range(3):
            self.page.evaluate('window.qsTest.help()')
            seen.append(self.page.locator('#modal-body .qs').count())
        self.assertEqual(seen, [0, 0, 1])
        self.assertIn('A GUEST NEEDS A HAND', self.page.locator('#modal-body .qs').inner_text())
        self.solve()
        self.assertTrue(self.page.locator('#modal-body .qs-done button', has_text='Help another guest').is_visible())


class Spanish(Shapes):
    lang = 'es'

    def test_01_shapes_speak_spanish(self):
        self.enter_manor()
        for kind, word in [('sort', 'CLASIFICA'), ('order', 'ORDENA'), ('slip', 'ENCUENTRA EL ERROR'), ('route', '¿QUIÉN AYUDA?')]:
            self.page.evaluate(f"window.qsTest.open('{kind}',0)")
            text = self.page.locator('#modal-body .qs').inner_text()
            self.assertIn(word, text)
            self.solve()
            self.assertIn('POR QUÉ IMPORTA', self.page.locator('#modal-body .qs-done').inner_text())


if __name__ == '__main__':
    unittest.main()
