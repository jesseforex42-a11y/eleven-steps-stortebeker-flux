# ELEVEN STEPS — Störtebeker (RTL Original Series Cold Open)

**Encode Club × Black Forest Labs — FLUX: In Production (`TV Series with RTL` Track)**  
Produced by **AlphaRail Studio** (`jesseforex42@gmail.com`) | License: **MIT**

## Live Deliverables (Final Cut + RTL+ Vertical Companion)
- **16:9 Broadcast Final Cut (1080p 24fps, 2.39:1 Anamorphic, 77s, -13.5 LUFS):** https://youtu.be/HKZCc8nxeG0
- **9:16 RTL+ Vertical Drama Companion Cut (1080×1920 24fps, 77s):** https://youtu.be/jwlWC7hseZY
- **WIP Checkpoint Cut (Submitted Dec 8):** https://youtu.be/qc6GM1MSuYQ

## Production Pipeline (100% Official Black Forest Labs FLUX.2 + Local Generative Audio)
1. **Visual Keyframes & Character Continuity (`generate_flux2_assets.py`):**
   - Generated 4 locked 1024×1024 character sheets (`characters_sheet_2x2.png`: Klaus Störtebeker, Greta von Lübeck, Gödeke Michels, Mayor Kersten Miles) + 10 anamorphic 1280×720 keyframes (`S01..S10`, including upgraded `S03_v2.png` hammered Damascus executioner's blade) using **`black-forest-labs/FLUX.2-klein-4B`** (`diffusers`, `Flux2KleinPipeline`, `bfloat16`, RTX 4090).
2. **Original Orchestral Score (`ACE-Step-1.5`):**
   - Composed an 84s 48kHz stereo North Sea dark-cello, Viking war-drum, and storm-brass orchestral score (`audio/eleven_steps_score.wav`).
3. **Stereo Sound Effects (`TangoFlux`):**
   - Generated 3 layered cinema SFX stems (harbor rainstorm & bronze bell, North Sea gale & naval cannons, burning ship climax) via `declare-lab/TangoFlux`.
4. **Broadcast Mastering (`assemble_final_cut.py`):**
   - Multi-voice English narration (`edge-tts`), sidechain-ducked orchestral + SFX bed under dialogue, burned-in cinema subtitles, and EBU R128 broadcast loudness normalization (`-13.5 LUFS`).

## Contact Sheets
- [`characters_sheet_2x2.png`](characters_sheet_2x2.png)
- [`storyboard_contact_sheet.png`](storyboard_contact_sheet.png)
- [`final_cut_contact_sheet.png`](final_cut_contact_sheet.png)
- Full Series Bible & Beat Sheet: [`SERIES_BIBLE_AND_STORYBOARD.md`](SERIES_BIBLE_AND_STORYBOARD.md)
