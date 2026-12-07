"""Capture README screenshots and the demo video from a running dashboard.

    python -m mj.website.app                     # in one terminal
    python mj/website/media/capture.py [screens|video|all]

Needs Playwright (`pip install playwright`) and Microsoft Edge or Chromium; ffmpeg for the MP4.
"""
import asyncio
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8050"
MEDIA = Path(__file__).resolve().parent
SHOTS = MEDIA / "screenshots"
DEMO = MEDIA / "demo" / "pixel-chicago-after-dark.mp4"
DESKTOP = {"width": 1920, "height": 1080}
SKIP_INTRO = "sessionStorage.setItem('cad-intro', '1')"


async def browser(p):
    try:
        return await p.chromium.launch(channel="msedge", headless=True)
    except Exception:
        return await p.chromium.launch(headless=True)


def save(png, name):
    out = SHOTS / f"pixel-{name}.webp"
    Image.open(png).convert("RGB").save(out, "WEBP", quality=84, method=6)
    print(f"{out.relative_to(MEDIA.parent.parent.parent)}  {out.stat().st_size // 1024} KB")


async def shot(page, name, tmp):
    png = Path(tmp) / f"{name}.png"
    await page.screenshot(path=str(png))
    save(png, name)


async def to(page, selector, block="start", wait=1800):
    await page.evaluate(f"document.querySelector({selector!r}).scrollIntoView({{block: {block!r}}})")
    await page.wait_for_timeout(wait)


async def step(page, name, wait=2200):
    await to(page, f'#ch03 .geo-step[data-step="{name}"]', "center", wait)


async def screens():
    SHOTS.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        async with async_playwright() as p:
            b = await browser(p)
            ctx = await b.new_context(viewport=DESKTOP)
            await ctx.add_init_script(SKIP_INTRO)
            page = await ctx.new_page()
            await page.goto(URL, wait_until="networkidle")
            await page.wait_for_timeout(2500)
            box = await page.locator(".hero-map").bounding_box()
            await page.mouse.move(box["x"] + box["width"] * 0.62, box["y"] + box["height"] * 0.36)
            await page.wait_for_timeout(500)
            await shot(page, "01-landing-page", tmp)

            await page.click("#ch02 .rank-row:nth-child(2)")
            await to(page, "#ch02 .ranking", "start", 2600)
            await page.evaluate("window.scrollBy(0, -90)")
            await page.wait_for_timeout(800)
            await shot(page, "02-anatomy-of-crime", tmp)

            await to(page, "#ch03", "start", 3000)
            await step(page, "density")
            await shot(page, "03-hidden-geography", tmp)
            await step(page, "compare", 2600)
            await shot(page, "04-kmeans-optics-comparison", tmp)

            await to(page, "#st-net", "center", 3000)
            await page.click("#st-top .top-rule >> nth=0")
            await page.wait_for_timeout(1500)
            await shot(page, "05-evidence-board", tmp)

            await to(page, "#ch05 .time-grid", "start", 2600)
            await page.evaluate("window.scrollTo(0, document.querySelector('#ch05 .time-grid').getBoundingClientRect().top + window.scrollY - 80)")
            await page.wait_for_timeout(900)
            await shot(page, "06-timeline-and-forecast", tmp)

            await to(page, "#ch06 .weather-grid", "start", 2400)
            await page.evaluate("window.scrollBy(0, -120)")
            await page.click(".atmo-card[data-atmo='rain']")
            await page.wait_for_timeout(1500)
            await shot(page, "07-atmospheric-intelligence", tmp)

            await page.goto(URL + "/explorer", wait_until="networkidle")
            await page.wait_for_timeout(3500)
            await shot(page, "08-explorer-records", tmp)

            await page.goto(URL + "/explorer?panel=forecast", wait_until="networkidle")
            await page.wait_for_timeout(3500)
            await page.evaluate("window.scrollTo(0, 180)")
            await page.wait_for_timeout(800)
            await shot(page, "08b-explorer-forecast", tmp)

            await page.goto(URL + "/explorer", wait_until="networkidle")
            await page.wait_for_timeout(2000)
            await page.click("button:has-text('Dec – Feb')")
            await page.wait_for_timeout(2500)
            await page.click("#ex-mapview label:has-text('Wards')")
            await page.wait_for_timeout(3000)
            await shot(page, "09-explorer-filtered", tmp)

            await page.goto(URL + "/explorer?panel=clusters", wait_until="networkidle")
            await page.wait_for_timeout(3500)
            await page.click("#ex-geo [data-geo-mode='optics']")
            await page.wait_for_timeout(1200)
            await page.click("#ex-geo .lg-row >> nth=1")
            await page.wait_for_timeout(1200)
            await page.evaluate("window.scrollTo(0, 260)")
            await page.wait_for_timeout(800)
            await shot(page, "10-explorer-clusters", tmp)
            await ctx.close()

            ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                      is_mobile=True, has_touch=True)
            await ctx.add_init_script(SKIP_INTRO)
            page = await ctx.new_page()
            await page.goto(URL, wait_until="networkidle")
            await page.wait_for_timeout(3000)
            await shot(page, "11-mobile-experience", tmp)
            await b.close()


async def glide(page, dy, steps=24, pause=40):
    for _ in range(steps):
        await page.mouse.wheel(0, dy / steps)
        await page.wait_for_timeout(pause)


async def video():
    DEMO.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        async with async_playwright() as p:
            b = await browser(p)
            ctx = await b.new_context(viewport=DESKTOP, record_video_dir=tmp, record_video_size=DESKTOP)
            page = await ctx.new_page()
            await page.goto(URL + "/?intro=1", wait_until="domcontentloaded")
            await page.wait_for_timeout(5600)
            box = await page.locator(".hero-map").bounding_box()
            for i in range(30):
                await page.mouse.move(box["x"] + box["width"] * (0.45 + i * 0.008), box["y"] + box["height"] * (0.55 - i * 0.008))
                await page.wait_for_timeout(45)
            await page.wait_for_timeout(600)

            await page.click(".hero-actions .btn--primary")
            await page.wait_for_timeout(1800)
            await page.click("#ch02 .rank-row:nth-child(2)")
            await page.wait_for_timeout(1300)
            await glide(page, 520)
            await page.wait_for_timeout(1400)
            await page.click("#ch02 .rank-row:nth-child(10)")
            await page.wait_for_timeout(1800)

            await to(page, "#ch03", "start", 1600)
            for s in ["density", "grid", "kmeans", "optics", "noise", "compare"]:
                await step(page, s, 1700)
            handle = await page.locator("#st-geo .split-handle").bounding_box()
            x, y = handle["x"] + handle["width"] / 2, handle["y"] + handle["height"] / 2
            await page.mouse.move(x, y)
            await page.mouse.down()
            for dx in list(range(0, -260, -12)) + list(range(-260, 140, 12)):
                await page.mouse.move(x + dx, y)
                await page.wait_for_timeout(16)
            await page.mouse.up()
            await page.wait_for_timeout(800)

            await to(page, "#ch04", "start", 1200)
            await glide(page, 1500, steps=40, pause=45)
            await to(page, "#st-net", "center", 1500)
            await page.click("#st-top .top-rule >> nth=0")
            await page.wait_for_timeout(2600)

            await to(page, "#ch05 .time-grid", "start", 2200)
            await page.wait_for_timeout(1600)
            await to(page, "#ch06 .weather-grid", "start", 1200)
            await page.hover(".atmo-card[data-atmo='rain']")
            await page.wait_for_timeout(1800)
            await page.hover(".atmo-card[data-atmo='snow']")
            await page.wait_for_timeout(1800)

            await page.keyboard.press("e")
            await page.wait_for_timeout(2600)
            await page.click("button:has-text('Dec – Feb')")
            await page.wait_for_timeout(2000)
            await page.click("#ex-mapview label:has-text('Wards')")
            await page.wait_for_timeout(2200)
            await page.click("#ex-panel label:has(input[value='forecast'])")
            await page.wait_for_timeout(2200)
            await page.click("#ex-panel label:has(input[value='clusters'])")
            await page.wait_for_timeout(2200)
            await page.click("#ex-geo [data-geo-mode='kmeans']")
            await page.wait_for_timeout(1500)
            await page.keyboard.press("Control+k")
            await page.wait_for_timeout(500)
            await page.keyboard.type("evidence", delay=70)
            await page.wait_for_timeout(900)
            await page.keyboard.press("Escape")
            await page.wait_for_timeout(600)
            webm = await page.video.path()
            await ctx.close()
            await b.close()
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            sys.exit(f"ffmpeg not found; raw recording was {webm}")
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-ss", "0.8", "-i", webm, "-t", "59",
                        "-vf", "fps=30,format=yuv420p",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-movflags", "+faststart", "-an",
                        str(DEMO)], check=True)
    print(f"{DEMO.relative_to(MEDIA.parent.parent.parent)}  {DEMO.stat().st_size // 1024} KB")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("screens", "all"):
        asyncio.run(screens())
    if what in ("video", "all"):
        asyncio.run(video())
