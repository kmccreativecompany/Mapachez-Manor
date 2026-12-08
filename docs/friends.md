# People who trust you, Delores's running jokes, hidden notes and break room mysteries

Four small things that give players a reason to come back each night and make the manor feel like a sitcom with a heart.
Every word is written ahead of time in English and Spanish, and everything is drawn with code: no pictures, no network, no cost.
Like the living manor, all of it opens after the player's first finished shift.

## 1. Trust keys (named for trust, not friendship: many staff keep a "coworkers are not my friends" rule)
Six friends: Theo Mbatha (overnight butler), Maribel Santos (head of housekeeping), Mr. Finch (202), Lady Vesper (203), Dr. Merriweather and M. Nine (206).

- Three of the six are around the manor each day (a gold key bubble over their head). The three change with the date, so everyone turns up within a week.
- Chat once a day with each. Each chat is one line from them and two kind replies. The thoughtful reply earns +2 tips, the other +1. Either way they trust you one key more.
- Keys 1, 3 and 5 each open a short story scene (18 in all). Unlocked stories replay from the Friends book.
- Chats remember where you left off, and later chats call back to earlier ones (Vesper's letter, Finch's song name, Nine's dent).
- Lines the player says to guests follow `service-language.md`. Lines to staff stay warm and casual.

## 2. Delores and you
A little "…" bubble beside Delores at the desk means she has a new bit tonight. One new bit a night, twelve in all, woven from three running jokes:

| Joke | What comes back |
| --- | --- |
| Her new pen | The name you pick on night one (Gerald, Sir Inksworth or Penelope) is used every time after. |
| Your secret handshake | Each night you add a move. She recites the whole handshake back to you. |
| Delores versus the revolving door | A four-night feud that ends in friendship (with a real lesson about kindness). |

After all twelve she keeps up short callbacks. +1 tip a night.

## 3. Hidden notes from the night clerk before you
Eight notes from "B." are tucked in quiet corners. They only shimmer (and a soft toast appears) when the player walks within a few steps. Each note is a keepsake and a real front desk tip. +2 tips each.
Find all eight and the last note says to tell Delores "the lamp is still on." Delores then tells the story of Bea, who trained her, and gives you Bea's postcard (+3 tips).

## 4. Break room mysteries
A corkboard in the kitchen. Four petty, friendly cases, one opening per day:
the missing good stapler, the note on the fridge, the clock that is always five minutes fast, and the humming linen closet.
Start a case, find three 🔍 clues around the manor (+1 tip each), then pick who is behind it. A wrong pick gets a gentle hint. Solving is +3 tips.
Nobody is ever the villain: every answer is a funny, kind reveal.

## Friends book and pins
A 🔑 Trust button sits beside Keepsakes under the map: trust keys, who is around tonight, stories to replay, Delores's pen and handshake, notes found and cases solved.
Pins: Trusted, Trusted by Everyone, Partners at the Desk, The Night Clerk Before You (all 8 notes), Break Room Detective.

## Code and saves
- `index.html`: the `FRIENDS v1` block near the end of the script (`FRIENDS_TEXT` holds every English and Spanish line).
- Save key `mapachez_friends_v1`.
- Tests: `tests/test_friends.py`.

## Colleagues, not friends
Four short sitcom scenes in the trust book, opening at 1, 4, 8 and 12 trust keys in all. Kiki Adebayo (day desk, two weeks in) comes to work to make friends; Theo insists he only has colleagues, then quietly shows up for everyone anyway; Delores is the wise guide who says both ways are right (the colleague bracelet, the birthday cupcake, the potato salad "by chance", and "so, are we friends?"). Both ways are treated kindly: some people say the word, some people just keep showing up.
