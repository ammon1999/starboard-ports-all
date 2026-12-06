#!/usr/bin/env python3
"""Build a test catalog that makes ARMhf-only ports visible to ARM64 catalog filters.

This does NOT convert the executables to ARM64 or make them runnable on Starboard.
The original architecture is retained in each game's metadata.
"""
import json
import os
import pathlib
import urllib.request

API = "https://api.github.com/repos/PortsMaster/PortMaster-New/releases/latest"
OUTPUT = pathlib.Path("ports.json")
HEADERS = {"User-Agent": "starboard-ports-all-indexer", "Accept": "application/vnd.github+json"}

def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=120) as response:
        return json.load(response)

def main():
    release = fetch_json(API)
    asset = next((a for a in release["assets"] if a["name"] == "ports.json"), None)
    if not asset:
        raise RuntimeError("The latest PortMaster-New release does not contain ports.json")
    data = fetch_json(asset["browser_download_url"])
    if not isinstance(data, list):
        raise ValueError("Unexpected PortMaster ports.json format: expected an array")
    modified = 0
    meat_boy_found = False
    for port in data:
        if not isinstance(port, dict):
            continue
        name = str(port.get("name", "")).lower()
        if name == "supermeatboy.zip":
            meat_boy_found = True
        attr = port.get("attr")
        if not isinstance(attr, dict):
            continue
        arch = attr.get("arch") or []
        if isinstance(arch, str):
            arch = [arch]
        if "armhf" in arch and "aarch64" not in arch:
            # DISPLAY-ONLY EXPERIMENT: this flag is not an executable conversion.
            attr["arch"] = list(arch) + ["aarch64"]
            modified += 1
    if not meat_boy_found:
        raise RuntimeError("Super Meat Boy missing from upstream index; not overwriting local catalog")
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Copied {len(data)} PortMaster entries from release {release['tag_name']}")
    print(f"Added experimental aarch64 catalog marker to {modified} armhf-only entries")
    assert any(p.get("name", "").lower() == "supermeatboy.zip" and "aarch64" in p.get("attr", {}).get("arch", []) for p in data)

if __name__ == "__main__":
    main()
