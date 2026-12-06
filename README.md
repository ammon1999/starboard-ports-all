# Starboard Ports All

A small custom **PortMasterV3 source descriptor** that exposes the complete upstream [PortMaster-New](https://github.com/PortsMaster/PortMaster-New) catalog to Starboard Android. It references the official latest release `ports.json` directly, so new and updated entries appear whenever Starboard refreshes its sources. No daily workflow or duplicate game archive hosting is required.

## Add to Starboard

Paste this URL into **Sources → Add source**:

`https://raw.githubusercontent.com/ammon1999/starboard-ports-all/main/source.json`

The `source.json` descriptor uses a unique `pmall` prefix and the upstream `PortMasterV3` index. Game downloads are hosted by PortMaster, not this repository.

**Compatibility warning:** Catalog membership does not guarantee game support. Super Meat Boy's official PortMaster port has `arch: ["armhf"]`; Starboard on Android ARM64 may hide it or fail to launch it. Connecting this source does not bypass CPU architecture/runtime filters.
