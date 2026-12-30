# Technical notes - Gihren no Yabou: Zeon no Keifu (PS1, Bandai 2000)

## Files on the discs
- Disc 1 (Earth Federation, Rev 1): Track 1 MODE2/2352, volume GIHREN, 312,065 sectors, program SLPS_025.70. Disc 2 (Zeon, Rev 1): the same layout, 313,761 sectors, SLPS_025.71.
  Kouryaku Shireisho (guide disc): one track, volume GIRENSP, 218,768 sectors, SLPS_028.20.
- ZZZZZZZ0.MKD + ZZZZZZZ1.MKD = the game data; G00-G44.STR, LOGO.STR (disc 2 also CG.STR) = movies; ENDING.XA = the voices of the endings. Guide disc: ZZZZZZZ0.MKD, MMM.DAT,
  RENPO.STR, ZEON.STR, G_ZERO.STR, NEW_CG.STR, LOGO.STR.

## Discs
- All three data tracks match Redump (size, CRC, MD5, SHA-1; libretro's copy of the DAT, redump.org did not answer):
  Disc 1 CRC FD54BCEA, Disc 2 A56872C4, Kouryaku Shireisho AA9EC7A2. The audio tracks (track 2) are not in that list:
  Disc 1 CRC 67F47EC6, Disc 2 83FCBA75.
- The game is from 2000 ((c) BANDAI 2000 on the title), not 1998. The game's own art says MOBILE SUIT GUNDAM GIHREN'S GREED "BLOOD OF ZEON".

## MKD container (solved, tools/mkd.py)
- ZZZZZZZ0.MKD starts with 12-byte records {u16 first id, u16 last id, u32 sector of that MKD on the disc, u32 offset of its
  table}, end record first id 0xFFFF (+4: sector after the last MKD). Table: per file {u16 sector in the MKD, u16 bytes used in the
  last sector}, then a closing {total sectors, 0}. File 0 = the index itself. Discs 1 and 2: 4,369 files; disc 3: 1,850.
- 3,798 of disc 2's 4,368 files have the same content as a file on disc 1, under another number.
- Every file is packed: 'SD0\0', u32 packed file size, u32 unpacked size, LZ stream (tools/sd0.py + sd0.c; unpacker in SLPS_025.70 at
  0x80016F28). `sd0.pack` packs a file afresh; `sd0.repack` (used for the discs) keeps the original's packed bytes wherever the contents are the same. Unpacked: 255 MB / 251 MB / 30 MB.
- Inside: 'MRG\0' = bundle {u32 size, u32 n, n x u32 offset}; 'PTN\0SET\0' = picture set; 'CMP0' = zero-run packing
  {u32 packed, u32 unpacked}; 'TX\0\0' {u32 size, u16 w, u16 h} = pixels (4, 8 or 16 bits); 'PL\0\0' = palettes; pBAV / pQES = music.
  Files 1-11 = program overlays (disc 1 numbering).

## Text = PICTURES
- There is no text in letter codes: all dialogue is stored as ready-made 4-bit pictures, 240 pixels wide, 16 x 16 letters, 15 per line.
  Pixel 0 = empty, 1 = full ink ... 15 = faintest (backwards). English = draw new pictures, no program change needed for them.
- tools/glyphtable.py + work/glyphs.pkl: each letter shape read once by eye -> all dialogue decodes to exact text (work/text1.pkl):
  disc 1 has 2,326 lines, 2,198 different, 64,700 characters. Files ~1753-3750, one line per file, mostly with its voice clip.
- Memory-card screens, menus, names: pictures too (other sizes).

## Driving the emulator
- From power-on: CROSS at the card warning, then left "yes" / CIRCLE twice, START at the title, CIRCLE = New Game. The opening movie (G00) can't
  be skipped the first time. work/run.sh OUT STATE KEYS END EVERY continues from a save state.

## Dialogue files (solved, tools/dialog.py; checked on all 4,500 dialogues: identical rebuild)
- MRG = 'MRG\0', u32 size, u32 n, n x u32 offset; every part has its length (u32) in front of it, parts padded to 4.
- Dialogue = MRG of 6: 0 id, 1 TX letter strip (240 wide, 16x16 cells in READING ORDER, 15 per row - not the lines on screen!), 2 palette,
  3 line list {u8 lines, u8 cells per line...} (18 cells = 288 pixels at most), 4 lip-sync letters (a i u e o n ...), 5 voice.
  Usually wrapped in an outer MRG {20 bytes, dialogue}; some files hold several. The box shows 3 lines and scrolls by itself / on a press.
- English: each line is drawn 288 wide with tools/engpic.py (Cabin Condensed Bold 15), cut in cells. First English on screen 2026-12-25
  (captures/a1.png, test_a1): files 3172-3176, no program change.
- Packing order: files 3172... are in story order, which helps translating.
- tools/build_disc.py: rebuilds the MKD, unchanged files keep their packed bytes and place.
- PTN set: 'PTN\0SET\0', u32 size, +0xC u8 a, u8 b, b x u8 list, pad 4; then u32 palette offset, u32 picture table offset (both from +0xC); table entries
  are offsets from the table to sub-tables {offsets from the sub-table to TX / CMP0 blocks}.

## How the English gets in (2026-12-25)
- `tools/container.py` = one unpacked MKD file as a tree of pictures; `tools/insert.py K` draws all English for disc K into work/new_K.pkl, `tools/build_disc.py` writes a test disc
  (`python -X utf8 tools/build_disc.py K NAME`). Packed results are remembered in work/packed.pkl. Disc 2 file number = disc 1 number + 127 for the shared files.
- Texts: script/out/*.tsv (dialogue, articles), names_src / long_src / titles / panels / endings / credits / ui / small / extra / movies .txt.
- Small font: file 598 (disc 2: 725), 8x8 cells, loaded once at start-up to video memory (960,256): an old saved state keeps the old letters (work/fontstate.py puts new ones in).
  Names are half-width katakana text in program files 1, 4-11 and scenario files 22-27; letter widths patched into the four copies of the text routine.
- Rank marks = pairs of sprites 65-76 on the sheet of 275/276/277, chosen by a 26-byte table in program files 4 and 5 (tools/ranks.py).
- Phase cards: an SD0 block inside program file 3 (tools/phases.py); must not grow.
- File 0 (index) sits in memory at 0x8004B348: a state from an older disc needs the new index (work/run.sh does it with index.bin).
- Clean states: captures/n6 (disc 1) and captures/q3 (disc 2), both reached from power-on; captures/t0 and u0 = main menu.

## Movies (2026-12-25)
- Player = program file 2 (disc 2: 129; disc 3: 4), loaded at 0x80062000, Sony's sample STR player; table of 47 movies (9 words: name, 24-bit, ?, last picture, x 0, y 8, 320, 240, stereo)
  at +0x1094. 24-bit picture 320x224, strips of 16 dots, two picture buffers at x 0 and x 480 (24-bit half words): the strip number must be taken modulo 480.
- Behind the player's file the memory (0x800638B0-0x80076AD0 at least) only holds the start-up program (file 1), which the game loads again. We stay below 0x8006AC00.
- English = tools/moviesubs.py: our code behind the player, three hooks, texts packed with byte pairs. Timed by the picture number in the stream.
- None of the movies has Japanese text burned in, except the two walkthrough movies of disc 3 (title cards and recorded game screens).

## Endings (program file 11, disc 2: 138; loaded at 0x80062000)
- 32 endings (0-31). Texts = files 1681-1688, four per file (script/endings.txt), scrolling up as three stacked map layers; tables in file 11: pictures per ending at +0x13BE4,
  picture files +0x13C08, picture times +0x13E28, text file/part +0x14048, length in frames +0x140D0, start heights +0x14114 (the three pieces OVERLAP by a few rows: START in tools/pages.py; ignoring that sliced lines in half), scroll delay +0x141E0, scroll step (1/16 dot) +0x14204.
- Reached for tests by setting the turn (byte 0x801ED14E) to 99 and ending the turn: turn 100 = "Defeat on Points"; then history list, movie G29, card "Part 2".
- Voice = ENDING.XA, 16 channels (mono 18.9 kHz), table {name, channel} at +0x14528, two endings per channel pair. It reads the scrolling text, so it needs no subtitles.
- Track 2 of both game discs = CD audio, 70 / 75 s, the usual warning for ordinary CD players; not used by the game (to be confirmed by listening / speech model).

## Disc 3, Strategy Instructions disc (2026-12-25)
- Programs: 1-11, movie player = file 4, voice list = file 8 (423 names reached through pointers), all at 0x80062000. Small font = file 1749. Big pictures: 1749-1849.
- Quiz = files 12-1179 and results 1505-1567: MRG {question TX 240 wide, 4 answers TX, palette, tail [lines, cells of line 1, ...]}; 16x16 cells taken one after another, 15 a row;
  up to 16 cells a line (10 beside a picture), 4 lines, 60 cells; answers up to 224 wide (tools/quiz.py). Puzzle pages 1831-1848 and rules 1849 = MP16 maps (tools/disc3.py).
- "All Voices" asks for Disc 1 (opens \SLPS_025.70;1) and plays from there; tested with our Disc 1: it follows Disc 1's own index. (Test without a real lid: set byte 0x800435E4 to 0x7F so the
  library reads the new directory; without that the original Disc 1 is "wrong" too.)
- tools/credit.py: "Translation by shadwolf-labs" under the copyright line of all three title screens.
- A flash of scrambled graphics (about 25 frames) before a movie started from its Movies menu is in the original disc too.

## Save names (tools/savenames.py)
- Names in the PlayStation's own memory card screen = Shift-JIS text in the main program (SLPS): prefix at file +0x32A4C (14 letters' bytes), 64-byte slots from +0x33F74; built as prefix + name + turn "TURN No:" n.
  32 letters at most. The main program is patched by tools/build_disc.py directly on the disc.

## Speech check (2026-12-25)
- All 50 movie sound tracks: large-v2 against large-v3; every stretch of 3.5 s or more without subtitles cut out (work/gaps.py) and heard again; doubtful clips with four models (anime, kotoba, large-v2, large-v3).
  Over music Whisper invents lines ("thank you for watching"); in whole-file runs it also repeats an old line over real speech (that hid four lines in ZEON at 449-473 s).

## Checks done in DuckStation (2026-12-25)
- Disc 1 opening movie with subtitles at normal and at 4x drive speed; disc 3 title, menu, messages: fine, same as in PCSX-Redux.
- Disc 1 from power-on: movies, dialogue, menus at 4x and normal drive speed; saving to a memory card; enemy turn.

## Labels with short palettes
- File 275 @d318-@d53c (terrain codes of the unit page) are coloured by palettes with colours 1-3 only: draw them with `pix` (tools/uilabels.py), never with soft edges. Old saved states keep the old file 275 in memory.

## Title logo
- Discs 1/2, file 1752 / 1879: part 9 = map 19 x 6 tiles (MP16), part 6 = 128 x 224 picture with 256 colours (112 tiles at most), part 3 = palette (part 2 is the palette of the side picture, parts 5 + 8). Disc 3, file 1781: 148 x 92 twice + gold 180 x 40. tools/logo.py draws all.

## Skipping movies
- START skips a movie only if its byte in the "watched" list 0x801FD2A6 + movie number is 1 (check at 0x800624B8 in the movie player, original code, not touched by us). A movie played to its end is noted at 0x801FD497 + number; programs 1, 4, 5 and 11 merge that into the watched list (apparently when the system file is saved). Tested both ways 2026-12-25. DuckStation: F10 = fast forward on/off.

## Repacking without carrying the game's data (2026-12-25)
- The stream is made of groups: one flag byte and 8 pieces. `sd0_repack` cuts the original into its groups and, going through the new contents, reuses each group's bytes as they are wherever
  all its pieces still unpack to the right bytes there (copies reach back into the new contents, so each piece is checked). Only the gaps are packed anew, in whole groups. Every result is unpacked and compared.
- Packing the changed files afresh made release patches of 75 MB per disc, nearly all of it the game's own pictures in other packed bytes. Now: disc 1 122 of 134 MB of packed bytes are the original's own.
  What stays in the patch: about 12 MB of newly packed data plus the sector check codes (about 280 bytes for each of some 66,000 changed sectors). Movies, sound and Track 2 are byte-identical.

## Dialogue reveal and the smooth text (2026-12-29, tools/wipe.py)
- The same code stands in program files 4-9 (disc 2: 131-136, loaded at 0x8006AC00) and in file 8 of disc 3 (0x80062000); only addresses differ. In file 5: 0x80077A38 makes the sprites of all blocks anew for every frame
  (16 x 16 sprites, 16 bytes each, from the frame's drawing memory: 0x800164CC, 44,760 bytes, about 12,800 used), 0x80077BDC counts, 0x80079EA0 puts the shown blocks into the drawing list (0x800164F0, layer 0x6A).
- State (file 5: 0x800DB650; file 4: 0x80108938; 6: 0x800B0990; 7: 0x800C6748; 8: 0x800C40A8; 9: 0x800DEC50): +0 frames since the last block, +4 first block on screen, +6 shown, +8 lines scrolled,
  +A 1 running / 2 waits for the button / 3 done / 4 at the end; +30 sprite pointers; -2C frames per block, -2A blocks in all.
- Speed: with voice 2 x lip-sync length // blocks (so a message lasts as long as in Japanese); without voice 1 / 6 / 11 frames a block by the setting 0x801FCF47 (voice setting 0x801FCF46). English has fewer blocks (median 20 for 25).
- One Japanese letter = one block, but about three English ones: v1.0 showed cut letters in jerks. Now the next block is drawn too, 16 x elapsed / wait dots wide, as a free-size sprite (0x64, 20 bytes).
  The code fits in the old routines' own room (420 + 204 bytes), because the sprite routine is written shorter.
- Test: tools/redux/plans/wipe.lua + work/wrun.sh OUT STATE DISC PROGRAM old|new|disc KEYS FROM END EVERY, then work/wcmp.py OLD NEW: both runs must keep the same time and differ only inside one block.
  Clean state just before the first conversation of disc 1, made with the 1.1 disc: captures/st1. Movies are skipped in tests by setting the watched list 0x801FD2A6 (47 bytes) to 1.
