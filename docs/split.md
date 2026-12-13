# Split view: the manor above, the desk computer below

When the desk computer (HMS) opens during play, the manor stays on screen.

- **Every screen:** the HMS slides up as a drawer over the bottom half, with the manor above.
  On computers and tablets the drawer is centered and never wider than 860px. Tap the little
  gold handle to make the drawer taller, and again to show more manor. (An earlier version put
  the HMS on the right on wide screens; the owner preferred the drawer everywhere.)
- **Rooms react:** whatever room board the HMS shows (Browse records, lessons, Room Rush, Booking
  Builder, practice hotel), each manor room wears a matching badge: 🧹 dirty, 🔍 cleaned,
  ✨ ready, 🛌 guest, 🔧 fixing. Change a room and it reacts on the map (bubbles, sparkles,
  a key and hearts). The room you're looking at, or the one housekeeping is radioing about,
  glows gold, and the camera slides to it on small screens. The desk computer gets a soft ring.
- **Stays together:** anything the desk computer opens in the same window, like the Front Desk
  Check-In e-course and its lessons, stays in the drawer with the manor above. (Before, the e-course
  jumped back to a centered window and the manor disappeared.)
- **Nothing removed:** every HMS screen, lesson, game and button is unchanged. Only where the
  window sits changed. Every non-HMS window stays centered as before.
- **From the title screen:** "Learn the HMS" walks into the manor first (your saved evening,
  or a new one when there's none), then the drawer slides up.

Code: `SPLIT v1` block after `HMS FRIENDLY v1` in `index.html`. Tests: `tests/test_split.py`
(set `SPLIT_SHOTS=<folder>` to save screenshots).
