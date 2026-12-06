#!/usr/bin/env python3
"""Mirror official PortMaster-New V3 INDEX and adjust arch for catalog visibility only.

Correct PortMasterV3 root schema is {"ports": {filename: entry}, "utils": {...}},
NOT a list of webpage catalog records.
ARMhf entries are marked aarch64 as a DISPLAY-ONLY experiment;
actual binaries remain ARMhf and may not run.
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
    data = fetch_json(asset["browser_download_url"])
    if not isinstance(data, dict) or not isinstance(data.get("ports"), dict) or not isinstance(data.get("utils"), dict):
        raise ValueError("Unexpected official PortMasterV3 index structure")

    modified = 0
    for name, entry in data["ports"].items():
        if not isinstance(entry, dict):
            continue
        attr = entry.get("attr")
        if not isinstance(attr, dict):
            continue
        arch = attr.get("arch") or []
        if isinstance(arch, str):
            arch = [arch]
        if "armhf" in arch and "aarch64" not in arch:
            attr["arch"] = list(arch) + ["aarch64"]
            modified += 1

    smb = data["ports"].get("supermeatboy.zip")
    if not smb or "aarch64" not in smb.get("attr", {}).get("arch", []):
        raise RuntimeError("Super Meat Boy missing or ARM64 display override not applied")
    if len(data["ports"]) < 100:
        raise RuntimeError("PortMaster catalog unexpectedly small")
    Path("ports.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Built {len(data['ports'])} ports and {len(data['utils'])} utils from {release['tag_name']}")
    print(f"Added experimental ARM64 display marker to {modified} ARMhf entries")

if __name__ == "__main__":
    main()
