#!/usr/bin/env python3
"""Assemble ELEVEN STEPS (Störtebeker) FINAL CUT — Encode Club x Black Forest Labs FLUX: In Production.
Produces BOTH:
  - 16:9 1080p24fps 2.39:1 Anamorphic Broadcast Cold Open (`eleven_steps_final_16x9.mp4`)
  - 9:16 1080x1920 RTL+ Vertical Drama Companion Cut (`eleven_steps_final_9x16.mp4`)
Powered by official FLUX.2-klein-4B keyframes (with upgraded S03_v2 Damascus blade),
original ACE-Step-1.5 North Sea cello & war-drum orchestral score, TangoFlux stereo SFX,
multi-voice dramatic VO, burned-in English cinema subtitles, and EBU R128 -14.0 LUFS mastering.
"""
from __future__ import annotations

import asyncio
import shutil
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path("/mnt/d/03-ai-content-data/bounty-factory/builds/encode-2026-flux-eleven-steps")
KEY_DIR = ROOT / "keyframes"
AUDIO_DIR = ROOT / "audio"
TMP_DIR = Path("/tmp/eleven_steps_final")
TMP_DIR.mkdir(parents=True, exist_ok=True)

OUT_16X9 = ROOT / "eleven_steps_final_16x9.mp4"
OUT_9X16 = ROOT / "eleven_steps_final_9x16.mp4"
OUT_SHEET = ROOT / "final_cut_contact_sheet.png"

FONT_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

SHOTS = [
    # (img_stem, dur_s, motion, caption_top, voice, vo_text, vo_delay_s)
    ("S01", 7.5, "push_in", "HAMBURG · GRASBROOK SCAFFOLD · 1401",
     "en-GB-RyanNeural", "Hamburg, fourteen oh one. Eleven chained sailors kneeling in the rain.", 0.9),
    ("S02", 8.0, "slow_right", "",
     "en-GB-RyanNeural", "Mayor Miles offers a cruel wager: walk past your crew without a head, and every man you pass lives.", 0.5),
    ("S03_v2", 5.5, "whip_up", "",
     "en-US-AndrewNeural", "Then watch me walk.", 1.1),
    ("S04", 7.5, "pull_out", "SIX MONTHS EARLIER · NORTH SEA",
     "en-US-AndrewNeural", "Six months earlier, the Hanseatic League owned every port, every ship, and every coin on the Baltic.", 0.6),
    ("S05", 7.5, "push_fast", "",
     "en-US-AndrewNeural", "Until Klaus Störtebeker and the Equal Sharers struck from the storm fog.", 0.5),
    ("S06", 8.0, "slow_left", "",
     "en-US-AndrewNeural", "They built empires on empty bellies. We take their gold, and split every ounce down to the deckhands.", 0.5),
    ("S07", 7.5, "crane_up", "THE LIKEDEELER · EQUAL SHARERS",
     "en-US-AndrewNeural", "Outlaws to the merchants. Legends to the coast.", 0.8),
    ("S08", 7.5, "push_in", "",
     "en-GB-SoniaNeural", "Klaus, Hamburg bought twenty warships and sealed Helgoland. It is a trap!", 0.6),
    ("S09", 8.0, "push_fast", "",
     "en-US-AndrewNeural", "Let them burn the sea. A crew like ours does not surrender.", 0.6),
    ("S10", 10.0, "slow_push_title", "ELEVEN STEPS · STÖRTEBEKER",
     "en-US-AndrewNeural", "One step... for every man who refused to kneel.", 0.7),
]


def run(cmd: list[str]) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"CMD FAILED ({res.returncode}): {' '.join(cmd[:8])}\n{res.stderr[-900:]}")
    return res.stdout + "\n" + res.stderr


def esc_dt(s: str) -> str:
    return s.replace("'", "\u2019").replace("\\", "\\\\").replace(":", "\\:").replace("%", "\\%")


async def synth_vo() -> list[tuple[str, float, Path]]:
    import edge_tts

    vo_files: list[tuple[str, float, Path]] = []
    t_cursor = 0.0
    for sid, dur, _, _, voice, text, delay in SHOTS:
        mp3 = TMP_DIR / f"vo_{sid}.mp3"
        wav = TMP_DIR / f"vo_{sid}.wav"
        rate = "-6%" if voice == "en-GB-RyanNeural" else "-4%"
        pitch = "-6Hz" if voice == "en-GB-RyanNeural" else ("-4Hz" if voice == "en-US-AndrewNeural" else "+0Hz")
        comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
        await comm.save(str(mp3))
        run(["ffmpeg", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(wav)])
        vo_files.append((sid, t_cursor + delay, wav))
        t_cursor += dur
    return vo_files


def gen_tangoflux_sfx(total_dur: float) -> Path:
    bed = AUDIO_DIR / "tangoflux_sfx_bed.wav"
    if bed.exists() and bed.stat().st_size > 1_000_000:
        return bed
    sfx_script = TMP_DIR / "run_tangoflux.py"
    sfx_script.write_text("""
import os, gc, torch, soundfile as sf
os.environ["HF_HOME"] = "/mnt/d/ai-models/huggingface-cache"
from tangoflux import TangoFluxInference

model = TangoFluxInference(name="declare-lab/TangoFlux")
cues = [
    ("sfx_rain_bell.wav", "heavy medieval harbor rainstorm at dusk, distant deep bronze church bell tolling, wet footsteps on wood scaffold, moody atmosphere", 22),
    ("sfx_sea_battle.wav", "roaring North Sea ocean storm gale waves crashing on wooden sailing ship hull, distant naval cannons booming, creaking timber", 30),
    ("sfx_fire_climax.wav", "raging burning ship sails fire roar, clashing steel blades, dramatic thunderclap fading into tense heavy rain", 28),
]
for fname, prompt, dur in cues:
    audio = model.generate(prompt, steps=25, duration=dur)
    arr = audio.squeeze().cpu().numpy()
    if arr.ndim == 2:
        arr = arr.T
    sf.write(f"/tmp/eleven_steps_final/{fname}", arr, 44100)
del model; gc.collect(); torch.cuda.empty_cache()
""")
    res = subprocess.run(["/mnt/d/ai-models/tangoflux-venv/bin/python", str(sfx_script)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"TangoFlux failed: {res.stderr[-500:]}")
    run([
        "ffmpeg", "-y",
        "-i", str(TMP_DIR / "sfx_rain_bell.wav"),
        "-i", str(TMP_DIR / "sfx_sea_battle.wav"),
        "-i", str(TMP_DIR / "sfx_fire_climax.wav"),
        "-filter_complex",
        f"[0:a][1:a]acrossfade=d=1.5:c1=tri:c2=tri[a01];"
        f"[a01][2:a]acrossfade=d=1.5:c1=tri:c2=tri,aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total_dur:.2f}[out]",
        "-map", "[out]", str(bed),
    ])
    return bed


def build_clips(vertical: bool = False) -> Path:
    clips: list[Path] = []
    tag = "9x16" if vertical else "16x9"
    for idx, (sid, dur, motion, caption, _, vo_text, _) in enumerate(SHOTS):
        img = KEY_DIR / f"{sid}.png"
        clip = TMP_DIR / f"clip_{tag}_{sid}.mp4"
        frames = int(round(dur * 24))
        if vertical:
            w, h = 1080, 1920
            z = f"1+0.12*on/{frames}" if motion in ("push_in", "push_fast", "whip_up", "slow_push_title") else f"1.12-0.10*on/{frames}"
            x = "iw/2-(iw/zoom/2)"
            y = "ih/2-(ih/zoom/2)"
            vf = [
                "scale=2560:1440:flags=lanczos",
                "crop=810:1440:(iw-810)/2:0",
                "scale=1620:2880:flags=lanczos",
                f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={w}x{h}:fps=24",
                "eq=contrast=1.06:saturation=1.05",
                "drawbox=x=0:y=ih-300:w=iw:h=300:color=black@0.48:t=fill",
            ]
            if caption and sid != "S10":
                vf.append(
                    f"drawtext=fontfile={FONT_SERIF_B}:text='{esc_dt(caption)}':fontcolor=#F3EFE6:fontsize=30:"
                    f"x=(w-text_w)/2:y=110:shadowcolor=black@0.9:shadowx=2:shadowy=2:"
                    f"alpha='if(lt(t,0.6),t/0.6,if(lt(t,{dur-0.8}),1,({dur}-t)/0.8))'"
                )
            if sid != "S10":
                # Wrap subtitle cleanly for 9:16
                words = vo_text.split()
                mid = len(words) // 2
                line1 = " ".join(words[:mid]) if len(vo_text) > 46 else vo_text
                line2 = " ".join(words[mid:]) if len(vo_text) > 46 else ""
                vf.append(
                    f"drawtext=fontfile={FONT_SANS}:text='{esc_dt(line1)}':fontcolor=white@0.95:fontsize=30:"
                    f"x=(w-text_w)/2:y=h-230:shadowcolor=black@0.9:shadowx=2:shadowy=2"
                )
                if line2:
                    vf.append(
                        f"drawtext=fontfile={FONT_SANS}:text='{esc_dt(line2)}':fontcolor=white@0.95:fontsize=30:"
                        f"x=(w-text_w)/2:y=h-186:shadowcolor=black@0.9:shadowx=2:shadowy=2"
                    )
            else:
                vf.append("fade=t=out:st=5.2:d=0.6")
                vf.append(
                    f"drawtext=fontfile={FONT_SERIF_B}:text='ELEVEN STEPS':fontcolor=#F5EFE0:fontsize=76:"
                    f"x=(w-text_w)/2:y=(h-text_h)/2-50:alpha='if(lt(t,5.8),0,min(1,(t-5.8)/0.6))'"
                )
                vf.append(
                    f"drawtext=fontfile={FONT_SERIF_B}:text='STÖRTEBEKER  ·  RTL+ VERTICAL CUT':fontcolor=#D4A853:fontsize=26:"
                    f"x=(w-text_w)/2:y=(h-text_h)/2+42:alpha='if(lt(t,6.2),0,min(1,(t-6.2)/0.6))'"
                )
                vf.append(
                    f"drawtext=fontfile={FONT_SANS}:text='FLUX.2-KLEIN-4B · ACE-STEP-1.5 · TANGOFLUX':fontcolor=#9CA3AF:fontsize=20:"
                    f"x=(w-text_w)/2:y=h-150:alpha='if(lt(t,6.4),0,min(1,(t-6.4)/0.6))'"
                )
                vf.append(f"fade=t=out:st={dur-0.7}:d=0.7")
        else:
            if motion == "push_in":
                zp = f"zoompan=z='1+0.12*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
            elif motion == "pull_out":
                zp = f"zoompan=z='1.14-0.12*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
            elif motion == "push_fast":
                zp = f"zoompan=z='1+0.18*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
            elif motion == "slow_right":
                zp = f"zoompan=z='1.10':x='(iw-iw/zoom)*on/{frames}':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
            elif motion == "slow_left":
                zp = f"zoompan=z='1.10':x='(iw-iw/zoom)*(1-on/{frames})':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"
            elif motion == "whip_up":
                zp = f"zoompan=z='1.05+0.16*on/{frames}':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{frames})':d={frames}:s=1920x1080:fps=24"
            elif motion == "crane_up":
                zp = f"zoompan=z='1.12':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-0.8*on/{frames})':d={frames}:s=1920x1080:fps=24"
            else:
                zp = f"zoompan=z='1+0.10*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1920x1080:fps=24"

            vf = [
                "scale=2560:1440:flags=lanczos",
                zp,
                "drawbox=x=0:y=0:w=iw:h=118:color=black@0.98:t=fill",
                "drawbox=x=0:y=ih-118:w=iw:h=118:color=black@0.98:t=fill",
                "eq=contrast=1.06:saturation=1.05",
            ]
            if caption and sid != "S10":
                vf.append(
                    f"drawtext=fontfile={FONT_SERIF_B}:text='{esc_dt(caption)}':fontcolor=#F3EFE6:fontsize=28:"
                    f"x=(w-text_w)/2:y=44:alpha='if(lt(t,0.6),t/0.6,if(lt(t,{dur-0.8}),1,({dur}-t)/0.8))'"
                )
            if sid != "S10":
                vf.append(
                    f"drawtext=fontfile={FONT_SANS}:text='{esc_dt(vo_text)}':fontcolor=#F3EFE6@0.94:fontsize=25:"
                    f"x=(w-text_w)/2:y=h-74:shadowcolor=black@0.8:shadowx=1:shadowy=1"
                )
            else:
                vf.append("fade=t=out:st=5.2:d=0.6")
                vf.append(
                    f"drawtext=fontfile={FONT_SERIF_B}:text='ELEVEN STEPS':fontcolor=#F5EFE0:fontsize=88:"
                    f"x=(w-text_w)/2:y=(h-text_h)/2-44:alpha='if(lt(t,5.8),0,min(1,(t-5.8)/0.6))'"
                )
                vf.append(
                    f"drawtext=fontfile={FONT_SERIF_B}:text='STÖRTEBEKER  ·  AN RTL ORIGINAL SERIES COLD OPEN':fontcolor=#D4A853:fontsize=26:"
                    f"x=(w-text_w)/2:y=(h-text_h)/2+48:alpha='if(lt(t,6.2),0,min(1,(t-6.2)/0.6))'"
                )
                vf.append(
                    f"drawtext=fontfile={FONT_SANS}:text='FINAL CUT · BLACK FOREST LABS FLUX.2-KLEIN-4B + ACE-STEP-1.5 + TANGOFLUX · ALPHARAIL STUDIO':fontcolor=#9CA3AF:fontsize=18:"
                    f"x=(w-text_w)/2:y=h-72:alpha='if(lt(t,6.4),0,min(1,(t-6.4)/0.6))'"
                )
                vf.append(f"fade=t=out:st={dur-0.7}:d=0.7")

        if sid != "S10":
            if idx == 0:
                vf.append("fade=t=in:st=0:d=0.6")
            else:
                vf.append("fade=t=in:st=0:d=0.22")
            vf.append(f"fade=t=out:st={dur-0.25}:d=0.25")

        run([
            "ffmpeg", "-y", "-threads", "6",
            "-loop", "1", "-i", str(img),
            "-vf", ",".join(vf),
            "-t", f"{dur:.2f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            str(clip),
        ])
        clips.append(clip)

    cl = TMP_DIR / f"concat_{tag}.txt"
    cl.write_text("\n".join(f"file '{c}'" for c in clips) + "\n")
    out_raw = TMP_DIR / f"video_{tag}.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(cl), "-c", "copy", str(out_raw)])
    return out_raw


def mix_audio(score_wav: Path, sfx_bed: Path, vo_files: list[tuple[str, float, Path]], total_dur: float) -> Path:
    out_wav = TMP_DIR / "final_audio.wav"
    inputs = ["-i", str(score_wav), "-i", str(sfx_bed)]
    fc = [
        f"[0:a]atrim=0:{total_dur:.2f},afade=t=in:st=0:d=0.8,afade=t=out:st={total_dur-1.8:.2f}:d=1.8,volume=0.46[bgm]",
        f"[1:a]atrim=0:{total_dur:.2f},afade=t=in:st=0:d=0.5,afade=t=out:st={total_dur-1.5:.2f}:d=1.5,volume=0.32[sfx]",
        "[bgm][sfx]amix=inputs=2:duration=first:normalize=0,aresample=48000[bed]",
    ]
    vo_labels = []
    for idx, (sid, start_s, wav) in enumerate(vo_files, start=2):
        inputs.extend(["-i", str(wav)])
        ms = int(round(start_s * 1000))
        lbl = f"v{idx}"
        fc.append(f"[{idx}:a]adelay={ms}|{ms},volume=1.35[{lbl}]")
        vo_labels.append(f"[{lbl}]")
    fc.append(f"{''.join(vo_labels)}amix=inputs={len(vo_labels)}:duration=longest:normalize=0,aresample=48000[vo_raw]")
    fc.append("[vo_raw]asplit=2[vo_sc][vo_mix]")
    fc.append("[bed][vo_sc]sidechaincompress=threshold=0.025:ratio=6:attack=30:release=350[bed_duck]")
    fc.append("[bed_duck][vo_mix]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14.0:TP=-1.5:LRA=8[aout]")
    run([
        "ffmpeg", "-y", *inputs,
        "-filter_complex", ";".join(fc),
        "-map", "[aout]", "-t", f"{total_dur:.2f}",
        "-ar", "48000", "-ac", "2", str(out_wav),
    ])
    return out_wav


def main() -> None:
    t0 = time.time()
    total_dur = sum(s[1] for s in SHOTS)
    print(f"[1/4] Synthesizing multi-voice dramatic VO ({total_dur:.1f}s)...", flush=True)
    vo_files = asyncio.run(synth_vo())
    print("[2/4] Preparing TangoFlux stereo SFX + ACE-Step-1.5 score...", flush=True)
    sfx_bed = gen_tangoflux_sfx(total_dur)
    score_wav = AUDIO_DIR / "eleven_steps_score.wav"
    if not score_wav.exists():
        raise FileNotFoundError(f"Missing ACE-Step score: {score_wav}")
    master_wav = mix_audio(score_wav, sfx_bed, vo_files, total_dur)

    print("[3/4] Rendering 16:9 1080p24fps Anamorphic Final Cut...", flush=True)
    vid16 = build_clips(vertical=False)
    run([
        "ffmpeg", "-y", "-i", str(vid16), "-i", str(master_wav),
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(OUT_16X9),
    ])

    print("[4/4] Rendering 9:16 1080x1920 RTL+ Vertical Companion Cut...", flush=True)
    vid9 = build_clips(vertical=True)
    run([
        "ffmpeg", "-y", "-i", str(vid9), "-i", str(master_wav),
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(OUT_9X16),
    ])

    # 3x3 visual verification sheet
    run([
        "ffmpeg", "-y", "-i", str(OUT_16X9),
        "-vf", f"fps=9/{total_dur:.1f},scale=640:360,tile=3x3:padding=8:margin=8:color=0x0B1014",
        "-frames:v", "1", str(OUT_SHEET),
    ])
    ebur = run(["ffmpeg", "-i", str(OUT_16X9), "-af", "ebur128=framelog=quiet", "-f", "null", "-"])
    lufs = [l.strip() for l in ebur.splitlines() if "I:" in l and "LUFS" in l]
    shutil.rmtree(TMP_DIR, ignore_errors=True)
    print(f"DONE_FINAL_CUT in {time.time()-t0:.1f}s | 16x9={OUT_16X9.stat().st_size/1e6:.2f}MB | 9x16={OUT_9X16.stat().st_size/1e6:.2f}MB | {lufs[-1] if lufs else ''}")


if __name__ == "__main__":
    main()
