# TALK v1: talk-it-out bubbles

Block `KMC-ADD TALK v1` near the end of `index.html`. Tests: `tests/test_talk.py`.

After you answer a guest moment, the answer turns into a little conversation instead of a quiz result.

1. **Your words** ("You said") become your speech bubble on the right. Gold for best, green for close, lavender for a miss (same colors as FUN v2).
2. **The guest answers back** on the left, with three typing dots first. Every wrong answer in all 64 moments has its own reaction, in English and Spanish (`TK.react`, in the same order as the choices). A best answer uses the guest's existing line (`COMEDY.win`), now also in Spanish (`TK.winEs`). A silly choice gets a bemused line.
3. **One more reply** (one tap, once):
   - After a best answer: **💬 Reply** sends a gracious line (full sentences, `docs/service-language.md`), and the guest signs off warmly. With a teammate (Maya, Harold, Evelyn, Jasper, Gideon and others) the reply sounds like a coworker.
   - After a close answer or a miss: **↺ Try it the Silver Key way** plays the best answer as your bubble, and the guest answers the happy way. It is practice only: points and the "comes back soon" rule do not change.

Rules kept: nothing appears before you choose; the lesson, the best answer and the Silver Key Standard still show; buttons and saves are unchanged; no new storage key. When someone other than the moment's guest speaks (for example Mrs. Calder in Bramble's cake moment), the bubble shows a 💬 instead of borrowing the guest's face. Motion off or reduced: no dots or pop, the words show at once.

Hotel-pack moments have no written lines yet, so they use short friendly fallbacks (`TK.any`).
