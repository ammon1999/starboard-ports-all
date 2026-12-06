#!/usr/bin/env python3
"""Build a PortMasterV3-style list for an experimental Starboard source.

Official PortMaster-New uses a {'ports': {name: port}, 'utils': {...}} object.
Starboard's custom PortMasterV3 sources use a list of entries with download_url.
ARMhf entries receive an additional *catalog-only* aarch64 marker.
This does not convert 32-bit executables or make them runnable.
"""
import json
from pathlib import Path
from urllib.request import Request, urlopen

API = "https://api.github.com/repos/PortsMaster/PortMaster-New/releases/latest"
HEADERS = {"User-Agent": "starboard-ports-all-indexer", "Accept": "application/vnd.github+json"}

def fetch_json(url):
    with urlopen(Request(url, headers=HEADERS), timeout=120) as response:
        return json.load(response)

def main():
    release = fetch_json(API)
    asset = next((a for a in release["assets"] if a["name"] == "ports.json"), None)
    if not asset:
        raise RuntimeError("Official release has no ports.json")
    original = fetch_json(asset["browser_download_url"])
    if not isinstance(original, dict) or not isinstance(original.get("ports"), dict):
        raise ValueError(f"Unexpected PortMaster-New format: {type(original).__name__}")
    result = []
    armhf_count = 0
    for filename, original_entry in original["ports"].items():
        if not isinstance(original_entry, dict):
            continue
        entry = dict(original_entry)
        entry["items_opt"] = entry.get("items_opt") or []
        entry["name"] = entry.get("name") or filename
        attr = dict(entry.get("attr") or {})
        attr["image"] = None
        attr["store"] = attr.get("store") or []
        attr["availability"] = attr.get("availability") or ""
        attr["runtime"] = attr.get("runtime") or []
        arch = attr.get("arch") or []
        if isinstance(arch, str):
            arch = [arch]
        if "armhf" in arch and "aarch64" not in arch:
            # Marker changes catalog visibility only.
            attr["arch"] = list(arch) + ["aarch64"]
            armhf_count += 1
        entry["attr"] = attr
        old_source = entry.get("source") or {}
        slug = filename.removesuffix(".zip")
        base_url = f"https://raw.githubusercontent.com/PortsMaster/PortMaster-New/main/ports/{slug}"
        entry["source"] = {
            "screenshot_url": f"{base_url}/screenshot.png",
            "readme_url": f"{base_url}/README.md",
            "download_url": old_source.get("url"),
            "date_updated": old_source.get("date_updated"),
            "first_seen": old_source.get("date_added"),
            "md5": old_source.get("md5"),
            "size": old_source.get("size"),
            "lifetime_downloads": 0,
            "last_commit": "",
        }
        if not entry["source"]["download_url"]:
            raise ValueError(f"No upstream download URL for {filename}")
        result.append(entry)
    meatboy = [p for p in result if p.get("name", "").lower() == "supermeatboy.zip"]
    if len(meatboy) != 1 or "aarch64" not in meatboy[0]["attr"].get("arch", []):
        raise RuntimeError("Super Meat Boy metadata not found or experimental arch flag missing")
    if len(result) < 100:
        raise RuntimeError("Source catalog unexpectedly small")
    Path("ports.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Generated {len(result)} entries from {release['tag_name']}")
    print(f"Experimental armhf catalog markers: {armhf_count}")
    print(f"Super Meat Boy catalog arch: {meatboy[0]['attr']['arch']}")

if __name__ == "__main__":
    main()
