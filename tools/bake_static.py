import argparse
import asyncio
import base64
import io
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import nbformat
from PIL import Image, ImageChops
from playwright.async_api import BrowserContext, async_playwright


HIDE_RULE = "<style>.sp-static{display:none}</style>"

STILL_RULE = (
    "<style>*,*::before,*::after{"
    "animation-duration:0s!important;"
    "animation-delay:0s!important;"
    "transition:none!important"
    "}</style>"
)

PAGE = (
    "<!DOCTYPE html><html><head><meta charset='utf-8'>"
    "<style>html,body{margin:0;background:#fff}</style>"
    "</head><body>{body}</body></html>"
)

BAKED_RE = re.compile(r'<style>\.sp-static\{display:none\}</style><img class="sp-static"[^>]*>')
WIDTH_RE = re.compile(r"aspect-ratio:(\d+)/")

OUTPUT_TYPES = frozenset({"display_data", "execute_result"})
ROOTS = ("methods", "canva", "config", "variants")
DEFAULT_WIDTH = 900


@dataclass(frozen=True, slots=True)
class PictureStyle:
    lossless_max: int = 40_000
    quality: int = 85
    margin: int = 12


class Picture:
    def __init__(self, png: bytes, style: PictureStyle = PictureStyle()) -> None:
        self.image = Image.open(io.BytesIO(png)).convert("RGB")
        self.style = style

    def trimmed(self) -> Image.Image:
        blank = Image.new("RGB", self.image.size, "white")
        box = ImageChops.difference(self.image, blank).getbbox()

        if not box:
            return self.image

        bottom = min(self.image.height, box[3] + self.style.margin)
        return self.image.crop((0, 0, self.image.width, bottom))

    def webp(self) -> str:
        image = self.trimmed()
        out = io.BytesIO()
        image.save(out, "WEBP", lossless=True, method=6)

        if out.tell() > self.style.lossless_max:
            out = io.BytesIO()
            image.save(out, "WEBP", quality=self.style.quality, method=6)

        return base64.b64encode(out.getvalue()).decode()


class ChartOutput:
    def __init__(self, output: dict) -> None:
        self.output = output

    @property
    def live_html(self) -> str:
        return BAKED_RE.sub("", self.output["data"]["text/html"])

    @property
    def width(self) -> int:
        widths = [int(w) for w in WIDTH_RE.findall(self.live_html)]
        return max(widths, default=DEFAULT_WIDTH)

    @property
    def still_page(self) -> str:
        body = self.live_html.replace("</head>", STILL_RULE + "</head>")
        return PAGE.replace("{body}", body)

    def bake(self, picture: str) -> None:
        image = (
            '<img class="sp-static" alt="chart" style="max-width:100%" '
            f'src="data:image/webp;base64,{picture}">'
        )
        self.output["data"]["text/html"] = HIDE_RULE + image + self.live_html

    @staticmethod
    def found_in(notebook) -> Iterator["ChartOutput"]:
        for cell in notebook.cells:
            if cell.cell_type != "code":
                continue

            for output in cell.outputs:
                html = output.get("data", {}).get("text/html", "")

                if output.output_type in OUTPUT_TYPES and "<iframe" in html:
                    yield ChartOutput(output)


class Camera:
    def __init__(self, context: BrowserContext, settle: int) -> None:
        self.context = context
        self.settle = settle

    async def shoot(self, chart: ChartOutput) -> str:
        page = await self.context.new_page()

        try:
            await page.set_viewport_size({"width": chart.width, "height": 300})
            await page.set_content(chart.still_page, wait_until="load")
            await page.wait_for_timeout(self.settle)
            png = await page.screenshot(full_page=True)
        finally:
            await page.close()

        return Picture(png).webp()


async def bake(paths: list[Path], settle: int) -> None:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()

        try:
            camera = Camera(await browser.new_context(), settle)

            for path in paths:
                notebook = nbformat.read(str(path), as_version=4)
                charts = list(ChartOutput.found_in(notebook))

                for chart in charts:
                    chart.bake(await camera.shoot(chart))

                if charts:
                    nbformat.write(notebook, str(path))

                print(f"{path}: {len(charts)} charts")
        finally:
            await browser.close()


def notebooks(targets: list[str]) -> list[Path]:
    found: list[Path] = []

    for target in targets or ROOTS:
        path = Path(target)
        found += sorted(path.glob("*.ipynb")) if path.is_dir() else [path]

    return found


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Add a static picture of every chart output, "
        "shown where notebook viewers do not run scripts.",
    )
    parser.add_argument(
        "paths",
        nargs="*",
        help="notebooks or folders, the whole repository by default",
    )
    parser.add_argument(
        "--settle",
        type=int,
        default=900,
        help="milliseconds to wait for chart methods to finish drawing",
    )
    args = parser.parse_args()

    asyncio.run(bake(notebooks(args.paths), args.settle))


if __name__ == "__main__":
    main()
