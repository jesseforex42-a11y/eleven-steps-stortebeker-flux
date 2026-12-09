#!/usr/bin/env python3
"""Assemble ELEVEN STEPS (Störtebeker) V2 LIVE-ACTION FINAL CUT — Encode Club x Black Forest Labs FLUX: In Production.
Upgrades the FLUX.2-klein-4B keyframes into 100% live-action 24fps motion via Google Flow Veo 3.1 - Lite:
  - 16:9 1920x1080p24fps 2.39:1 Anamorphic Broadcast Cold Open (`eleven_steps_final_16x9.mp4`)
  - 9:16 1080x1920 RTL+ Vertical Drama Companion Cut (`eleven_steps_final_9x16.mp4`)
Preserves our FLUX.2-klein-4B visual design & character consistency, original ACE-Step-1.5 North Sea
cello & war-drum orchestral score, TangoFlux stereo SFX, multi-voice dramatic VO, burned-in subtitles,
and EBU R128 -14.0 LUFS broadcast mastering.
"""
from __future__ import annotations

import asyncio
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path("/mnt/d/03-ai-content-data/bounty-factory/builds/encode-2026-flux-eleven-steps")
FLOW_DIR = ROOT / "flow_clips"
AUDIO_DIR = ROOT / "audio"
TMP_DIR = Path("/tmp/eleven_steps_final_v2_flow")
TMP_DIR.mkdir(parents=True, exist_ok=True)

OUT_16X9 = ROOT / "eleven_steps_final_16x9.mp4"
OUT_9X16 = ROOT / "eleven_steps_final_9x16.mp4"
OUT_SHEET = ROOT / "final_cut_contact_sheet_v2_flow.png"

FONT_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

SHOTS = [
    ("S01", 7.4, "HAMBURG · GRASBROOK SCAFFOLD · 1401",
     "en-GB-RyanNeural", "Hamburg, fourteen oh one. Eleven chained sailors kneeling in the rain.", 0.8),
    ("S02", 7.6, "",
     "en-GB-RyanNeural", "Mayor Miles offers a cruel wager: walk past your crew without a head, and every man you pass lives.", 0.4),
    ("S03_v2", 5.5, "",
     "en-US-AndrewNeural", "Then watch me walk.", 1.0),
    ("S04", 7.4, "SIX MONTHS EARLIER · NORTH SEA",
     "en-US-AndrewNeural", "Six months earlier, the Hanseatic League owned every port, every ship, and every coin on the Baltic.", 0.5),
    ("S05", 7.4, "",
     "en-US-AndrewNeural", "Until Klaus Störtebeker and the Equal Sharers struck from the storm fog.", 0.4),
    ("S06", 7.6, "",
     "en-US-AndrewNeural", "They built empires on empty bellies. We take their gold, and split every ounce down to the deckhands.", 0.4),
    ("S07", 7.4, "THE LIKEDEELER · EQUAL SHARERS",
     "en-US-AndrewNeural", "Outlaws to the merchants. Legends to the coast.", 0.7),
    ("S08", 7.4, "",
     "en-GB-SoniaNeural", "Klaus, Hamburg bought twenty warships and sealed Helgoland. It is a trap!", 0.5),
    ("S09", 7.6, "",
     "en-US-AndrewNeural", "Let them burn the sea. A crew like ours does not surrender.", 0.5),
    ("S10", 9.8, "ELEVEN STEPS · STÖRTEBEKER",
     "en-US-AndrewNeural", "One step... for every man who refused to kneel.", 0.6),
]


def run(cmd: list[str]) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"CMD FAILED ({res.returncode}): {' '.join(cmd[:10])}\n{res.stderr[-900:]}")
    return res.stdout + "\n" + res.stderr


def esc_dt(s: str) -> str:
    return s.replace("'", "\u2019").replace("\\", "\\\\").replace(":", "\\:").replace("%", "\\%")


async def synth_vo() -> list[tuple[str, float, Path]]:
    import edge_tts

    vo_files: list[tuple[str, float, Path]] = []
    t_cursor = 0.0
    for sid, dur, _, voice, text, delay in SHOTS:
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


def build_clips(vertical: bool = False) -> tuple[Path, float]:
    clips: list[Path] = []
    tag = "9x16" if vertical else "16x9"
    total_dur = 0.0
    for idx, (sid, dur, caption, _, vo_text, _) in enumerate(SHOTS):
        src = FLOW_DIR / f"{sid}.mp4"
        if not src.exists():
            raise FileNotFoundError(f"Missing Flow clip: {src}")
        clip = TMP_DIR / f"clip_{tag}_{sid}.mp4"
        if vertical:
            vf = [
                "fps=24",
                "tpad=stop_mode=clone:stop_duration=3.0",
                "scale=-2:1920:flags=lanczos",
                "crop=1080:1920:(iw-1080)/2:0",
                "unsharp=5:5:0.45:3:3:0.0",
                "eq=contrast=1.05:saturation=1.05",
                "drawbox=x=0:y=ih-300:w=iw:h=300:color=black@0.46:t=fill",
            ]
            if caption and sid != "S10":
                vf.append(
                    f"drawtext=fontfile={FONT_SERIF_B}:text='{esc_dt(caption)}':fontcolor=#F3EFE6:fontsize=30:"
                    f"x=(w-text_w)/2:y=110:shadowcolor=black@0.9:shadowx=2:shadowy=2:"
                    f"alpha='if(lt(t,0.6),t/0.6,if(lt(t,{dur-0.8}),1,({dur}-t)/0.8))'"
                )
            if sid != "S10":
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
                    f"drawtext=fontfile={FONT_SANS}:text='FLUX.2-KLEIN-4B · VEO 3.1 · ACE-STEP-1.5 · TANGOFLUX':fontcolor=#9CA3AF:fontsize=19:"
                    f"x=(w-text_w)/2:y=h-150:alpha='if(lt(t,6.4),0,min(1,(t-6.4)/0.6))'"
                )
                vf.append(f"fade=t=out:st={dur-0.7}:d=0.7")
        else:
            vf = [
                "fps=24",
                "tpad=stop_mode=clone:stop_duration=3.0",
                "scale=1920:1080:flags=lanczos",
                "unsharp=5:5:0.45:3:3:0.0",
                "drawbox=x=0:y=0:w=iw:h=118:color=black@0.98:t=fill",
                "drawbox=x=0:y=ih-118:w=iw:h=118:color=black@0.98:t=fill",
                "eq=contrast=1.05:saturation=1.05",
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
                    f"drawtext=fontfile={FONT_SANS}:text='FINAL CUT · BLACK FOREST LABS FLUX.2-KLEIN-4B + VEO 3.1 + ACE-STEP-1.5 + TANGOFLUX · ALPHARAIL STUDIO':fontcolor=#9CA3AF:fontsize=17:"
                    f"x=(w-text_w)/2:y=h-72:alpha='if(lt(t,6.4),0,min(1,(t-6.4)/0.6))'"
                )
                vf.append(f"fade=t=out:st={dur-0.7}:d=0.7")

        if sid != "S10":
            vf.append("fade=t=in:st=0:d=0.6" if idx == 0 else "fade=t=in:st=0:d=0.20")
            vf.append(f"fade=t=out:st={dur-0.22}:d=0.22")

        run([
            "ffmpeg", "-y", "-threads", "6",
            "-i", str(src),
            "-vf", ",".join(vf),
            "-t", f"{dur:.2f}",
            "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            str(clip),
        ])
        clips.append(clip)
        total_dur += dur

    cl = TMP_DIR / f"concat_{tag}.txt"
    cl.write_text("\n".join(f"file '{c}'" for c in clips) + "\n")
    out_raw = TMP_DIR / f"video_{tag}.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(cl), "-c", "copy", str(out_raw)])
    return out_raw, total_dur


def mix_audio(score_wav: Path, sfx_bed: Path, vo_files: list[tuple[str, float, Path]], total_dur: float) -> Path:
    out_wav = TMP_DIR / "final_audio_v2.wav"
    inputs = ["-i", str(score_wav), "-i", str(sfx_bed)]
    fc = [
        f"[0:a]atrim=0:{total_dur:.2f},afade=t=in:st=0:d=0.8,afade=t=out:st={total_dur-1.8:.2f}:d=1.8,volume=0.48[bgm]",
        f"[1:a]atrim=0:{total_dur:.2f},afade=t=in:st=0:d=0.5,afade=t=out:st={total_dur-1.5:.2f}:d=1.5,volume=0.32[sfx]",
        "[bgm][sfx]amix=inputs=2:duration=first:normalize=0,aresample=48000[bed]",
    ]
    vo_labels = []
    for i, (_, t_sec, wav) in enumerate(vo_files, start=2):
        inputs.extend(["-i", str(wav)])
        ms = int(round(t_sec * 1000))
        lbl = f"vo{i}"
        fc.append(f"[{i}:a]adelay={ms}|{ms},volume=1.35[{lbl}]")
        vo_labels.append(f"[{lbl}]")
    fc.append(f"{''.join(vo_labels)}amix=inputs={len(vo_labels)}:duration=longest:dropout_transition=0:normalize=0,aresample=48000[vo_bus]")
    fc.append("[vo_bus]asplit=2[vo_sc][vo_mix]")
    fc.append("[bed][vo_sc]sidechaincompress=threshold=0.025:ratio=6:attack=40:release=350:makeup=1[bed_duck]")
    fc.append("[bed_duck][vo_mix]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,loudnorm=I=-14.0:TP=-1.5:LRA=9[aout]")
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[aout]", "-t", f"{total_dur:.2f}", "-ar", "48000", "-ac", "2", str(out_wav)])
    return out_wav


def main() -> None:
    t0 = time.time()
    print("[1/4] Synthesizing multi-voice dramatic VO...", flush=True)
    vo_files = asyncio.run(synth_vo())

    print("[2/4] Assembling 16:9 1080p24fps Anamorphic Live-Action Final Cut (FLUX -> Veo 3.1)...", flush=True)
    vid_16, total_dur = build_clips(vertical=False)

    print("[3/4] Mixing ACE-Step-1.5 North Sea score + TangoFlux stereo SFX + VO (-14.0 LUFS)...", flush=True)
    master_wav = mix_audio(AUDIO_DIR / "eleven_steps_score.wav", AUDIO_DIR / "tangoflux_sfx_bed.wav", vo_files, total_dur)
    run([
        "ffmpeg", "-y", "-i", str(vid_16), "-i", str(master_wav),
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(OUT_16X9),
    ])

    print("[4/4] Assembling 9:16 RTL+ Vertical Drama Companion Cut...", flush=True)
    vid_9, _ = build_clips(vertical=True)
    run([
        "ffmpeg", "-y", "-i", str(vid_9), "-i", str(master_wav),
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(OUT_9X16),
    ])

    # Extract 10-shot visual QA contact sheet (5x2)
    sheet = Image.new("RGB", (480 * 5, 270 * 2), (6, 8, 12))
    draw = ImageDraw.Draw(sheet)
    t_cur = 0.0
    for idx, (sid, dur, *_rest) in enumerate(SHOTS):
        ts = t_cur + (3.2 if sid == "S10" else dur * 0.5)
        fp = TMP_DIR / f"frame_{sid}.png"
        run(["ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(OUT_16X9), "-vframes", "1", str(fp)])
        im = Image.open(fp).resize((480, 270), Image.LANCZOS)
        x = (idx % 5) * 480
        y = (idx // 5) * 270
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 135, y + 28], fill=(0, 0, 0))
        draw.text((x + 12, y + 10), f"{sid} t={ts:.1f}s", fill=(245, 210, 100))
        t_cur += dur
    sheet.save(OUT_SHEET)

    ebur = run(["ffmpeg", "-i", str(OUT_16X9), "-af", "ebur128=framelog=quiet", "-f", "null", "-"])
    lufs = [l.strip() for l in ebur.splitlines() if "I:" in l and "LUFS" in l]
    print(f"DONE_ELEVEN_STEPS_FLOW_V2 in {time.time()-t0:.1f}s | dur={total_dur:.2f}s | 16x9={OUT_16X9.stat().st_size/1e6:.2f}MB | 9x16={OUT_9X16.stat().st_size/1e6:.2f}MB | {lufs[-1] if lufs else ''}", flush=True)


if __name__ == "__main__":
    main()
