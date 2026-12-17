# final5 Release assets

Tag / release: **final5-android17** (built 2026-12-17)

Base: official **HyperOS 4.0.4.0.XOYCNXM China (CN / domestic) fastboot package**.

This release contains the compiled test build for Xiaomi Pad 7 Pro (`muyu`).
It is **unofficial** and self-signed with the builder's release key.

## Why the OTA is split

GitHub Releases allow an unlimited total release size but every single asset must be **under 2 GiB**.
The OTA is 3,261,335,217 bytes, so it is uploaded as **9 parts** (~400MB each) to survive unreliable links:

| Asset | Size (bytes) |
|---|---:|
| `lineage_muyu-ota.zip.part1` .. `part8` | 400,000,000 each |
| `lineage_muyu-ota.zip.part9` | 61,335,217 |
| `lineage_muyu-ota.zip` (joined) | 3,261,335,217 |

Join instructions:

- Linux/macOS/Git Bash: `cat lineage_muyu-ota.zip.part* > lineage_muyu-ota.zip`
- Windows: use 7-Zip or `copy /b` with all nine part names.
- Per-part SHA256 values are in `RELEASE-SHA256SUMS.txt`.

Verify the joined file:

```text
b6f0d432fc4039692928198f441c39c597c36ebaafac9128adbafad21248dcdb  lineage_muyu-ota.zip
```

## Other assets

```text
b91e190ca12953d20669e3a1536e095aea0cc3d141581ee8fc74680aaee7caff  recovery.img
92552183f9625f2245fc89f66c88060c1de2e256d6c933579b2de24572f97511  vbmeta-recovery.img
b2e21ec77d2913b8bbefb54f19308229a7729ff75319b8060dd4be110aa9eda4  boot.img
122a10a135740318544f6468b5d187f43d22c48ed1e41c9ac5f9d403c9da6dd1  vendor_boot.img
971473a720d45130aa2250723abf0a2b5b4fe62f25091cc3df1cf226a245e824  init_boot.img
8057a8944d5dee402ee7dfae7bfaae27b824e79dd385cdefdce26874746267fe  dtbo.img
9a05189b1f04d64f1571a67ebfa9acf634c2a439ee6e623e2adc9afd3ca4afeb  vbmeta.img
ada084d27ab45f2271822d9b237da7f6fb11532b059742eeddc0af835403f2cc  vbmeta_system.img
```

## What is in this build

- LineageOS 24.0 / Android 17, `userdebug`, `ro.build.tags=release-keys`.
- Official HyperOS 4.0.4 vendor/ODM (`OS4.0.2.1.XOYCN`) and official 4.0.4 boot chain/kernel.
- 7 dynamic partitions; full 34-partition OTA.
- Hypsys system_ext service; 53 sensors restored.
- Default tablet mode with manual Recents add-desktop entry; no auto desktop on keyboard+touchpad.
- Camera no longer clamps the display to 48Hz; shade pulls are not clamped while camera is active.

## Warning

- The OTA contains **official Xiaomi/Qualcomm proprietary components** (vendor, odm, firmware, boot chain). It is shared for testing/education; if you are a rights holder and want it removed, open an issue.
- Use at your own risk; clean flashing erases userdata. Back up first.
- Do not use the builder's release key for your own builds; generate your own.
- No private keys are included in the repository or release.
