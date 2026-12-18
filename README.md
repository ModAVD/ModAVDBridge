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

有写权限的人在组织仓库 `main` 的已合入提交上推新的 `vX.Y.Z` 标签就发版，不需要单独的改号 PR。发版前确认用户可见改动都带有 `changelog.d/` 中英说明。有新增（`feat`）或移除（`remove`）升第二位；只有修复（`fix`）或变更（`change`）升第三位；第一位只在维护者决定时升。

下面用 `vX.Y.Z` 表示新版本；替换后，从要发布的 `main` 提交运行（`origin` 指向组织仓库）：

```sh
git tag vX.Y.Z && git push origin vX.Y.Z
```

不要在网页上建草稿 Release 来造标签。CI 只接受指向 `main` 历史的标签，发布时沿用该标签，自动生成上一个标签以来新增的公告和 `SHA256SUMS.txt`。

`gh release create` 带附件时先建草稿再上传；若上传失败留下草稿，重跑前先删除草稿 Release，保留原 tag。

`VERSION` 只表示本地开发版本，不参与正式发布。发出后核对六个附件和校验表。

## 许可证

[AGPL-3.0-or-later](LICENSE)；第三方声明见 [NOTICE](NOTICE)。
