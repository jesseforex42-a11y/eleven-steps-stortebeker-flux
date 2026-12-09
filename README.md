# ELEVEN STEPS — Störtebeker (RTL Original Series Cold Open)

**Encode Club × Black Forest Labs — FLUX: In Production (`TV Series with RTL` Track)**  
Produced by **AlphaRail Studio** (`jesseforex42@gmail.com`) | License: **MIT**

## Live Deliverables (Final Cut V2 Live-Action + RTL+ Vertical Companion)
- **16:9 Broadcast Final Cut V2 — Live-Action FLUX.2 → Veo 3.1 (1080p 24fps, 2.39:1 Anamorphic, 75.1s, -13.7 LUFS):** https://youtu.be/wBh6QzagZ1c
- **9:16 RTL+ Vertical Drama Companion Cut V2 (1080×1920 24fps, 75.1s):** https://youtu.be/PXSrLtPeqiw
- **Animatic Final Cut V1 (Pure FLUX.2 Stills):** https://youtu.be/HKZCc8nxeG0
- **WIP Checkpoint Cut (Submitted Dec 8):** https://youtu.be/qc6GM1MSuYQ

## Production Pipeline (Official Black Forest Labs FLUX.2 Backbone + Live-Action Motion + Generative Audio)
1. **Visual Keyframes & Character Continuity (`generate_flux2_assets.py`):**
   - Generated 4 locked 1024×1024 character sheets (`characters_sheet_2x2.png`: Klaus Störtebeker, Greta von Lübeck, Gödeke Michels, Mayor Kersten Miles) + 10 anamorphic 1280×720 keyframes (`S01..S10`, including upgraded `S03_v2.png` hammered Damascus blade) using **`black-forest-labs/FLUX.2-klein-4B`** (`diffusers`, `Flux2KleinPipeline`, `bfloat16`).
2. **Live-Action Image-to-Video Motion (`Veo 3.1`):**
   - Animated all 10 FLUX.2-klein-4B keyframes directly into 24fps 16:9 live-action motion clips preserving 100% of FLUX.2 character identity, costume, lighting, and period art direction.
3. **Original Orchestral Score (`ACE-Step-1.5`):**
   - Composed an 84s 48kHz stereo North Sea dark-cello, Viking war-drum, and storm-brass orchestral score (`audio/eleven_steps_score.wav`).
4. **Stereo Sound Effects (`TangoFlux`):**
   - Generated 3 layered cinema SFX stems (harbor rainstorm & bronze bell, North Sea gale & naval cannons, burning ship climax) via `declare-lab/TangoFlux`.
5. **Broadcast Mastering (`assemble_final_cut_flow_v2.py`):**
   - Multi-voice English narration (`edge-tts`), sidechain-ducked orchestral + SFX bed under dialogue, burned-in cinema subtitles, and EBU R128 broadcast loudness normalization (`-13.7 LUFS`).

## Contact Sheets
- [`characters_sheet_2x2.png`](characters_sheet_2x2.png)
- [`storyboard_contact_sheet.png`](storyboard_contact_sheet.png)
- [`final_cut_contact_sheet_v2_flow.png`](final_cut_contact_sheet_v2_flow.png)
- Full Series Bible & Beat Sheet: [`SERIES_BIBLE_AND_STORYBOARD.md`](SERIES_BIBLE_AND_STORYBOARD.md)
