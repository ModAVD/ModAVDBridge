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

Contributors with Write access can release by pushing a new `vX.Y.Z` tag on a merged commit of the organization repository's `main`. No version-bump PR is needed. Make sure all user-visible changes have bilingual `changelog.d/` fragments. Bump minor for an addition (`feat`) or removal (`remove`), patch for fixes (`fix`) or changes (`change`) only, and major only at the maintainer's direction.

Replace `vX.Y.Z` with the new version and run from the intended `main` commit, with `origin` pointing to the organization repository:

```sh
git tag vX.Y.Z && git push origin vX.Y.Z
```

Do not create a draft Release in the web UI to make the tag. CI accepts only tags on `main` history, uses the existing tag, and generates the notes added since the previous tag and `SHA256SUMS.txt`.

`gh release create` first creates a draft while uploading assets. If an upload fails and leaves that draft behind, delete only the draft Release (keep the existing tag), then retry the workflow.

The committed `VERSION` is a development value, not a release input. Check all six assets and their checksums.

## License

[AGPL-3.0-or-later](LICENSE); see [NOTICE](NOTICE) for third-party attribution.
