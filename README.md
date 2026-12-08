# ELEVEN STEPS (*Elf Schritte*) — Klaus Störtebeker

> **Encode Club × Black Forest Labs `FLUX: In Production` — TV Series with RTL**
> **Creator:** Sang Vo (`AlphaRail Studio`) · **Encode Join Code:** `9748700a`
> **Visual Engine:** **100% Black Forest Labs FLUX** (`black-forest-labs/FLUX.2-klein-4B` local open-weight keyframes & character sheets; upgrading hero action beats to **FLUX 3 Video-with-Sound** for Final Cut)
> **Audio & Post:** `TangoFlux` cinematic foley/SFX + multi-voice dramatic narration + FFmpeg 2.39:1 anamorphic compositing (`-14.0 LUFS` EBU R128)

## Logline & RTL Distribution Strategy
*In 1401, ruthless Hanseatic trade barons starve the Baltic coast — until rogue captain Klaus Störtebeker and his "Equal Sharers" (Likedeeler) hijack the guild's gold fleet and turn piracy into a people's revolution, culminating in the impossible wager that forged a legend: eleven headless steps to save his crew.*

- **Format:** Flagship 8-episode swashbuckler event drama for **RTL Linear Primetime (20:15)** + extended cuts on **RTL+** + 60-second **9:16 vertical cliffhanger teasers**.

## Character Continuity Sheet (`100% FLUX.2-klein-4B`)
![Locked Character Reference Sheets](characters_sheet_2x2.png)

## 10-Shot Cold-Open Storyboard (`100% FLUX.2-klein-4B`)
![10-Shot Anamorphic Storyboard](storyboard_contact_sheet.png)

## Reproducible Pipeline (Every Seed & Prompt Logged)
1. **Series Bible & 10-Beat Script:** [`SERIES_BIBLE_AND_STORYBOARD.md`](SERIES_BIBLE_AND_STORYBOARD.md)
2. **Visual Generation (`FLUX.2-klein-4B`, `bfloat16`, `4` steps, locked seeds `4101–4104` & `5101–5110`):** [`generate_flux2_assets.py`](generate_flux2_assets.py) -> full reproducible metadata in [`flux_generation_manifest.json`](flux_generation_manifest.json).
3. **Animatic Assembly & Audio Mix (`TangoFlux` SFX + VO + 2.39:1 Anamorphic FFmpeg `-14.0 LUFS`):** [`assemble_wip_animatic.py`](assemble_wip_animatic.py).

## License
MIT License — see [`LICENSE`](LICENSE). All visuals generated exclusively with Black Forest Labs FLUX models.
