#!/usr/bin/env python3
"""Check both extension guides offline. Add --store to check the public listing."""

import argparse
import json
import re
import runpy
import sys
from pathlib import Path
from urllib.request import urlopen

DOCS = Path(__file__).resolve().parents[1] / "mintlify-docs"
STORE = "https://chromewebstore.google.com/detail/kaleidoswap/pldmplalbmdfhjinohkeloepmhopjlcg"
parity = runpy.run_path(str(Path(__file__).with_name("check-cn-parity.py")))


def guide_names(text):
    return re.findall(r'<FeatureVideo\b[^>]*\bname="([^"]+-guide(?:-cn)?)"', text)


def check_pages():
    config = json.loads((DOCS / "docs.json").read_text())
    languages = {item["language"]: item for item in config["navigation"]["languages"]}
    pages = []
    parity["collect"](languages["en"]["tabs"], pages)
    expected = [page for page in pages if page.startswith("extension/")]
    if "extension/kaleidoswap-extension/installation" not in expected:
        raise ValueError("Missing extension installation guide in navigation")

    expected_assets = set()
    for locale, prefix, suffix in (("en", "", ""), ("cn", "cn/", "-cn")):
        language = languages[locale]
        if STORE not in [link["href"] for link in language["global"]["anchors"]]:
            raise ValueError(f"{locale}: check the global Install Extension link")
        snippet = f"snippets/extension-install{suffix}.mdx"
        if f'href="{STORE}"' not in (DOCS / snippet).read_text():
            raise ValueError(f"Check the Store link in {snippet}")
        nav = []
        parity["collect"](language["tabs"], nav)
        actual = [p for p in nav if p.startswith(prefix + "extension/")]
        if actual != [prefix + page for page in expected]:
            raise ValueError(f"{locale}: extension navigation differs from English")
        for page in expected + ["whats-kaleidoswap/quickstart"]:
            path = prefix + page + ".mdx"
            text = (DOCS / path).read_text()
            if f'import Install from "/{snippet}"' not in text or "<Install />" not in text:
                raise ValueError(f"{path}: use the shared Store card")
            if "products/extension/beta" in text or "web-extension/releases" in text:
                raise ValueError(f"{path}: obsolete installation link")
            for asset in re.findall(r'(?:src=|from )"(/(?:assets|snippets)/[^"]+)"', text):
                if not (DOCS / asset.lstrip("/")).is_file():
                    raise ValueError(f"{path}: missing {asset}")
            videos = guide_names(text)
            for name in videos:
                filenames = [f"{name}.vtt"] + [
                    f"{name}-{layout}.{ext}"
                    for layout in ("desktop", "mobile")
                    for ext in ("mp4", "jpg")
                ]
                expected_assets.update(filenames)
                for filename in filenames:
                    media = DOCS / "assets/videos" / filename
                    if not media.is_file() or media.stat().st_size == 0:
                        raise ValueError(f"{path}: missing or empty {filename}")
                    if media.suffix == ".vtt":
                        captions = media.read_text(encoding="utf-8-sig")
                        if not captions.startswith("WEBVTT") or " --> " not in captions:
                            raise ValueError(f"{path}: invalid captions in {filename}")
            if locale == "cn":
                source = (DOCS / (page + ".mdx")).read_text()
                if videos != [name + "-cn" for name in guide_names(source)]:
                    raise ValueError(f"{path}: check localized videos against English")
                if parity["counts"](text) != parity["counts"](source):
                    raise ValueError(f"{path}: layout differs from English")
    for media in (DOCS / "assets/videos").glob("*-guide*"):
        if media.suffix in {".mp4", ".jpg", ".vtt"} and media.name not in expected_assets:
            raise ValueError(f"Unreferenced guide asset: {media.name}")
    print(f"Checked {len(expected)} extension pages and Quickstart in both languages, "
          f"including {len(expected_assets)} tutorial assets.")


def check_store():
    versions = (DOCS / "snippets/versions.mdx").read_text()
    reviewed = re.search(r'export const extensionVersion = "([^"]+)"', versions)
    if not reviewed:
        raise ValueError("Missing extensionVersion in snippets/versions.mdx")
    with urlopen(STORE + "?hl=en", timeout=20) as response:
        listing = response.read().decode("utf-8")
    # Prefer the display version, not Chrome's four-part package build number.
    match = re.search(r'>Version</div>\s*<div[^>]*>([\d.]+)</div>', listing)
    if not match or "KaleidoSwap" not in listing:
        raise ValueError("Cannot verify the KaleidoSwap Store listing. Check the URL and markup.")
    published = match.group(1)
    if published != reviewed.group(1):
        raise ValueError(
            f"Store {published}, docs reviewed for {reviewed.group(1)}. "
            "Review setup, recovery, swap limits and WebRGB before updating extensionVersion."
        )
    print(f"Chrome Web Store matches the reviewed release ({published}).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", action="store_true", help="Also check the live Store version")
    args = parser.parse_args()
    try:
        check_pages()
        if args.store:
            check_store()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Extension docs check failed: {error}")
