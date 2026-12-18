# ModAVDBridge

简体中文 | [English](README.en.md)

ModAVD 的客体组件：经典和新引擎各有一套执行桥（arm64 转译兼容层），另有用于预热客体页缓存的启动预读程序。这里负责源码、编译和独立发布；实例安装仍由 [ModAVD](https://github.com/ModAVD/ModAVD) 和 [ModAVDManager](https://github.com/ModAVD/ModAVDManager) 负责。

- [执行桥：设计、开关和构建审计](bridge/README.md)
- [启动预读：实现、参数和验证](prefetch/README.md)

## 构建和测试

需要 Windows、PowerShell 7、Python 3.11+、[Android NDK r27c](https://github.com/android/ndk/wiki/Unsupported-Downloads)（27.2.12479018）。在仓库根执行：

```powershell
pwsh -File scripts/build-component.ps1 -Ndk <NDK目录> -OutDir out
```

输出目录必须尚不存在，正式附件在 `out/assets/`；单项构建仍使用 `bridge/scripts/build-*.ps1`、`prefetch/scripts/build-prefetch.ps1`。宿主单测由 [CI](.github/workflows/ci.yml) 在 Ubuntu 上跑；Windows 构建步骤使用同一批构建脚本，核读 ELF 的依赖、导出、装载页对齐等。

| Release 附件 | 包内用途 |
| --- | --- |
| `libmodavd_bridge.so` | 经典引擎执行桥入口 |
| `libmodavd_gate.so` | 经典引擎执行桥伴生库 |
| `modavd_bridge.rc` | 经典引擎 Android init 配置 |
| `modavd-prefetch` | 启动预读客体程序 |
| `next-libmodavd_bridge.so` | 新引擎入口；组包时还原文件名 `libmodavd_bridge.so` |
| `libmodavd_gate_next.so` | 新引擎执行桥伴生库 |
| `SHA256SUMS.txt` | 六个附件各自的 SHA-256 校验值 |

## 发版

在 PR 中更新 `VERSION`。含用户可见新增（`feat`）或移除（`remove`）时升次版本；仅有修复（`fix`）或变更（`change`）时升修订号；主版本只在维护者决定时升。用户可见改动用 `changelog.d/<标识>.<类型>.md` 记录，中文和英文各一行。

合入组织仓库 `main` 后，维护者可手动触发：

```sh
gh workflow run release.yml --repo github.com/ModAVD/ModAVDBridge --ref main -f version=1.0.0
```

`version` 必须等于 `VERSION`、大于现有数值版本标签，且对应标签尚不存在。工作流使用本次分发时的提交，编译并正式发布带校验表的附件；不预建标签、不提交历史校验表。先核对附件齐全及校验表，再在 ModAVD 的组件表里钉此标签。

## 许可证

[AGPL-3.0-or-later](LICENSE)；第三方声明见 [NOTICE](NOTICE)。
