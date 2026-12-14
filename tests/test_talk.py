"""Browser checks for TALK v1: after a guest moment, the guest answers back in a speech bubble,
and you can reply once more (a gracious line after a best answer, the Silver Key way after a miss).

Run: python tests/test_talk.py
Set CHROMIUM_PATH if Chromium is not installed at /usr/bin/chromium.
Shares the isolated-storage, no-network harness from test_growth.py.
"""
import unittest

import test_growth as base
import test_fun_v2 as fun

INSPECTOR = """
Object.defineProperty(window,'tkTest',{get:()=>({
 tk:TK,win:COMEDY.win,moments:GUEST_MOMENTS,es:typeof MOMENTS_ES!=='undefined'?MOMENTS_ES:[],
 open:(title)=>{const es=(typeof MOMENTS_ES!=='undefined'?MOMENTS_ES:[]).find(x=>x.en===title);
   const i=GUEST_MOMENTS.findIndex(m=>m.title===title||(es&&m.title===es.title));openGuestMoment(i,'world');return i;}
})});
"""
base.TEST_HTML = base.TEST_HTML.replace('\n})();\n</script>', '\n' + INSPECTOR + '\n})();\n</script>')

PICK = """([title, best]) => {
  const t = window.tkTest, i = t.moments.findIndex((m, k) => k < 64 && (m.title === title || t.es.find(x => x.en === title)?.title === m.title));
  const m = t.moments[i], top = Math.max(...m.choices.map(c => c[1]));
  const k = m.choices.findIndex(c => best ? c[1] >= top : c[1] < top);
  [...document.querySelectorAll('#modal-body .choices .choice')].find(b => b.innerText.includes(m.choices[k][0])).click();
  return k;
}"""


class Talk(fun.FunV2):
    def open(self, title):
        self.page.evaluate('(t) => window.tkTest.open(t)', title)
        self.page.wait_for_selector('#modal-body .choices .choice')

    def pick(self, title, best):
        return self.page.evaluate(PICK, [title, best])


class TalkData(Talk):
    def test_01_every_wrong_answer_has_its_own_reaction_in_english_and_spanish(self):
        t = self.page.evaluate('({react:window.tkTest.tk.react,winEs:window.tkTest.tk.winEs,winOwn:window.tkTest.tk.winOwn,win:window.tkTest.win,'
                               'moments:window.tkTest.moments.slice(0,64).map(m=>({title:m.title,scores:m.choices.map(c=>c[1])}))})')
        self.assertEqual(len(t['moments']), 64)
        for m in t['moments']:
            lines = t['react'].get(m['title'])
            self.assertIsNotNone(lines, m['title'])
            self.assertEqual(len(lines), len(m['scores']), m['title'])
            top = max(m['scores'])
            for score, line in zip(m['scores'], lines):
                if score >= top:
                    self.assertEqual(line, 0, f"{m['title']}: the best answer uses the win line")
                else:
                    self.assertEqual(len(line), 2, m['title'])
                    self.assertTrue(all(s.strip() for s in line), m['title'])
            self.assertTrue(m['title'] in t['win'] or m['title'] in t['winOwn'], f"{m['title']} has a best-answer line")
        self.assertEqual(set(t['win']) - set(t['winEs']), set(), 'Every best-answer line has Spanish')

    def test_02_no_bubble_before_you_choose(self):
        self.open('A cake for room who?')
        self.assertEqual(self.page.locator('#modal-body .tk-talk').count(), 0)
        self.assertNotIn('How did he know my room', self.page.locator('#modal-body').inner_text())


class TalkPlay(Talk):
    def test_01_a_miss_gets_its_own_reaction_then_you_can_try_the_silver_key_way(self):
        self.open('A cake for room who?')
        k = self.pick('A cake for room who?', best=False)
        talk = self.page.locator('#modal-body .tk-talk')
        self.assertTrue(talk.is_visible())
        self.assertIn('YOU SAID', talk.locator('.f2-said').first.inner_text())
        expected = self.page.evaluate('(k) => window.tkTest.tk.react["A cake for room who?"][k][0]', k)
        self.assertIn(expected, talk.locator('.tk-bubble.them').first.inner_text())
        self.assertEqual(talk.locator('.tk-face.other').count(), 1, 'Mrs. Calder speaks, not Bramble: no borrowed face')
        more = talk.locator('.tk-more')
        self.assertIn('Silver Key way', more.inner_text())
        more.click()
        self.assertEqual(talk.locator('.tk-more').count(), 0, 'One more reply only')
        self.assertIn('Keep the room private', talk.locator('.tk-bubble.retry').inner_text())
        self.assertIn('better than my book club', talk.locator('.tk-bubble.them').last.inner_text())
        g = self.growth()
        self.assertEqual(sum(g['pts'].values()), 1, 'Trying again is practice: the miss still counts as a miss')

    def test_02_a_best_answer_gets_the_quip_and_a_gracious_reply(self):
        self.open('Seven digits short of a key')
        self.pick('Seven digits short of a key', best=True)
        talk = self.page.locator('#modal-body .tk-talk')
        self.assertEqual(self.page.locator('#modal-body .gm-quip').count(), 1)
        self.assertIn('He forgets it every trip', talk.locator('.gm-quip').inner_text())
        talk.locator('.tk-more', has_text='Reply').click()
        mine = talk.locator('.tk-bubble.you').last.inner_text()
        replies = self.page.evaluate('window.tkTest.tk.you.guest.map(x=>x[0])')
        self.assertTrue(any(r in mine for r in replies), mine)
        self.assertEqual(talk.locator('.tk-bubble.them').count(), 2)
        self.assertEqual(talk.locator('.tk-more').count(), 0)

    def test_03_teammates_get_a_teammate_reply(self):
        self.open('Maya catches the handoff gap')
        self.pick('Maya catches the handoff gap', best=True)
        talk = self.page.locator('#modal-body .tk-talk')
        talk.locator('.tk-more').click()
        mine = talk.locator('.tk-bubble.you').last.inner_text()
        replies = self.page.evaluate('window.tkTest.tk.you.team.map(x=>x[0])')
        self.assertTrue(any(r in mine for r in replies), mine)

    def test_04_the_result_buttons_still_work(self):
        self.open('The garlic question')
        self.pick('The garlic question', best=False)
        self.page.locator('#modal-body .gm-result .action-row .primary-button').click()
        self.assertFalse(self.page.locator('#modal').evaluate('m => m.open'))
        self.assertEqual(self.errors, [])


class TalkSpanish(Talk):
    lang = 'es'

    def test_01_spanish_reactions_and_best_lines(self):
        self.open('The phone rings at 8:12 PM')
        self.pick('The phone rings at 8:12 PM', best=False)
        talk = self.page.locator('#modal-body .tk-talk')
        self.assertIn('DIJISTE', talk.locator('.f2-said').first.inner_text())
        self.assertIn('“', talk.locator('.tk-bubble.them').first.inner_text())
        first = talk.locator('.tk-bubble.them').first.inner_text()
        self.assertTrue('revisó' in first or 'Otra vez' in first, first)
        talk.locator('.tk-more', has_text='Silver Key').click()
        self.assertIn('Posiblemente por siglos', talk.locator('.tk-bubble.them').last.inner_text())
        self.assertEqual(self.errors, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
