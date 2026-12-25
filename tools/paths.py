"""Where the outside programs and the discs live (installs shared with Space Griffon, not copied)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAUDE = r"D:\Claude"
EXT = os.environ.get("YM_EXT", os.path.join(CLAUDE, "Space Griffon", "tools", "ext"))
REDUX = os.path.join(EXT, "pcsx-redux", "pcsx-redux.exe")
DUCKSTATION = os.path.join(EXT, "duckstation", "duckstation-qt-x64-ReleaseLTCG.exe")
BIOS_JP = os.path.join(EXT, "duckstation", "bios", "SCPH1000.BIN")
BIOS_US = os.path.join(EXT, "duckstation", "bios", "SCPH1001.BIN")
FFMPEG = os.path.join(EXT, "ffmpeg", "ffmpeg.exe")
FFPROBE = os.path.join(EXT, "ffmpeg", "ffprobe.exe")
GHIDRA = os.path.join(EXT, "ghidra_12.1.4_PUBLIC")
WHISPER = os.path.join(CLAUDE, "SubtitleEdit-Windows-x64")

G = "Kidou Senshi Gundam - Gihren no Yabou - Zeon no Keifu"
NAMES = {1: G + " (Japan) (Disc 1) (Earth Federation Disc) (Rev 1)",
         2: G + " (Japan) (Disc 2) (Zeon Disc) (Rev 1)",
         3: G + " - Kouryaku Shireisho (Japan)"}
CUES = {k: os.path.join(ROOT, n + ".cue") for k, n in NAMES.items()}
BINS = {k: os.path.join(ROOT, n + (".bin" if k == 3 else " (Track 1).bin")) for k, n in NAMES.items()}
DISCDIRS = {k: os.path.join(ROOT, "work", "disc%d" % k) for k in NAMES}   # files copied out of the discs
DISC, BIN, DISCDIR = CUES[1], BINS[1], DISCDIRS[1]
