#!/usr/bin/env python3
"""render.py <work>: Codex draws each slide's art, headless Chrome lays out 1080x1350 JPGs."""
import html, json, os, re, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# the config.toml default can be a model the ChatGPT login rejects; override with this env var
MODEL = os.environ.get("HOW_I_SEE_CODEX_MODEL", "gpt-6-luna")
STYLES = {
    "wojak": "crude hand-drawn Wojak internet-meme style: wobbly black MS-Paint outlines, bald tired "
             "character, mostly black and white with a few flat colour accents",
    "line": "clean hand-drawn line caricature: confident black outlines, face, skin and hands left pure white, "
            "flat grey/black clothing, "
            "muted pastel floating doodle props around the character",
}
PAGE = """<!doctype html><meta charset=utf-8><style>
*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;background:#fff;color:#000;display:flex;
flex-direction:column;align-items:center;padding:70px 70px 80px;
font-family:'Helvetica Neue','PingFang TC',sans-serif;text-align:center}}
header{{display:flex;align-items:center;gap:28px;font-size:68px;font-weight:700;line-height:1.15}}
header span{{text-wrap:balance}}
header img{{width:120px;height:120px;border-radius:50%;object-fit:contain}}
main{{flex:1;min-height:0;width:100%;margin:30px 0}}
main img{{width:100%;height:100%;object-fit:contain;filter:brightness(1.04)}}
p{{font-size:56px;line-height:1.25;font-weight:500;text-wrap:balance}}
</style><header>{avatar}<span>{name}</span></header><main><img src="{art}"></main><p>{caption}</p>"""


def draw(work, slide, art):
    refs = [SKILL / "references" / f"style-{slide['style']}.jpg"]
    likeness = ""
    if slide.get("likeness"):
        refs.append(work / slide["avatar"])
        likeness = " The second attached image is the person to caricature; keep them recognisable."
    prompt = (
        "Call your image generation tool exactly once to make a square illustration, then stop. Do not "
        "run shell commands or save, copy or check any file. "
        f"Style: {STYLES[slide['style']]}. The first attached image shows the drawing "
        f"style only; do not copy its content.{likeness} Scene: {slide['scene']}. Pure white background, "
        "whole drawing inside the frame. No title, caption, logo header or watermark; the only words "
        "allowed are those the scene asks for."
    )
    cmd = ["codex", "exec", "-m", MODEL, "--skip-git-repo-check", "-s", "read-only", "-C", str(art.parent)]
    for r in refs:
        cmd += ["-i", str(r)]
    run = subprocess.run(cmd + ["-"], input=prompt, text=True, capture_output=True, timeout=900)
    # Codex keeps its images per session; asking the model to move the file itself proved unreliable
    sid = re.search(r"session id: (\S+)", run.stderr)
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    made = sorted((home / "generated_images" / sid[1]).glob("*.png"), key=os.path.getmtime) if sid else []
    if run.returncode or not made:
        sys.exit(f"codex made no image (exit {run.returncode}):\n{run.stderr[-2000:]}")
    shutil.copy(made[-1], art)


def main():
    work = Path(sys.argv[1]).expanduser().resolve()
    data = json.loads((work / "slides.json").read_text())
    slides, langs = data["slides"], data["langs"]
    # fail before spending any image generation
    assert 2 <= len(slides) <= 10, "Instagram carousel here: 2-10 slides"
    for s in slides:
        assert s["style"] in STYLES, f"unknown style {s['style']}"
        assert all(l in s["name"] and l in s["caption"] for l in langs), f"missing language: {s['name']}"
        assert not s.get("avatar") or (work / s["avatar"]).is_file(), f"missing {s['avatar']}"
        assert not s.get("likeness") or s.get("avatar"), "likeness needs an avatar"
    (work / "art").mkdir(exist_ok=True)
    for i, s in enumerate(slides, 1):
        n = f"{i:02d}"
        art = work / "art" / f"{n}.png"
        if not art.exists():
            draw(work, s, art)
        for lang in langs:
            out = work / "out" / lang
            out.mkdir(parents=True, exist_ok=True)
            page, png, jpg = out / f"{n}.html", out / f"{n}.png", out / f"{n}.jpg"
            avatar = f'<img src="{(work / s["avatar"]).as_uri()}">' if s.get("avatar") else ""
            page.write_text(PAGE.format(avatar=avatar, art=art.as_uri(),
                                        name=html.escape(s["name"][lang]),
                                        caption=html.escape(s["caption"][lang])))
            subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                            "--force-device-scale-factor=1", "--window-size=1080,1350",
                            f"--screenshot={png}", page.as_uri()],
                           check=True, capture_output=True, timeout=120)
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "92",
                            str(png), "--out", str(jpg)], check=True, capture_output=True)
            size = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(jpg)],
                                  capture_output=True, text=True, check=True).stdout.split()
            assert size[-3] == "1080" and size[-1] == "1350", f"wrong size: {jpg} {size}"
            page.unlink()
            png.unlink()
            print(jpg)


if __name__ == "__main__":
    main()
