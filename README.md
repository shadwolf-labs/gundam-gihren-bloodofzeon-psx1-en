# Mobile Suit Gundam: Gihren's Ambition – Blood of Zeon (PlayStation) — English Translation

An English fan translation of *Kidou Senshi Gundam: Gihren no Yabou – Zeon no Keifu*
(機動戦士ガンダム ギレンの野望 ジオンの系譜, Bandai, 2000) for the Sony PlayStation, by **shadwolf-labs**.
Both discs are translated: Disc 1 (Earth Federation) and Disc 2 (Zeon).

The companion disc in English: [Strategy Instructions](https://github.com/shadwolf-labs/gundam-gihren-bloodofzeon-guide-psx1-en)
(*Kouryaku Shireisho*: special save data, quiz, voice list and movies).

**Also known as:** Gihren's Greed: Blood of Zeon, Gihren no Yabou: Zeon no Keifu. **Platform:** PlayStation (PS1 / PSX).

**Current version: 1.1** (29 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen of disc 1](screenshots/title_disc1.png)
![The title screen of disc 2](screenshots/title_disc2.png)

![A movie with subtitles](screenshots/movie.png)
![A conversation](screenshots/dialogue.png)

![The unit list](screenshots/units.png)
![A development plan](screenshots/development.png)

![The army information](screenshots/info.png)
![A battle map](screenshots/battle_map.png)

## Translated

- All conversations, events, messages and battle lines
- Menus, unit, weapon, character and area names, development plans, the encyclopedia articles
- English subtitles for the speech in the movies; songs are not subtitled
- The endings, history lists, chapter cards and staff credits
- The memory card screens and the names of the saves
- The title screen (with a credit line)

The subtitles are drawn over the movies by the game while they play; the movies themselves are unchanged.

Names follow the official English names of the Gundam series (Amuro Ray, Char Aznable, Gihren Zabi, M'Quve ...).

## Patching

Only Track 1 of each disc changes; Track 2 stays as it is. Each disc has its own patch:

| Your copy (Redump) | Patch |
|---|---|
| `Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 1) (Earth Federation Disc) (Rev 1) (Track 1).bin` | `Gundam.Gihrens.Ambition.Blood.of.Zeon.Disc.1.Earth.Federation.English.1.1.xdelta` |
| `Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu (Japan) (Disc 2) (Zeon Disc) (Rev 1) (Track 1).bin` | `Gundam.Gihrens.Ambition.Blood.of.Zeon.Disc.2.Zeon.English.1.1.xdelta` |

Both discs must be the **Rev 1** version. Apply the patch with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher)
or another xdelta patcher. Give the patched file the original Track 1's name (or edit the `.cue` to match) and start the game
from the original `.cue`. The patch refuses a file that is not the right dump
(also a disc already patched with 1.0: start from the original again).

Checksums of Track 1 before patching (Redump):

| Disc | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 721,619,472 | FD54BCEA | 96f09e1517de6a9f383a571bb4e238a5 | 92739a84a481801ad745bcc7efbf0e771cf6e68b |
| 2 | 724,806,432 | A56872C4 | e01bea13e89aba17019c82bb86306bbf | d7f97a96f3fb25e5dee751f9f1c7cd91e1af414b |

After patching (English 1.1):

| Disc | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 721,619,472 | D7BBB43F | 0a63d29be8e58e24733a4713b5ca6394 | 7403cee5ab8f810a4fbe1fc118127a1726ce713f |
| 2 | 724,806,432 | 6FB6435A | a0301f192300647342aa83e0ee2b33f3 | 58c26a1c1d34f00c7c0aaf32862a797c71ede590 |

The patched game is meant to run on a real PlayStation; the emulators used in making it were PCSX-Redux and DuckStation.

## Notes

- Start from the power-on screen or a memory card save, not from an emulator save state made with the Japanese disc or an older version.
- START skips a movie only once the game has recorded that movie as watched; this is how the original works.
- The game's own English side artwork ("GIHREN'S GREED") is unchanged.

Reports are welcome in [Issues](../../issues).

## How it is made

[`tools/`](tools/) holds the programs that read the game's formats, draw the English and build the discs from your own copy of the
game (Python 3, Pillow, numpy, a C compiler), [`script/`](script/) the English text, and [`NOTES.md`](NOTES.md) describes the formats
and techniques. No game data is included; the lists with the game's Japanese text, which the full build also reads, are left out.

## Version history

- **1.1** (2026-12-29): dialogue text now slides in smoothly instead of appearing in jerky steps with cut-off letters.
- **1.0** (2026-12-25): first release.

## Credits

Translation and tools by shadwolf-labs. Fonts: Cabin (SIL Open Font Licence) and DejaVu (Bitstream Vera licence), see
[`tools/fonts`](tools/fonts).

*Mobile Suit Gundam* © SOTSU AGENCY / SUNRISE, game © BANDAI 2000. This is an unofficial fan translation; it contains no game data.
