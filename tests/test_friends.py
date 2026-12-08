"""Browser checks for FRIENDS v1: friendship hearts, Delores's running jokes, hidden notes and break room mysteries.

Run: python tests/test_friends.py
Set CHROMIUM_PATH if Chromium is not installed at /usr/bin/chromium.
Shares the isolated-storage, no-network harness from test_growth.py.
"""
import re
import unittest

import test_growth as base

INSPECTOR = """
Object.defineProperty(window,'frTest',{get:()=>({
 friends:structuredClone(friends),tips:joy.tips,pins:Object.keys(growth.pins),text:FRIENDS_TEXT,ids:FR_IDS,
 around:d=>{frDayOverride=d||null;return frAround();},
 play:()=>{state.flags.briefed=true;state.phase='playing';return world.options.extras().map(e=>e.id);},
 extras:()=>world.options.extras().map(e=>e.id),
 at:(x,y)=>{state.player.x=x;state.player.y=y;return world.options.extras().map(e=>e.id);},
 notes:()=>FRT.notes.map(n=>FR_NOTE_SPOTS[n.spot]),
 walkable:()=>[...Object.values(FR_SPOTS),FR_DELORES,FR_BOARD,...Object.values(FR_NOTE_SPOTS),...Object.values(FR_CLUE_SPOTS)].every(p=>world.walkable(p.x,p.y)),
 body:()=>document.getElementById('modal-body').innerText,
 go:id=>interact(id),close:()=>closeModal(),book:()=>openFriendsBook()
})});
"""
base.TEST_HTML = base.TEST_HTML.replace('\n})();\n</script>', '\n' + INSPECTOR + '\n})();\n</script>')
SLANG = re.compile(r"\b(yep|yeah|okay|ok|sure|alright|no problem|you guys|gonna)\b", re.I)
DAYS = ['2026-12-0%d' % d for d in range(1, 8)]


class Friends(base.Growth):
    """Reuses the growth harness but none of its tests."""

    def F(self):
        return self.page.evaluate('window.frTest')

    def ev(self, js):
        return self.page.evaluate(js)

    def enter(self):
        self.page.locator('#begin').click()
        self.page.wait_for_function('document.getElementById("game-shell").hidden===false')
        self.ev('frTest.close()')
        return self.ev('frTest.play()')

    def day(self, d):
        return self.ev(f"frTest.around('{d}')")

    def pick(self, text):
        self.page.locator('#modal-body .choice', has_text=text).first.click()

    def test_01_three_friends_a_day_and_everyone_turns_up_within_a_week(self):
        self.enter()
        self.assertTrue(self.ev('frTest.walkable()'), 'Every spot is somewhere you can walk')
        seen = set()
        for d in DAYS:
            around = self.day(d)
            self.assertEqual(len(set(around)), 3)
            seen |= set(around)
        self.assertEqual(seen, set(self.F()['ids']))
        ids = self.ev('frTest.extras()')
        self.assertEqual(len([i for i in ids if i.startswith('fr-f-')]), 3)
        self.assertTrue({'fr-delores', 'fr-board'} <= set(ids))

    def test_02_one_heart_a_day_and_hearts_open_stories(self):
        self.enter()
        fid = self.day(DAYS[0])[0]
        en = self.F()['text']['en']['friends'][fid]
        tips = self.F()['tips']
        self.ev(f"frTest.go('fr-f-{fid}')")
        self.assertIn(en['chats'][0][0], self.ev('frTest.body()'))
        self.pick(en['chats'][0][1][0])
        self.assertEqual(self.F()['friends']['hearts'][fid], 1)
        self.assertEqual(self.F()['tips'], tips + 2, 'The thoughtful answer pays two tips')
        self.assertIn('A new story is ready', self.ev('frTest.body()'))
        self.page.locator('#fr-actions .primary-button').click()
        self.assertIn(en['scenes'][0][0], self.page.locator('#modal-heading').inner_text())
        self.ev('frTest.close()')
        self.ev(f"frTest.go('fr-f-{fid}')")
        self.assertIn('Come back tomorrow', self.ev('frTest.body()'))
        self.assertEqual(self.F()['friends']['hearts'][fid], 1, 'Only one heart a day per friend')
        # On following days the conversation moves on and remembers where it was.
        n = 1
        for d in DAYS[1:]:
            if fid not in self.day(d):
                continue
            self.ev('frTest.close()')
            self.ev(f"frTest.go('fr-f-{fid}')")
            self.assertIn(en['chats'][n][0], self.ev('frTest.body()'))
            self.pick(en['chats'][n][2][0])
            n += 1
            if n == 3:
                self.assertIn(en['scenes'][1][0], self.ev('frTest.body()'))
                break
        self.assertGreaterEqual(n, 3)

    def new_day(self, k):
        self.ev('frTest.close()')
        self.ev(f"frTest.around('2026-10-{10 + k:02d}')")

    def test_03_five_hearts_earns_a_pin_and_the_book_lists_stories(self):
        self.enter()
        for k in range(5):
            self.new_day(k)
            self.ev("frTest.go('fr-f-vesper')")
            self.page.locator('#modal-body .choice').first.click()
        self.assertEqual(self.F()['friends']['hearts']['vesper'], 5)
        self.assertIn('best-of-friends', self.F()['pins'])
        self.new_day(9)
        self.ev("frTest.go('fr-f-vesper')")
        self.assertIn('master key', self.ev('frTest.body()'))
        self.assertEqual(self.page.locator('#modal-body .choice').count(), 0)
        self.ev('frTest.close()')
        self.ev('frTest.book()')
        self.assertEqual(self.page.locator('#modal-body .fr-story[data-f="vesper"]').count(), 3)
        self.page.locator('#modal-body .fr-story[data-f="vesper"]').nth(2).click()
        self.assertIn('The seventh window', self.page.locator('#modal-heading').inner_text())
        self.ev('frTest.close()')
        self.ev('frTest.book()')
        self.assertEqual(self.page.locator('#modal-body .fr-colleague').count(), 2, 'Colleague scenes open at 1 and 4 trust keys')
        self.page.locator('#modal-body .fr-colleague').first.click()
        self.assertIn('colleague bracelet', self.ev('frTest.body()'))
        self.page.reload()
        self.assertEqual(self.F()['friends']['hearts']['vesper'], 5, 'Trust is saved')

    def test_08_named_for_trust_not_friendship(self):
        self.enter()
        self.assertIn('Trust', self.page.locator('#friends-button').inner_text())
        en, es = self.F()['text']['en'], self.F()['text']['es']
        self.assertEqual(en['book'], 'People Who Trust You')
        for key in ('book', 'bookBtn', 'secFriends', 'hearts', 'newHeart', 'fullHearts', 'lockedStory'):
            self.assertNotIn('friend', en[key].lower(), key)
            self.assertNotIn('amist', es[key].lower(), key)
        self.assertEqual(len(en['colleagues']), 4)
        self.assertEqual(len(es['colleagues']), 4)

    def test_04_delores_has_one_running_joke_a_night_and_remembers_your_picks(self):
        self.enter()
        tips = self.F()['tips']
        self.new_day(0)
        self.ev("frTest.go('fr-delores')")
        self.assertIn('new pen', self.ev('frTest.body()'))
        self.pick('Sir Inksworth')
        self.assertIn('Sir Inksworth. Perfect.', self.ev('frTest.body()'))
        self.assertEqual(self.F()['tips'], tips + 1)
        self.ev('frTest.close()')
        self.ev("frTest.go('fr-delores')")
        self.assertIn('more tomorrow', self.ev('frTest.body()'))
        self.assertEqual(self.F()['friends']['bits']['n'], 1, 'One new bit a night')
        self.new_day(1)
        self.ev("frTest.go('fr-delores')")
        self.pick('Jazz hands')
        self.new_day(2)
        self.ev("frTest.go('fr-delores')")
        self.assertIn('revolving door', self.ev('frTest.body()'))
        self.new_day(3)
        self.ev("frTest.go('fr-delores')")
        self.assertIn('Have you seen Sir Inksworth?', self.ev('frTest.body()'), 'Your pen name comes back')
        self.new_day(4)
        self.ev("frTest.go('fr-delores')")
        self.assertIn('Fist bump, Jazz hands', self.ev('frTest.body()'), 'Your handshake comes back')
        self.pick('A tail swish')
        for k in range(5, 12):
            self.new_day(k)
            self.ev("frTest.go('fr-delores')")
            if self.page.locator('#modal-body .choice:not([disabled])').count():
                self.page.locator('#modal-body .choice').first.click()
        self.assertEqual(self.F()['friends']['bits']['n'], 12)
        self.assertEqual(len(self.F()['friends']['bits']['moves']), 3)
        self.assertIn('partners-at-the-desk', self.F()['pins'])
        self.new_day(13)
        self.ev("frTest.go('fr-delores')")
        self.assertIn('Delores', self.ev('frTest.body()'), 'After all twelve, Delores keeps up callbacks')

    def test_05_hidden_notes_only_shimmer_up_close_and_lead_to_bea(self):
        self.enter()
        self.assertFalse([i for i in self.ev('frTest.at(640,600)') if i.startswith('fr-note')])
        tips = self.F()['tips']
        for k, p in enumerate(self.ev('frTest.notes()')):
            ids = self.ev(f"frTest.at({p['x']},{p['y']})")
            self.assertIn(f'fr-note-{k}', ids)
            self.ev(f"frTest.go('fr-note-{k}')")
            self.assertIn('— B.', self.ev('frTest.body()'))
            self.ev('frTest.close()')
            self.assertNotIn(f'fr-note-{k}', self.ev(f"frTest.at({p['x']},{p['y']})"), 'A found note stays found')
        self.assertEqual(self.F()['tips'], tips + 16)
        self.assertIn('night-clerk-before', self.F()['pins'])
        self.ev("frTest.go('fr-delores')")
        self.assertIn('The lamp is still on', self.page.locator('#modal-heading').inner_text())
        self.assertIn('Beatrice Mensah', self.ev('frTest.body()'))
        self.assertEqual(self.F()['friends']['bits']['bea'], 1)

    def test_06_break_room_mysteries_one_case_a_day_and_nobody_is_a_villain(self):
        self.enter()
        cases = self.F()['text']['en']['cases']
        tips = self.F()['tips']
        for k, case in enumerate(cases):
            self.new_day(k)
            self.ev("frTest.go('fr-board')")
            self.assertIn(case['title'], self.page.locator('#modal-heading').inner_text())
            self.page.locator('#fr-actions .primary-button').click()
            ids = self.ev('frTest.extras()')
            self.assertEqual([i for i in ids if i.startswith('fr-clue-')], ['fr-clue-0', 'fr-clue-1', 'fr-clue-2'])
            for c in range(3):
                self.ev(f"frTest.go('fr-clue-{c}')")
                self.assertIn(case['clues'][c][1][:30], self.ev('frTest.body()'))
                self.ev('frTest.close()')
            self.ev("frTest.go('fr-board')")
            wrong = case['opts'][1]
            self.pick(wrong)
            self.assertIn('Not quite', self.ev('frTest.body()'))
            self.pick(case['opts'][case['right']])
            self.assertIn('Case solved', self.ev('frTest.body()'))
            self.ev('frTest.close()')
            if k < len(cases) - 1:
                self.ev("frTest.go('fr-board')")
                self.assertIn('quiet tonight', self.ev('frTest.body()'), 'The next case waits for tomorrow')
        self.assertEqual(self.F()['tips'], tips + 4 * (3 + 3))
        self.assertIn('break-room-detective', self.F()['pins'])
        self.new_day(9)
        self.ev("frTest.go('fr-board')")
        self.assertIn('suspiciously peaceful', self.ev('frTest.body()'))

    def test_07_spanish_matches_and_player_speaks_to_guests_politely(self):
        text = self.F()['text']
        en, es = text['en'], text['es']
        self.assertEqual(set(en), set(es))
        for fid, f in en['friends'].items():
            g = es['friends'][fid]
            self.assertEqual((len(f['chats']), len(f['scenes']), len(f['extra'])), (5, 3, len(g['extra'])), fid)
            self.assertEqual(len(g['chats']), 5)
            role = lambda w: w if w in ('', 'you', 'who') else 'other'
            self.assertEqual([[role(w) for w, _ in s[1]] for s in f['scenes']], [[role(w) for w, _ in s[1]] for s in g['scenes']], fid)
            if fid in ('finch', 'vesper', 'merriweather', 'nine'):
                for chat in f['chats']:
                    for said, _ in chat[1:]:
                        self.assertIsNone(SLANG.search(said), said)
                        self.assertRegex(said, r'[.?!]$', 'Lines to guests are full sentences')
        for joke in ('pen', 'hand', 'door'):
            self.assertEqual(len(en['bits'][joke]), 4)
            self.assertEqual([len(b.get('opts', [])) for b in en['bits'][joke]], [len(b.get('opts', [])) for b in es['bits'][joke]])
        self.assertEqual(len(en['notes']), 8)
        self.assertEqual([n['spot'] for n in en['notes']], [n['spot'] for n in es['notes']])
        self.assertEqual([c['id'] for c in en['cases']], [c['id'] for c in es['cases']])
        words = str(en).lower()
        for banned in ('infp', 'personality type', 'mummy', 'one big beautiful', 'stupid', 'dumb'):
            self.assertNotIn(banned, words)
        rooms = [int(n) for n in re.findall(r'Room (\d+)', str(en))]
        self.assertTrue(all(201 <= n <= 206 for n in rooms), 'Six guest rooms only')


class FriendsNightOne(base.Growth):
    """Night one stays simple: friends, Delores's bits and the board open after the first shift."""
    open_manor = False

    def test_01_hidden_on_night_one(self):
        self.page.locator('#begin').click()
        self.page.wait_for_function('document.getElementById("game-shell").hidden===false')
        self.page.evaluate('frTest.close()')
        ids = self.page.evaluate('frTest.play()')
        self.assertFalse([i for i in ids if i.startswith('fr-')])


# Do not run the growth tests again here.
for _cls in (Friends, FriendsNightOne):
    for _name in dir(base.Growth):
        if _name.startswith('test_') and _name not in _cls.__dict__:
            setattr(_cls, _name, None)

if __name__ == '__main__':
    unittest.main(verbosity=2)
