# Career climb, guest of the day and share cards

All in the `CAREER v1` block at the end of `index.html`. Free to run: no server, no downloads, every picture drawn with code. English and Spanish.

## Career climb
- Seven titles: Night Clerk → Front Desk Agent (2 shifts) → Senior Agent (5) → Shift Lead (9) → Night Auditor (14) → Assistant Front Office Manager (20) → Front Office Manager (28).
- A "shift" is the same counter the manor already uses to open new things: finished quick shifts, or every five guests helped (`nnNightsDone()`).
- Each promotion: a celebration, a bonus in tips (5 to 30), a line from Delores and a one-line lesson on what that real job does. Titles never go down.
- Shown on the title screen, in the sidebar growth card and on the quick-shift summary ("1 more shift to …"). Tapping opens the ladder with a code-drawn brass name badge.
- Players who already had progress get the title they earned, without a flood of celebrations or back pay.

## Guest of the day
- One guest a day, picked from the date (14 guests, each with a surprise request and three answers: five-star, okay, miss). Opens after the first shift.
- Helping adds one stamp to a 7-stamp card (3 to 12 tips, +2 for the best answer). The 7th stamp brings a thank-you gift box from the week's guests (never from Delores).
- Gentle: stamps never expire, days need not be in a row, and a returning player hears "Your stamps waited for you." A "days in a row" note only appears when it is 2 or more.

## Share cards
- 1080×1350 pictures: **My cottage** (cottage screen), **My certificates** (course catalog, once one is earned), **My career** (career ladder).
- Each shows the player's character, name and title, and a QR code to the free game. Share uses the phone's own share sheet; Save picture downloads a PNG. Nothing is uploaded by the game.

Saves: `mapachez_career_v1`, `mapachez_daily_v1`. Pins: Name Badge, Top of the Ladder (secret), Good Morning Manor, Seven Sunrises. Tests: `tests/test_career.py`.
