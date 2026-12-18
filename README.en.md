# ModAVDBridge

[简体中文](README.md) | English

Guest components for ModAVD: two builds of the execution bridge (arm64 translation compatibility), one for Classic and one for Next, plus a launch-prefetch tool that warms the guest page cache. This repository owns the source, builds, and component releases. [ModAVD](https://github.com/ModAVD/ModAVD) and [ModAVDManager](https://github.com/ModAVD/ModAVDManager) still handle installation into instances.

- [Execution bridge design, configuration, and build audits](bridge/README.en.md)
- [Launch-prefetch implementation, options, and verification](prefetch/README.en.md)

## Build and test

Install Windows PowerShell 7, Python 3.11+, and the Windows [Android NDK r27c](https://github.com/android/ndk/wiki/Unsupported-Downloads) (27.2.12479018). Run from the repository root:

```powershell
pwsh -File scripts/build-component.ps1 -Ndk <NDK directory> -OutDir out
```

Use a new output directory. The six release files go to `out/assets/`; the original `bridge/scripts/build-*.ps1` and `prefetch/scripts/build-prefetch.ps1` still support per-target builds. [CI](.github/workflows/ci.yml) runs host tests on Ubuntu. The Windows build uses the same scripts, including ELF checks for dependencies, exports, and load-page alignment.

| Release asset | Use in the ModAVD package |
| --- | --- |
| `libmodavd_bridge.so` | Classic bridge entry library |
| `libmodavd_gate.so` | Classic companion library |
| `modavd_bridge.rc` | Classic Android init configuration |
| `modavd-prefetch` | Guest launch-prefetch program |
| `next-libmodavd_bridge.so` | Next entry library, renamed to `libmodavd_bridge.so` by packaging |
| `libmodavd_gate_next.so` | Next companion library |
| `SHA256SUMS.txt` | SHA-256 checksums for the six assets |

## Release

Update `VERSION` in a PR. Bump the minor version for a user-visible addition (`feat`) or removal (`remove`), and the patch version for fixes (`fix`) or changes (`change`) only. Bump the major version only when the maintainer decides. Add a `changelog.d/<id>.<kind>.md` fragment for a user-visible change, with one Chinese line followed by one English line.

After merging into organizational `main`, an authorized maintainer can dispatch:

```sh
gh workflow run release.yml --repo github.com/ModAVD/ModAVDBridge --ref main -f version=1.0.0
```

The version must match `VERSION`, be newer than the existing numeric version tags, and not already have a tag. The workflow builds the exact dispatch commit and publishes the assets with their checksums. Do not pre-create a tag or commit a checksum table. After verifying the assets and checksums, pin the tag in ModAVD's component table.

## License

[AGPL-3.0-or-later](LICENSE); see [NOTICE](NOTICE) for third-party attribution.
