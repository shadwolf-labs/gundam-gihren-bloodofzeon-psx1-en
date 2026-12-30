# Decisions

Decisions about the translation, each with how to reverse it where that is not obvious.

- 2026-12-25 Large phase cards (Strategy / Setup / Attack / Enemy Phase): the big Japanese title is now English and the small English line under it, which
  would repeat the same words, is blank. Reverse: remove SMALL in tools/phases.py.
- 2026-12-25 Ranks on cards are short forms (Pvt Cpl Sgt MSgt 2Lt 1Lt Cpt Maj LtCol Col MGen LtGen Gen): tools/ranks.py.
- 2026-12-25 Terrain letters are two-letter forms: Sp Ar Wa Co Fo Mt De La (space, air, water, cold, forest, mountain, desert, land): script/ui.txt 275@d3xx.
- 2026-12-25 "P-Africa", "P-Odessa" ... keep the P- of the original (orbital entry points).
- 2026-12-25 The Japanese title logo stays (rule: keep the logo art); G44 (song "Ai Senshi") has no subtitles (rule: no songs).
- 2026-12-25 Small-font names are set with letter widths of their own (program change in the text routine, tools/smallnames.py), so 12-letter fields stay readable.
- 2026-12-25 Credit names by their usual readings where no official romanization is known (Toshiaki Toyoda, Takashi Nakaki, Yoshiharu Yamada ...): script/credits.txt.
- 2026-12-25 Disc 3 is called "Strategy Guide disc" where a name is needed; its title logos (main title, quiz) stay as they are (logo art). Reverse: tools/credit.py / script/extra.txt.
- 2026-12-25 The two walkthrough movies of disc 3 have burned-in Japanese title cards: translated in the subtitles over them. Reverse: script/movies.txt, RENPO / ZEON.
- 2026-12-25 Quiz answers that quote a character use the words of our battle dialogue, so a player can recognise them (work/qfix.py list). Joke answers are free translations.
- 2026-12-25 Gundam 0083 film title in the quiz = "The Last Blitz of Zeon" (official English title), same as the scenario title card.
- 2026-12-25 The spoken endings get no subtitles: the voice reads the text that scrolls on the screen.
- 2026-12-25 Phase card 行動設定フェイズ (its small English line said SETUP PHASE) = "Action Phase", as in the messages and help texts; "Setup" is the options menu. Reverse: TITLE in tools/phases.py.
- 2026-12-25 Save names in the console's memory card screen are English, full-width letters, 32 at most: "Gihren:Fed. Part 1 1TURN No:0" (tools/savenames.py). Reverse: drop the savenames block in tools/build_disc.py.
- 2026-12-25 Guide movies of disc 3: the silent turn cards ("Strategy Phase, Turn 1 / Action Phase, Turn 2") get captions too; the recorded Japanese game screens behind the speech do not. Reverse: script/movies.txt.
- 2026-12-25 The crowd's chant "Sieg Zeon! Sieg Zeon!" at the end of G25 has a subtitle. Reverse: script/movies.txt.
- 2026-12-25 USER: Kycilia's side = "Legitimate Zeon" (Bandai's own art in Axis V: "Legitimacy Zeon"), Garma's = "Zeon Reborn" ("New Zeon" there, too close to Neo Zeon).
- 2026-12-25 USER: our text says "Gihren's Ambition"; the game's art GIHREN'S GREED stays; the README may mention "also known as Gihren's Greed".
- 2026-12-25 USER: the guide disc (sold separately, June 29, 2000) gets its own GitHub repo, with a note that "All Voices" needs Disc 1 of the main game. Discs 1 + 2 share one repo.
- 2026-12-25 USER: the title screen logo is to be in English (replaces the earlier "keep the logo art" for this game). "MOBILE SUIT GUNDAM: GIHREN'S AMBITION / BLOOD OF ZEON", disc 3 also "STRATEGY GUIDE" in gold (tools/logo.py). Reverse: drop logo.draw in tools/insert.py.
- 2026-12-25 USER: GitHub names: `gundam-gihren-bloodofzeon-psx1-en` (Discs 1 + 2) and `gundam-gihren-bloodofzeon-guide-psx1-en` (guide disc).
- 2026-12-25 Release patches are made from discs packed with `sd0.repack` (the original's packed bytes are kept wherever the contents are the same). Reverse: sd0.pack in tools/build_disc.py packall.
- 2026-12-29 USER: dialogue text slides in smoothly, as in Axis V 1.1 (the user saw it there and asked for the same here). Reverse: take wipe.make out of tools/insert.py. The guide disc got it as well (its voice list uses the same message box).
- 2026-12-29 USER: the guide disc (攻略指令書) is called "Strategy Instructions", as on the PS2 (replaces "Strategy Guide"; the original has no English name). Title screen, three disc messages, patch name. "Strategy Guide" / "Append Disc" only under "Also known as". Reverse: GOLD in tools/logo.py, script/ui.txt.
