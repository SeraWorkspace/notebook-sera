import argparse
import asyncio
import base64
import io
import re
from pathlib import Path

import nbformat
from PIL import Image, ImageChops
from playwright.async_api import async_playwright

HIDE = "<style>.sp-static{display:none}</style>"
BAKED_RE = re.compile(r'<style>\.sp-static\{display:none\}</style><img class="sp-static"[^>]*>')
WIDTH_RE = re.compile(r"aspect-ratio:(\d+)/")
STILL = "<style>*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;transition:none!important}</style>"
PAGE = "<!DOCTYPE html><html><head><meta charset='utf-8'><style>html,body{margin:0;background:#fff}</style></head><body>{}</body></html>"
OUTPUT_TYPES = ("display_data", "execute_result")
LOSSLESS_MAX = 40_000
MARGIN = 12
ROOTS = ("methods", "canva", "config", ".")


def live_html(html):
    return BAKED_RE.sub("", html)


def still(html):
    return html.replace("</head>", STILL + "</head>")


def width_of(html):
    widths = [int(w) for w in WIDTH_RE.findall(html)]
    return max(widths) if widths else 900


def chart_outputs(nb):
    return [
        o
        for c in nb.cells
        if c.cell_type == "code"
        for o in c.outputs
        if o.output_type in OUTPUT_TYPES and "<iframe" in o.get("data", {}).get("text/html", "")
    ]


async def snapshot(context, html, settle):
    page = await context.new_page()
    await page.set_viewport_size({"width": width_of(html), "height": 300})
    await page.set_content(PAGE.replace("{}", still(html)), wait_until="load")
    await page.wait_for_timeout(settle)
    shot = await page.screenshot(full_page=True)
    await page.close()
    return webp(trimmed(Image.open(io.BytesIO(shot)).convert("RGB")))


def trimmed(im):
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    return im.crop((0, 0, im.width, min(im.height, box[3] + MARGIN))) if box else im


def webp(im):
    out = io.BytesIO()
    im.save(out, "WEBP", lossless=True, method=6)
    if out.tell() > LOSSLESS_MAX:
        out = io.BytesIO()
        im.save(out, "WEBP", quality=85, method=6)
    return base64.b64encode(out.getvalue()).decode()


def baked(html, picture):
    return HIDE + '<img class="sp-static" alt="chart" style="max-width:100%" src="data:image/webp;base64,' + picture + '">' + html


async def bake(paths, settle):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        for path in paths:
            nb = nbformat.read(str(path), as_version=4)
            outputs = chart_outputs(nb)
            for o in outputs:
                html = live_html(o.data["text/html"])
                o.data["text/html"] = baked(html, await snapshot(context, html, settle))
            if outputs:
                nbformat.write(nb, str(path))
            print(f"{path}: {len(outputs)} charts")
        await browser.close()


def notebooks(targets):
    found = []
    for t in targets or ROOTS:
        p = Path(t)
        found += sorted(p.glob("*.ipynb")) if p.is_dir() else [p]
    return found


def main():
    parser = argparse.ArgumentParser(description="Add a static picture of every chart output, shown where notebook viewers do not run scripts.")
    parser.add_argument("paths", nargs="*", help="notebooks or folders, the whole repository by default")
    parser.add_argument("--settle", type=int, default=900, help="milliseconds to wait for chart methods to finish drawing")
    args = parser.parse_args()
    asyncio.run(bake(notebooks(args.paths), args.settle))


if __name__ == "__main__":
    main()
