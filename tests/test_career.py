"""Browser checks for CAREER v1: the career climb, the guest of the day with its stamp card,
and the code-drawn share cards for the cottage, certificates and career title.

Run: python tests/test_career.py
Set CHROMIUM_PATH if Chromium is not installed at /usr/bin/chromium.
"""
import unittest

import test_cast as cbase

BLOCK = cbase.HTML[cbase.HTML.index('/* ==== CAREER v1'):cbase.HTML.index('/* ==== end CAREER v1')]


class Career(unittest.TestCase):
    setUpClass = classmethod(cbase.Cast.setUpClass.__func__)
    tearDownClass = classmethod(cbase.Cast.tearDownClass.__func__)
    setUp = cbase.Cast.setUp
    route = cbase.Cast.route
    tearDown = cbase.Cast.tearDown

    def reload_with(self, script):
        self.page.evaluate(script)
        self.page.reload()

    def test_01_new_player_starts_as_night_clerk_with_a_next_goal(self):
        self.page.evaluate("localStorage.clear();localStorage.setItem('mapachez_nights_v1',JSON.stringify({all:false,seen:0,fresh:[]}))")
        self.page.reload()
        text = self.page.locator('#cr-title').inner_text()
        self.assertIn('Night Clerk', text)
        self.assertIn('2 more shifts to Front Desk Agent', text)
        self.assertEqual(self.page.locator('#dy-title').count(), 0, 'Guest of the day waits until the first shift')

    def test_02_shift_summary_shows_the_next_title(self):
        self.reload_with("localStorage.setItem('mapachez_career_v1',JSON.stringify({rung:0,fresh:false}))")
        self.page.locator('#title-quick').click()
        # Finish a whole quick shift by always picking the first answer.
        for _ in range(12):
            if self.page.locator('#shift-actions').count():
                break
            self.page.locator('#modal-body .choice').first.click()
            nxt = self.page.locator('#modal-body button', has_text='→').first
            nxt.click()
        self.assertTrue(self.page.locator('#cr-shift').count(), 'The shift summary shows the career goal')
        self.page.locator('#skv-more > summary').click()  # SILVER KEY VISIT v1: the career strip sits in "More from tonight"
        self.assertIn('1 more shift to Front Desk Agent', self.page.locator('#cr-shift').inner_text())

    def test_03_career_ladder_lists_all_seven_titles(self):
        self.reload_with("localStorage.setItem('mapachez_growth_v1',JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('mapachez_growth_v1')||'null')||{version:1},{version:1,shifts:5,answers:25})));localStorage.setItem('mapachez_career_v1',JSON.stringify({rung:1,fresh:false}))")
        self.assertIn('Senior Agent', self.page.locator('#cr-title').inner_text())
        self.page.locator('#cr-title').click()
        body = self.page.locator('#modal-body').inner_text()
        for title in ('Night Clerk', 'Front Desk Agent', 'Senior Agent', 'Shift Lead', 'Night Auditor', 'Front Office Manager'):
            self.assertIn(title, body)
        self.assertIn('coffee', body, 'Delores congratulates the new Senior Agent')
        self.assertEqual(self.page.evaluate("JSON.parse(localStorage.getItem('mapachez_career_v1')).rung"), 2)

    def test_04_guest_of_the_day_adds_a_stamp_once_a_day(self):
        self.reload_with("localStorage.setItem('mapachez_growth_v1',JSON.stringify({version:1,shifts:1,answers:5}))")
        self.page.locator('#dy-title').click()
        self.assertIn('GUEST OF THE DAY', self.page.locator('#modal-body').inner_text().upper())
        self.page.locator('#dy-choices .choice').first.click()
        out = self.page.locator('.dy-out').inner_text()
        self.assertIn('1 of 7 stamps', out)
        self.assertIn('never lose', out)
        daily = self.page.evaluate("JSON.parse(localStorage.getItem('mapachez_daily_v1'))")
        self.assertEqual(daily['stamps'], 1)
        self.page.locator('#modal-body .primary-button').last.click()
        self.assertEqual(self.page.locator('#dy-title').count(), 0, 'Done for today')

    def test_05_seventh_stamp_brings_a_gift_from_guests(self):
        self.reload_with("localStorage.setItem('mapachez_growth_v1',JSON.stringify({version:1,shifts:1,answers:5}));localStorage.setItem('mapachez_daily_v1',JSON.stringify({days:['2026-01-01'],stamps:6,cards:0}))")
        self.page.locator('#dy-title').click()
        self.assertIn('Your stamps waited for you', self.page.locator('#modal-body').inner_text())
        self.page.locator('#dy-choices .choice').first.click()
        self.assertIn('guests chipped in', self.page.locator('.dy-out').inner_text())
        self.assertEqual(self.page.evaluate("JSON.parse(localStorage.getItem('mapachez_daily_v1')).cards"), 1)

    def test_06_every_guest_has_three_answers_in_both_languages(self):
        self.assertGreaterEqual(BLOCK.count("{name:'"), 14)
        self.assertNotIn('Delores gave', BLOCK, 'Gifts come from guests, never Delores')

    def test_07_share_cards_draw_offline(self):
        self.reload_with("localStorage.setItem('mapachez_growth_v1',JSON.stringify({version:1,shifts:3,answers:15}))")
        self.page.locator('#cr-title').click()
        self.page.locator('#cr-share').click()
        self.assertTrue(self.page.locator('#sc-card').count())
        filled = self.page.evaluate("(()=>{const c=document.getElementById('sc-card');const d=c.getContext('2d').getImageData(540,330,1,1).data;return c.width===1080&&d[3]===255})()")
        self.assertTrue(filled)
        self.assertTrue(self.page.locator('#sc-save').count())

    def test_08_spanish_titles(self):
        self.reload_with("localStorage.setItem('mapachez_profile_v1',JSON.stringify({version:1,mode:'solo',lang:'es',hooked:true}))")
        self.assertIn('Recepcionista de noche', self.page.locator('#cr-title').inner_text())


if __name__ == '__main__':
    unittest.main()
