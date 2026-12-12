# FUN v2: real choices, a felt answer, a desk break

Block `KMC-ADD FUN v2` near the end of `index.html`. Tests: `tests/test_fun_v2.py`.

## 1. No spoilers
- Story scenes with a Silver Key Standard keep it hidden until you choose. A right answer shows it on the next card as "✨ The standard you just kept"; a miss shows it under Delores's coaching line.
- Spoken answer choices (the ones that start with a quote mark) no longer carry a hint line underneath. Menu choices keep theirs.
- 16 quick-shift titles that gave the answer away show a plain title first (`F2_PLAIN`, English and Spanish). The real title comes back with the result. Data and keys are unchanged.

## 2. Feel the answer
- The result card keeps the words you chose ("You said"), gold for best, green for close, lavender for a miss.
- A soft phone buzz on best and close answers (`navigator.vibrate`), never on a miss. Off when motion is reduced.
- Coins, sparkles, the tip jar and the combo already existed (JOY v1, FUN v1) and are untouched.

## 3. Desk break
- From the second quick shift on, every calm shift (no rush hour) has one 10-second desk game before guest 4. The first shift stays simple.
- Three games take turns: Key cards (rooming list to key), Luggage tags (name + departure day, never the room number), Wake-up calls (exact time, AM or PM).
- 3 rounds each. A wrong tap shakes gently, shows a hint and lets you try again. The timer bar is only for a ⚡ Speedy bonus and is hidden in relaxed mode.
- Tips: 1 per first-try answer, +1 for Speedy, paid into the same tip jar. Ends with a "Why it matters" line.
- Save key `mapachez_deskbreak_v1` ({played, speedy, perfect}).

## 4. Snag fixes (2026-12-12)
- Fair lengths: four best answers were shortened (EN, ES and `training/silver-key.html`): Curved-line recovery, Seven digits short of a key, Lighthouse in a storm, The invisible name test. Always tapping the longest answer now wins 20 of 64 (EN) and 21 of 64 (ES), which is chance.
- Story questions on phones: tighter text and a smaller knock picture so the first answer shows without scrolling. If it still would not fit, earlier stage directions fold into one "📖 What just happened" line (one tap opens them; nothing is cut).
- The desk menu now has "Review Room 203’s record" (opens Lady Vesper’s record) while that step is open, matching the next-step button.
