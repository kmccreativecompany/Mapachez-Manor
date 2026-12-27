# Silver Key Visit v1

Gives every shift a reason: Mapáchez Manor holds four Silver Keys, and the Silver Key inspector is coming to decide on a fifth.

## How it works
- **The goal.** The inspector arrives after 6 regular shifts; the 7th shift is the visit. The countdown goes by shifts played, never calendar days. Keys are never lost.
- **One meter.** Every guest moves the fifth key: 5 stars = +3%, 4 stars = +2%, 3 stars = +1%. A happy secret shopper adds +2%. The inspector looks for 75%.
- **The checklist.** The three existing bars (Guest trust, Care & safety, Teamwork) are shown as the inspector's checklist. Delores names the weakest one.
- **One main button.** The title screen leads with the visit card and "Start shift N". Begin your night, Continue, the creator and the rest stay, as smaller buttons underneath.
- **The payoff.** After every quick shift: the key ring fills, one guest posts a review on Starling Reviews (a made-up site), a secret shopper is revealed with the standard they watched for, and a rumor about the inspector teases the next shift. The three summary numbers are best answers, fifth key %, and tonight's review average.
- **More from tonight.** Tips, gifts, clues, the comment card, the career strip and the notebook/pins buttons fold into one "More from tonight" section. Nothing was removed.
- **Visit verdict.** Pass (75%+) earns the fifth key, a celebration, and a fresh visit. A miss is gentle: Delores reassures, progress is kept, and the inspector returns in 3 shifts. With five keys, later visits are about keeping them.
- **Manor Radio.** The first radio segment each day reads your best Starling review.

## Notes
- Save key: `mapachez_visit_v1`. Broken saves fall back to a fresh visit.
- English and Spanish text live in `SKV_TEXT`.
- No real hotel, ratings or review brand names.
- Tests: `tests/test_visit.py`. Older tests now unfold "More from tonight" through `open_more()` in `tests/test_growth.py`.
