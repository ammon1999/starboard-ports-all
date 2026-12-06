# Starboard Ports All — experimental ARMhf-visible catalog

This repository publishes a custom `PortMasterV3` catalog for [Starboard Android](https://github.com/get-starboard/starboard), built from **all** entries in [PortMaster-New](https://github.com/PortsMaster/PortMaster-New).

## Add to Starboard

In **Settings → Sources → Add source**, paste:

`https://raw.githubusercontent.com/ammon1999/starboard-ports-all/main/source.json`

The [source.json](source.json) points at the generated [ports.json](ports.json). This index is updated daily and can also be regenerated manually from [Actions](../../actions/workflows/refresh-catalog.yml).

## Display-only experiment

The official PortMaster-New index is converted into the `PortMasterV3` list format expected by third-party Starboard sources. All 1537 entries were included in the initial generation. For games that declare `armhf` but not `aarch64`, the catalog metadata lists **both** architectures, which may let the games appear in Starboard's ARM64 catalog.

This DOES NOT turn ARMhf executables into ARM64. **Super Meat Boy still contains a 32-bit ARM port**, and even if Starboard displays and installs it, it may not run.

Game archives are downloaded from the original PortMaster GitHub releases. No proprietary game data is hosted here. Custom source compatibility in Starboard is experimental.
