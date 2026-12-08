#!/usr/bin/env python3
"""Generate 4 locked character sheets + 10 anamorphic cinema keyframes using official Black Forest Labs FLUX.2-klein-4B."""
from __future__ import annotations

import gc
import json
import os
import time
from pathlib import Path

os.environ["HF_HOME"] = "/mnt/d/ai-models/huggingface-cache"
os.environ["HF_HUB_CACHE"] = "/mnt/d/ai-models/huggingface-cache/hub"

import torch
from diffusers import Flux2KleinPipeline
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/mnt/d/03-ai-content-data/bounty-factory/builds/encode-2026-flux-eleven-steps")
CHAR_DIR = ROOT / "characters"
KEY_DIR = ROOT / "keyframes"
CHAR_DIR.mkdir(parents=True, exist_ok=True)
KEY_DIR.mkdir(parents=True, exist_ok=True)

MODEL_ID = "black-forest-labs/FLUX.2-klein-4B"

STYLE_ANCHOR = (
    "35mm anamorphic film still, European historical prestige television drama, "
    "storm-slate teal and warm torchlight amber color grading, wet textures, natural film grain, "
    "cinematic chiaroscuro lighting, shallow depth of field, photorealistic, ultra-detailed, no text, no watermark"
)

KLAUS = (
    "weathered 35-year-old Northern European pirate captain, salt-bleached dark brown hair swept back, "
    "faint scar across left eyebrow, intense steel-blue eyes, trimmed stubbled jaw, soaked charcoal wool naval greatcoat "
    "with tarnished brass compass clasp over open coarse linen shirt"
)
GRETA = (
    "sharp-featured 29-year-old Northern European woman navigator, ash-blonde braid under dark waxed canvas storm coat "
    "over deep emerald brocade collar, silver-gray eyes, wind-chapped cheeks, holding a brass astrolabe"
)
GODEKE = (
    "broad-shouldered 41-year-old North Sea quartermaster, braided copper-red beard, salt-crusted brown leather oilskin vest "
    "over heavy charcoal wool tunic, iron belt buckle, fierce defiant grin"
)
MILES = (
    "gaunt 54-year-old Hanseatic patrician lord mayor of Hamburg, swept silver hair, sharp aquiline nose, "
    "heavy crimson velvet robe trimmed with dark sable fur, ornate hammered gold chain of office, cold aristocratic glare"
)

CHARACTERS = [
    ("01_klaus_stortebeker", "KLAUS STÖRTEBEKER", 4101,
     f"Cinematic character portrait of {KLAUS}, holding a hammered pewter drinking cup, standing on a rain-slicked wooden ship deck in North Sea mist at dusk, {STYLE_ANCHOR}"),
    ("02_greta_von_lubeck", "GRETA VON LÜBECK", 4102,
     f"Cinematic character portrait of {GRETA}, standing beside a wet oak ship wheel under warm brass lantern light and dark Baltic storm clouds, {STYLE_ANCHOR}"),
    ("03_godeke_michels", "GÖDEKE MICHELS", 4103,
     f"Cinematic character portrait of {GODEKE}, resting a hand on a medieval iron boarding axe, ember sparks and sea spray behind him at twilight, {STYLE_ANCHOR}"),
    ("04_mayor_kersten_miles", "MAYOR KERSTEN MILES", 4104,
     f"Cinematic character portrait of {MILES}, standing inside a dark candlelit brick Gothic Hamburg council hall, maps and crimson wax seal behind him, {STYLE_ANCHOR}"),
]

KEYFRAMES = [
    ("S01", "S01 · GRASBROOK SCAFFOLD, HAMBURG 1401", 5101,
     f"Wide establishing cinematic shot of a rain-lashed timber execution scaffold on medieval Hamburg harbor at dusk in 1401, eleven chained sailors kneeling in wet mud before a dark crowd, flickering orange torches reflecting on wet cobblestones and dark Gothic brick Hanseatic warehouses, pouring rain, {STYLE_ANCHOR}"),
    ("S02", "S02 · THE WAGER", 5102,
     f"Dramatic over-the-shoulder two-shot in pouring dusk rain on a wet wooden scaffold: {KLAUS} kneeling calmly and staring defiantly up at {MILES} standing above him with cold contempt, torchlight rim light on wet faces and raindrops, {STYLE_ANCHOR}"),
    ("S03", "S03 · AXE RISE & LIGHTNING", 5103,
     f"Extreme dramatic low-angle close-up of rain streaming down a massive forged iron executioner's axe blade raised high against black storm clouds split by a blinding white lightning bolt over medieval Hamburg spires, embers and rain streaks, {STYLE_ANCHOR}"),
    ("S04", "S04 · NORTH SEA AMBUSH", 5104,
     f"Epic sweeping wide aerial sea shot of a towering medieval Hanseatic merchant cog battling massive dark North Sea storm waves and dense sea-fog as three sleek black Likedeeler raiding ships emerge swiftly from the mist with billowing dark sails, dramatic storm light, {STYLE_ANCHOR}"),
    ("S05", "S05 · CAPTAIN'S BOARDING", 5105,
     f"Dynamic tracking mid-shot of {KLAUS} leaping heroically through thick cannon smoke and flying wooden splinters onto the rain-drenched deck of a medieval treasure ship, charcoal wool coat billowing in the gale, glowing embers and grappling ropes in mid-air, {STYLE_ANCHOR}"),
    ("S06", "S06 · THE LIKEDEELER CREW", 5106,
     f"Cinematic two-character medium shot on a rolling storm-swept ship deck: {GRETA} sighting through a glowing brass astrolabe beside the wooden helm while {GODEKE} pries open an ironbound Hanseatic treasure chest overflowing with silver coins under warm lantern glow, {STYLE_ANCHOR}"),
    ("S07", "S07 · EQUAL SHARERS (LIKEDEELER)", 5107,
     f"Warm atmospheric crane shot of a torchlit midnight harbor wharf in medieval Friesland: jubilant impoverished dockworkers and families reaching up to catch shimmering silver coins and grain sacks thrown down from a wooden raiding ship, rich golden torchlight against cold midnight-blue sea, {STYLE_ANCHOR}"),
    ("S08", "S08 · THE HANSEATIC TRAP", 5108,
     f"Ominous slow-burn interior shot inside a vaulted candlelit Hamburg council chamber: {MILES} sliding a crimson wax-sealed naval war chart across a heavy oak table carved with the North Sea island of Helgoland, twenty miniature warship markers encircling it, dramatic shadow play, {STYLE_ANCHOR}"),
    ("S09", "S09 · HELGOLAND INFERNO", 5109,
     f"Spectacular night naval battle off sheer rocky cliffs of Helgoland: blazing tall canvas sails illuminating black churning storm waves with fiery orange reflections, {KLAUS} silhouetted against towering flames on a burning ship bow raising a steel cutlass, sparks filling the rainy night sky, {STYLE_ANCHOR}"),
    ("S10", "S10 · ELEVEN STEPS (CLIFFHANGER)", 5110,
     f"Powerful tight front close-up on the rain-drenched Grasbrook scaffold: {KLAUS} standing fearless and unbroken as heavy rain streams down his scarred weathered face, subtle defiant smirk directed toward his eleven kneeling crewmen in soft-focus background, single warm torch flame reflecting in his steel-blue eyes, {STYLE_ANCHOR}"),
]


def make_grid(items: list[tuple[Path, str]], cols: int, tile_w: int, tile_h: int, out_path: Path) -> None:
    rows = (len(items) + cols - 1) // cols
    pad = 16
    label_h = 34
    canvas = Image.new("RGB", (cols * tile_w + (cols + 1) * pad, rows * (tile_h + label_h) + (rows + 1) * pad), "#0B1014")
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
    for idx, (img_path, label) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * (tile_w + pad)
        y = pad + r * (tile_h + label_h + pad)
        im = Image.open(img_path).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill="#13222A")
        draw.text((x + 10, y + tile_h + 7), label, fill="#F3EFE6", font=font)
    canvas.save(out_path, quality=92)


def main() -> None:
    t0 = time.time()
    print(f"[FLUX2] Loading {MODEL_ID} with model_cpu_offload (bfloat16)...", flush=True)
    pipe = Flux2KleinPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.bfloat16)
    pipe.enable_model_cpu_offload()
    if hasattr(pipe, "vae") and hasattr(pipe.vae, "enable_tiling"):
        pipe.vae.enable_tiling()
    load_s = time.time() - t0
    print(f"[FLUX2] Pipeline ready in {load_s:.1f}s | offload=True", flush=True)

    manifest = {
        "model_id": MODEL_ID,
        "provider": "Black Forest Labs (Official Open-Weight FLUX.2)",
        "steps": 4,
        "guidance_scale": 1.0,
        "dtype": "bfloat16",
        "device": torch.cuda.get_device_name(0),
        "load_seconds": round(load_s, 2),
        "characters": [],
        "keyframes": [],
    }

    # Fast-fail smoke test on S01 first!
    for sid, label, seed, prompt in KEYFRAMES[:1]:
        ts = time.time()
        gen = torch.Generator(device="cpu").manual_seed(seed)
        img = pipe(prompt=prompt, width=1280, height=720, num_inference_steps=4, guidance_scale=1.0, generator=gen).images[0]
        out_p = KEY_DIR / f"{sid}.png"
        img.save(out_p)
        dt = time.time() - ts
        print(f"[SMOKE PASS] {sid} ({img.size}) in {dt:.2f}s -> {out_p}", flush=True)
        manifest["keyframes"].append({"id": sid, "label": label, "seed": seed, "size": list(img.size), "seconds": round(dt, 2), "path": str(out_p), "prompt": prompt})

    # Remaining keyframes S02..S10
    for sid, label, seed, prompt in KEYFRAMES[1:]:
        ts = time.time()
        gen = torch.Generator(device="cpu").manual_seed(seed)
        img = pipe(prompt=prompt, width=1280, height=720, num_inference_steps=4, guidance_scale=1.0, generator=gen).images[0]
        out_p = KEY_DIR / f"{sid}.png"
        img.save(out_p)
        dt = time.time() - ts
        print(f"[KEYFRAME] {sid} ({img.size}) in {dt:.2f}s", flush=True)
        manifest["keyframes"].append({"id": sid, "label": label, "seed": seed, "size": list(img.size), "seconds": round(dt, 2), "path": str(out_p), "prompt": prompt})

    # 4 Locked Character Reference Portraits (1024x1024)
    for cid, label, seed, prompt in CHARACTERS:
        ts = time.time()
        gen = torch.Generator(device="cpu").manual_seed(seed)
        img = pipe(prompt=prompt, width=1024, height=1024, num_inference_steps=4, guidance_scale=1.0, generator=gen).images[0]
        out_p = CHAR_DIR / f"{cid}.png"
        img.save(out_p)
        dt = time.time() - ts
        print(f"[CHARACTER] {cid} ({img.size}) in {dt:.2f}s", flush=True)
        manifest["characters"].append({"id": cid, "label": label, "seed": seed, "size": list(img.size), "seconds": round(dt, 2), "path": str(out_p), "prompt": prompt})

    # Build visual QA contact sheets
    make_grid([(Path(x["path"]), x["label"]) for x in manifest["characters"]], cols=2, tile_w=512, tile_h=512, out_path=ROOT / "characters_sheet_2x2.png")
    make_grid([(Path(x["path"]), x["label"]) for x in manifest["keyframes"]], cols=2, tile_w=640, tile_h=360, out_path=ROOT / "storyboard_contact_sheet.png")

    (ROOT / "flux_generation_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"[DONE] 14 FLUX.2-klein-4B assets + 2 contact sheets in {time.time()-t0:.1f}s!", flush=True)

    # Free VRAM cleanly
    del pipe
    gc.collect()
    torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
