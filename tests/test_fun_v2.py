"""Browser checks for FUN v2: real choices (no answer shown before you pick), the felt answer
("You said", standard reveal) and the 10-second desk break inside calm quick shifts.

Run: python tests/test_fun_v2.py
Set CHROMIUM_PATH if Chromium is not installed at /usr/bin/chromium.
Shares the isolated-storage, no-network harness from test_growth.py.
"""
import json
import unittest

import test_growth as base

INSPECTOR = """
Object.defineProperty(window,'f2Test',{get:()=>({
 moments:GUEST_MOMENTS,growth:structuredClone(growth),tips:joy.tips,
 open:(title)=>openGuestMoment(GUEST_MOMENTS.findIndex(m=>m.title===title),'world'),
 quote:()=>quoteScene(),order:()=>orderScene(),brief:()=>act('brief'),desk:()=>desk()
})});
"""
base.TEST_HTML = base.TEST_HTML.replace('\n})();\n</script>', '\n' + INSPECTOR + '\n})();\n</script>')


def growth_save(shifts=0):
    return {'version': 1, 'pts': {'trust': 0, 'care': 0, 'team': 0}, 'seen': {}, 'answers': shifts * 5, 'run': 0, 'bestRun': 0,
            'missRun': 0, 'nights': {'last': '', 'count': 0, 'best': 0}, 'pins': {}, 'shifts': shifts, 'perfect': 0,
            'story': {}, 'flags': {}, 'look': 'house'}


class FunV2(base.Growth):
    seed = {}
    lang = 'en'
    viewport = {'width': 390, 'height': 844}

    def setUp(self):
        self.context = self.browser.new_context(viewport=self.viewport, reduced_motion='reduce')
        seed = {'mapachez_profile_v1': {'version': 1, 'mode': 'solo', 'lang': self.lang, 'hooked': True},
                'mapachez_nights_v1': {'all': True, 'seen': 10, 'fresh': []}, **self.seed}
        self.context.add_init_script('try{if(!sessionStorage.getItem("seeded")){sessionStorage.setItem("seeded","1");'
                                     + ''.join(f'localStorage.setItem({json.dumps(k)},{json.dumps(json.dumps(v))});' for k, v in seed.items())
                                     + '}}catch(e){}')
        self.page = self.context.new_page()
        self.errors, self.requests = [], []
        self.page.on('pageerror', lambda error: self.errors.append(str(error)))
        self.page.route('**/*', self.route)
        self.page.goto(self.url)


class NoSpoilers(FunV2):
    def test_01_story_choice_hides_the_standard_until_you_choose(self):
        self.page.locator('#begin').click()
        self.page.wait_for_selector('#growth-shift')
        self.page.evaluate('window.f2Test.brief()')
        self.page.evaluate('window.f2Test.order()')
        body = self.page.locator('#modal-body')
        self.assertEqual(body.locator('.choice small').count(), 0, 'Spoken answers carry no hint line')
        body.locator('.choice', has_text='may I confirm').click()
        self.assertIn('A question worth asking', self.page.locator('#modal-heading').inner_text())
        self.assertEqual(body.locator('.sk-card').count(), 0, 'The standard waits until you choose')
        self.assertNotIn('A specific time you can keep', body.inner_text())
        body.locator('.choice', has_text='twenty-five minutes').click()
        kept = body.locator('.f2-reveal.kept')
        self.assertIn('THE STANDARD YOU JUST KEPT', kept.inner_text())
        self.assertIn('Quote a time, then beat it', kept.inner_text())

    def test_02_a_miss_shows_the_standard_with_the_coaching(self):
        self.page.locator('#begin').click()
        self.page.wait_for_selector('#growth-shift')
        self.page.evaluate('window.f2Test.quote()')
        body = self.page.locator('#modal-body')
        body.locator('.choice', has_text='shortly').click()
        self.assertTrue(body.locator('.inline-error').is_visible())
        self.assertIn('Quote a time, then beat it', body.locator('.f2-reveal.missed').inner_text())

    def test_03_quick_shift_title_stays_plain_until_the_answer(self):
        self.page.evaluate("window.f2Test.open('Juniper hears the unsaid thing')")
        head = self.page.locator('#modal-heading')
        self.assertEqual(head.inner_text(), 'Juniper wants something to do')
        self.page.locator('#modal-body .choice', has_text='Sunrise Porch').click()
        self.page.wait_for_selector('#modal-body .gm-result')
        self.assertEqual(head.inner_text(), 'Juniper hears the unsaid thing')
        said = self.page.locator('#modal-body .f2-said')
        self.assertIn('YOU SAID', said.inner_text())
        self.assertIn('Sunrise Porch', said.inner_text())
        self.assertIn('best', said.get_attribute('class'))


class DeskBreak(FunV2):
    seed = {'mapachez_growth_v1': growth_save(shifts=1)}

    def test_01_second_shift_has_one_desk_game_and_it_pays_tips(self):
        tips = self.page.evaluate('window.f2Test.tips')
        self.page.locator('#title-quick').click()
        self.page.locator('#rota-0').click()
        for n in range(5):
            if n == 3:
                desk = self.page.locator('#modal-body .f2-desk')
                self.assertTrue(desk.is_visible(), 'The desk break comes before guest 4')
                self.assertIn('DESK BREAK', desk.inner_text())
                self.assertIn('Key cards', desk.inner_text())
                self.assertIn('ROOMING LIST', desk.inner_text())
                box = self.page.locator('#modal-body .f2-opts').bounding_box()
                self.assertLessEqual(box['x'] + box['width'], 390, 'Keys fit a phone')
                self.desk_break()
            self.answer(best=True)
            self.page.locator('#modal-body .gm-result .action-row .primary-button').click()
        self.page.get_by_role('button', name='Front desk to verify', exact=False).click()
        self.page.wait_for_selector('.gm-summary')
        save = json.loads(self.page.evaluate("localStorage.getItem('mapachez_deskbreak_v1')"))
        self.assertEqual(save['played'], 1)
        self.assertGreater(self.page.evaluate('window.f2Test.tips'), tips)



class DeskTurns(FunV2):
    seed = {'mapachez_growth_v1': growth_save(shifts=1), 'mapachez_deskbreak_v1': {'played': 1, 'speedy': 0, 'perfect': 0}}

    def test_02_games_take_turns_and_a_wrong_tap_is_gentle(self):
        self.page.locator('#title-quick').click()
        self.page.locator('#rota-0').click()
        for _ in range(3):
            self.answer(best=True)
            self.page.locator('#modal-body .gm-result .action-row .primary-button').click()
        self.assertIn('Luggage tags', self.page.locator('#modal-body .f2-desk').inner_text())
        wrong = self.page.locator('#modal-body .f2-opt', has_text='Room')
        wrong.click()
        self.assertIn('no room number', self.page.locator('#modal-body .f2-hint').inner_text())
        self.assertTrue(wrong.is_disabled())
        self.desk_break()
        self.assertTrue(self.page.locator('#modal-body .choice').first.is_visible(), 'Back to the guests')


class FirstShift(FunV2):
    def test_01_the_first_quick_shift_stays_simple(self):
        self.page.locator('#title-quick').click()
        self.page.locator('#rota-0').click()
        for _ in range(5):
            self.assertEqual(self.page.locator('#modal-body .f2-desk').count(), 0)
            self.answer(best=True)
            self.page.locator('#modal-body .gm-result .action-row .primary-button').click()
        self.page.get_by_role('button', name='Front desk to verify', exact=False).click()
        self.page.wait_for_selector('.gm-summary')


class Spanish(FunV2):
    lang = 'es'
    seed = {'mapachez_growth_v1': growth_save(shifts=1), 'mapachez_deskbreak_v1': {'played': 2, 'speedy': 0, 'perfect': 0}}

    def test_01_wake_up_desk_break_speaks_spanish(self):
        self.page.locator('#title-quick').click()
        self.page.locator('#rota-0').click()
        for _ in range(3):
            self.page.wait_for_selector('#modal-body .choice, #modal-body .qs')
            if not self.shape_step():
                self.page.locator('#modal-body .choice').first.click()
            self.page.locator('#modal-body .gm-result .action-row .primary-button').click()
        text = self.page.locator('#modal-body .f2-desk').inner_text()
        self.assertIn('Llamadas de despertador', text)
        self.assertIn('a. m.', text)


class StorySnags(FunV2):
    def test_01_story_question_shows_its_first_answer_on_a_phone(self):
        self.page.locator('#begin').click()
        self.page.wait_for_selector('#growth-shift')
        self.page.evaluate('window.f2Test.brief()')
        self.page.evaluate('window.f2Test.order()')
        self.page.wait_for_timeout(200)
        fits = self.page.evaluate("""() => document.querySelector('#modal-body .choices .choice').getBoundingClientRect().bottom
            <= document.getElementById('modal').getBoundingClientRect().bottom""")
        self.assertTrue(fits, 'The first answer is visible without scrolling')
        self.assertIn('two spoons', self.page.locator('#modal-body').inner_text(), 'Nothing is cut')

    def test_02_desk_offers_the_record_the_next_step_promised(self):
        self.page.locator('#begin').click()
        self.page.wait_for_selector('#growth-shift')
        self.page.evaluate('window.f2Test.brief()')
        self.page.evaluate('window.f2Test.order()')
        self.page.locator('#modal-body .choice', has_text='may I confirm').click()
        self.page.locator('#modal-body .choice', has_text='twenty-five minutes').click()
        self.assertIn('REVIEW ROOM 203', self.page.locator('#modal-body .next-step').inner_text().upper())
        self.page.evaluate('window.f2Test.desk()')
        self.page.locator('#modal-body .choice', has_text='Review Room 203’s record').click()
        self.assertIn('Record the sesame allergy', self.page.locator('#modal-body').inner_text())


class FairLengths(unittest.TestCase):
    def test_01_always_tapping_the_longest_answer_is_no_better_than_chance(self):
        import test_answers as fair
        third = len(fair.MOMENTS) // 3 + 1
        for name, texts in (('English', fair.ENGLISH), ('Spanish', fair.ESPANOL)):
            self.assertLessEqual(fair.strategy_wins(texts, fair.LONGEST), third, name)


for name in [n for n in dir(base.Growth) if n.startswith('test_')]:
    for cls in (FunV2, NoSpoilers, DeskBreak, DeskTurns, FirstShift, Spanish, StorySnags):
        setattr(cls, name, None)

if __name__ == '__main__':
    unittest.main(verbosity=2)
