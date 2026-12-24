"""Add the resource viewer's data and Economy panel to an offline Atlas build."""

import argparse
import hashlib
import json
from pathlib import Path
import re


def embedded_json(page, script_id):
    match = re.search(
        rf'<script\b(?=[^>]*\bid="{re.escape(script_id)}")'
        r'(?=[^>]*\btype="application/json")[^>]*>(.*?)</script>',
        page,
        re.DOTALL,
    )
    if match is None:
        raise ValueError(f"Missing embedded data: {script_id}")
    return json.loads(match[1]), match.span(1)


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"The Atlas build has an unexpected layout near {before!r}")
    return source.replace(before, after, 1)


def project_with_economy(project_path, viewer_path):
    viewer = viewer_path.read_text(encoding="utf-8-sig")
    economy, _ = embedded_json(viewer, "atlas-data")
    raw = project_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != economy["source_sha256"]:
        raise ValueError("The resource viewer was made from a different Atlas save.")
    project = json.loads(raw)
    if project["format"] != "Atlas" or project["version"] != 1:
        raise ValueError("This is not an Atlas version 1 project.")
    frame = next(frame for frame in project["frames"] if frame["id"] == project["active"])
    world = frame["world"]
    nations = {nation["id"] for nation in world["nations"]}
    provinces = {province["id"]: province["owner"] for province in world["provinces"]}
    settlements = {feature["id"] for feature in world["features"] if feature["kind"] == "city"}
    if {nation["id"] for nation in economy["nations"]} != nations:
        raise ValueError("The viewer's realms do not match the Atlas save.")
    if {province["id"]: province["owner"] for province in economy["provinces"]} != provinces:
        raise ValueError("The viewer's provinces do not match the Atlas save.")
    if any(row["city_id"] not in settlements for row in economy["industries"]):
        raise ValueError("An industry refers to a missing Atlas settlement.")
    for row in economy["sites"] + economy["industries"] + economy["extraction_sites"]:
        if provinces.get(row["province_id"]) != row["realm_id"]:
            raise ValueError(f"Economic location {row['id']} refers to the wrong province or realm.")
    world["economy"] = {**economy, "version": 1, "year": frame["year"]}
    return project


def embed_project(atlas, serialized):
    _, (first, last) = embedded_json(atlas, "campaign")
    return atlas[:first] + serialized.replace("<", r"\u003c") + atlas[last:]


def replace_economy_module(atlas):
    addon = Path(__file__).with_name("economy.js").read_text(encoding="utf-8")
    start = atlas.index("// Extends the Atlas application with a frame-level, read-only economic atlas.")
    end = atlas.index("  start();\n})();\n</script>", start)
    return atlas[:start] + addon + "\n" + atlas[end:]


def build(atlas_path, project_path, viewer_path, output):
    atlas = atlas_path.read_text(encoding="utf-8-sig")
    if viewer_path is None:
        project = json.loads(project_path.read_bytes())
        frame = next(frame for frame in project["frames"] if frame["id"] == project["active"])
        if project["format"] != "Atlas" or project["version"] != 1 or not frame["world"].get("economy"):
            raise ValueError("Expected an Atlas version 1 project with an economy in the active year.")
        serialized = json.dumps(project, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        # A new edition gets its own recovery slot so a prior autosave cannot hide the revised map.
        atlas = replace_once(atlas, "economy.1942.v1.", "revisedresources.1942.v1.")
        atlas = replace_once(atlas, "Atlas.view.economy.v1", "Atlas.view.revisedresources.v1")
        atlas = replace_once(atlas, "<title>Atlas · Pacific Command Economy</title>",
                             "<title>Atlas · Pacific Command Revised Resources</title>")
        atlas = replace_economy_module(atlas)
        output.mkdir(parents=True, exist_ok=True)
        (output / "Atlas - Pacific Command Revised Resources.html").write_text(
            embed_project(atlas, serialized), encoding="utf-8")
        return

    project = project_with_economy(project_path, viewer_path)
    serialized = json.dumps(project, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    atlas = embed_project(atlas, serialized)
    atlas = replace_once(atlas, "revisedsettlements.1942.v1.", "economy.1942.v1.")
    atlas = replace_once(atlas, "Atlas.view.revisedsettlements.v1", "Atlas.view.economy.v1")
    atlas = atlas.replace("Restore revised settlements", "Restore the 1942 economic atlas")
    atlas = atlas.replace("Restore the revised settlements?", "Restore the 1942 economic atlas?")
    atlas = replace_once(atlas, "<title>Atlas · Pacific Command</title>",
                         "<title>Atlas · Pacific Command Economy</title>")
    atlas = replace_once(atlas, "      if (geo) validateGeometry(w.pieces);",
                         "      if (w.economy != null) validateEconomy(w.economy);\n"
                         "      if (geo) validateGeometry(w.pieces);")
    atlas = replace_once(atlas, "    drawFeatures(c, w, index, ghost);",
                         "    if (!ghost && ui.section === 'economy') drawEconomy(c, w.economy);\n"
                         "    drawFeatures(c, w, index, ghost);")
    atlas = replace_once(atlas, "  function clickInspect(p, add) {",
                         "  function clickInspect(p, add) {\n"
                         "    if (ui.section === 'economy' && inspectEconomy(p)) return;")
    atlas = replace_once(atlas, '    if (typeof renderUI === "function") renderUI();\n'
                               '    new ResizeObserver(resize).observe(map);',
                         '    if (world.economy) ui.section = "economy";\n'
                         '    if (typeof renderUI === "function") renderUI();\n'
                         '    new ResizeObserver(resize).observe(map);')
    integration = Path(__file__).with_name("economy.js").read_text(encoding="utf-8")
    atlas = replace_once(atlas, "  start();\n})();\n</script>",
                         integration + "\n  start();\n})();\n</script>")

    output.mkdir(parents=True, exist_ok=True)
    (output / "Atlas - Pacific Command Economy.html").write_text(atlas, encoding="utf-8")
    (output / "Pacific Command - 1942 Economy.atlas.json").write_text(serialized + "\n", encoding="utf-8")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("atlas", type=Path, help="Original Atlas HTML, or the Economy edition without a viewer")
    args.add_argument("project", type=Path, help="Source Atlas project or already revised project")
    args.add_argument("viewer", type=Path, nargs="?", help="Original viewer for a verified first import")
    args.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    options = args.parse_args()
    build(options.atlas, options.project, options.viewer, options.output)
