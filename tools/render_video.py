"""Record assets/night-scene.svg into an animated WebP (or GIF) for the README.

Every frame is captured exactly in time with the animation (no dropped frames), rendered losslessly at
1000x470, then blended with neighbouring frames for a light motion blur.

Setup (once):  pip install playwright      # uses your installed Microsoft Edge, no browser download
Run:           python tools/render_video.py                 -> assets/night-scene.webp
               python tools/render_video.py --gif           -> assets/night-scene.gif
               python tools/render_video.py --seconds 2     -> quick test of the first 2 seconds
"""
import argparse
import subprocess
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "assets" / "night-scene.svg"
LOOP_SECONDS = 32
W, H = 1000, 470

ap = argparse.ArgumentParser()
ap.add_argument("--gif", action="store_true", help="write a GIF instead of WebP")
ap.add_argument("--seconds", type=float, default=LOOP_SECONDS, help="length to record")
ap.add_argument("--fps", type=int, default=30, help="output frames per second")
ap.add_argument("--scale", type=float, default=1.0, help="resolution multiplier")
ap.add_argument("--quality", type=int, default=100, help="WebP quality 0-100 (with --lossy)")
ap.add_argument("--lossy", action="store_true", help="smaller lossy WebP (can band in dark gradients)")
ap.add_argument("--out", type=Path, default=None)
args = ap.parse_args()

capture_fps = args.fps * 2  # capture at double rate, blend pairs/triples for motion blur
frames = round(args.seconds * capture_fps)
out = args.out or ROOT / "assets" / ("night-scene.gif" if args.gif else "night-scene.webp")

blur = "tmix=frames=3:weights='1 2 1'"
if args.gif:
    vf = f"{blur},fps={args.fps},split[a][b];[a]palettegen=stats_mode=diff:max_colors=256[p];[b][p]paletteuse=dither=sierra2_4a"
    codec = ["-loop", "0"]
else:
    vf = f"{blur},fps={args.fps}"
    codec = ["-c:v", "libwebp_anim", "-lossless", "0" if args.lossy else "1", "-quality", str(args.quality),
             "-compression_level", "4", "-loop", "0"]

ffmpeg = subprocess.Popen(
    ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(capture_fps),
     "-c:v", "png", "-i", "-", "-vf", vf, *codec, str(out)],
    stdin=subprocess.PIPE,
)

started = time.time()
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=args.scale)
    page.goto(SVG.as_uri())
    page.wait_for_timeout(300)
    page.evaluate("document.getAnimations().forEach(a => a.pause())")
    for i in range(frames):
        ms = i * 1000 / capture_fps
        page.evaluate("ms => document.getAnimations().forEach(a => { a.currentTime = ms })", ms)
        ffmpeg.stdin.write(page.screenshot(type="png"))
        if i % capture_fps == 0:
            print(f"\r{i / capture_fps:5.1f}s / {args.seconds:.0f}s", end="", flush=True)
    browser.close()

ffmpeg.stdin.close()
ffmpeg.wait()
print(f"\nwrote {out} ({out.stat().st_size / 1e6:.1f} MB) in {time.time() - started:.0f}s")
