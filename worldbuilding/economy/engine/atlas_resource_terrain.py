"""Sample the active Atlas frame with the same offline terrain engine used by the map."""

import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from playwright.sync_api import sync_playwright


TERRAIN_EXPORT = """
  window.exportResourceTerrain = () => {
    const annual = terrain();
    const original = world.climate;
    const samples = ["January", "July"].map(season => {
      world.climate = {...original, season};
      invalidateTerrain();
      return terrain().temp;
    });
    world.climate = original;
    invalidateTerrain();
    const meta = JSON.stringify({step: STEP, width: NX, height: NY, biomes: bioKeys});
    download(meta, "terrain.json");
    download(new Blob([annual.h, annual.rain, annual.temp, ...samples, annual.land, annual.bio]), "terrain.bin");
  };
"""


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"The Atlas build has an unexpected layout near {before!r}")
    return source.replace(before, after, 1)


def embed_project(atlas, serialized):
    match = re.search(r'<script\b(?=[^>]*\bid="campaign")(?=[^>]*\btype="application/json")[^>]*>(.*?)</script>', atlas, re.DOTALL)
    if match is None:
        raise ValueError("Missing embedded data: campaign")
    first, last = match.span(1)
    return atlas[:first] + serialized.replace("<", r"\u003c") + atlas[last:]


def sample_terrain(atlas, project, *, chrome=None):
    text = atlas.read_text(encoding="utf-8-sig")
    text = embed_project(text, json.dumps(project, ensure_ascii=False, separators=(",", ":")))
    end = "  start();\n})();\n</script>"
    text = replace_once(text, end, TERRAIN_EXPORT + end)
    with TemporaryDirectory(prefix="pc-resource-terrain-") as directory:
        file = Path(directory) / "atlas.html"
        file.write_text(text, encoding="utf-8")
        with sync_playwright() as playwright:
            launch = {"headless": True}
            if chrome:
                launch["executable_path"] = str(chrome)
            else:
                installed = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
                if installed.is_file():
                    launch["executable_path"] = str(installed)
            browser = playwright.chromium.launch(**launch)
            try:
                page = browser.new_page(offline=True, accept_downloads=True)
                page.goto(file.as_uri())
                page.wait_for_selector('body[data-ready="yes"]', timeout=55_000, state="attached")
                with page.expect_download(lambda item: item.suggested_filename == "terrain.json") as metadata:
                    with page.expect_download(lambda item: item.suggested_filename == "terrain.bin") as binary:
                        page.evaluate("window.exportResourceTerrain()")
                meta = json.loads(metadata.value.path().read_bytes())
                content = binary.value.path().read_bytes()
            finally:
                browser.close()
    shape = (meta["height"], meta["width"])
    cells = shape[0] * shape[1]
    if len(content) != 22 * cells:
        raise ValueError("Unexpected Atlas terrain export size.")
    fields = {}
    for i, key in enumerate(("elevation", "rain", "annual", "january", "july", "land", "biome")):
        dtype, offset = ("<f4", i * 4) if i < 5 else ("u1", 20 + i - 5)
        fields[key] = np.frombuffer(content, dtype, cells, offset * cells).reshape(shape)
    return {"step": meta["step"], "biomes": meta["biomes"], **fields}
