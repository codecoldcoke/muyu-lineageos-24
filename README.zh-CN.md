**简体中文** | [English](README.md)

> **AI 处理说明：** 本仓库及文档由 **DeepSeek V4.1 Flash 1214** 整理与处理。

# 小米平板 7 Pro（muyu）— LineageOS 24.0 / Android 17 构建说明

面向 **小米平板 7 Pro（`muyu`，SM8635）** 的非官方 **LineageOS 24.0（Android 17）** 构建记录、补丁与脚本。使用官方 **HyperOS 4.0.4** 的 vendor/ODM 预编译镜像和启动链。

> **底包：** 官方 **HyperOS 4.0.4.0.XOYCNXM 国内（国行/CN）fastboot 包**制作；vendor/ODM、内核、启动链、固件和 Hypsys 均来自这个国内包。
>
> **状态：** 参考构建 **final5** 已于 2026-12-17 在真机上构建、安装并验证。
> 本仓库是配置/补丁/脚本集合，**不包含**专有 blobs、固件、官方底包、私钥或 3.2GB OTA；编译产物放在 [Releases](https://github.com/codecoldcoke/muyu-lineageos-24/releases)。
> 非 LineageOS 或小米官方项目，刷机风险自负。

## 仓库拆分（LineageOS 习惯）

| 仓库 | 内容 |
|---|---|
| [android_device_xiaomi_muyu](https://github.com/codecoldcoke/android_device_xiaomi_muyu) | 设备配置、overlay、sepolicy、Hypsys 的 init/VINTF 元数据 |
| [android_device_xiaomi_sm8635-common](https://github.com/codecoldcoke/android_device_xiaomi_sm8635-common) | SM8635 公共设备树和 HAL 源码 |
| [muyu-lineageos-24](https://github.com/codecoldcoke/muyu-lineageos-24) | 本仓库：构建文档、framework 补丁、脚本、Lineage overlay/SDK 覆盖文件、Release |
| [proprietary_vendor_xiaomi_muyu](https://github.com/codecoldcoke/proprietary_vendor_xiaomi_muyu) | 仅放 vendor 提取元数据/脚本；**不包含**小米/高通专有 blobs 与固件 |

内核不 fork，直接使用官方 4.0.4 内核与启动链（Linux 6.1.157）。framework 修改以补丁形式提供，没有整仓 fork `frameworks/base`。完整修改列表见 [CHANGES.md](CHANGES.md)，来源与致谢见 [CREDITS.md](CREDITS.md)。

## 这个版本做了什么

- 官方 **HyperOS 4.0.4.0.XOYCNXM** vendor/ODM（`OS4.0.2.1.XOYCN`）、官方 4.0.4 boot/vendor_boot/init_boot 启动链与内核。
- 标准 Lineage **7 个动态分区**（system/system_ext/product/vendor/odm/system_dlkm/vendor_dlkm），不包含 `mi_ext`/`mi_product`。
- 全量 OTA：34 个分区（含官方 4.0.4 固件），使用构建者自己的 release key 签名。
- 目标：`lineage_muyu-cp2a-userdebug`；最终属性：`ro.build.tags=release-keys`、`ro.build.version.release=17`、`ro.build.type=userdebug`。

## 主要修复

- **恢复 device.mk 模块**：从 599 行备份恢复产品模块块，保留 VNDK34、release-key AVB、overlay、键盘与刷新率修复；修复之前因最小化配置导致的充电/传感器/LED 回归。
- **官方 4.0.4 固件**：把旧 radio 镜像替换为官方 W 4.0.4 固件并更新 Android.mk SHA1；target RADIO 为官方内容加补零。
- **Hypsys 系统服务**：补入官方 system_ext 的 `hypsys_system` / `IHypSysSsi` / `IHypSysSsiIntl` 及相关库、jar、VINTF、permission；新增 permissive coredomain SELinux 策略。传感器从空恢复为 **53 个真实传感器**。
- **桌面模式**：键盘+触控板不再自动进入 desktop-first；默认平板模式。Recents 右侧“添加新桌面”按钮保留，可手动进入桌面。`persist.muyu.desktop_auto_enter=1` 可恢复自动进入；外接显示器仍自动桌面。
- **相机刷新率**：跳过 `CameraServiceProxy` 对相机 App 的 30–60Hz 刷新率限制；Aperture 打开时保持 90–144Hz，不再掉 48Hz，通知栏在相机 active 时也不再卡 48–60。`persist.muyu.camera_low_refresh=1` 恢复原行为。
- **其他**：AOSP 键盘默认显示、RGB 电池灯绿色、刷新率 144Hz 峰值与 Settings 刷新率选项。

## 硬件说明

- 后置是 **单颗 50MP**（官方相机 blobs 只有 `s5kjn1sq03_wide_i`；CameraService 只有一个 Back ID）。device tree 上游 README/GSMArena 提到的 2MP depth 没有被官方 4.0.4 HAL 暴露，Aperture 只看到 50MP 后置；前置 32MP。
- GPU：Adreno 735；SurfaceFlinger/HWUI 使用 **OpenGL ES 3.2**（`V@0762.49`，2026-07-31），Vulkan 1.3 驱动存在但系统默认不使用。驱动来自官方 4.0.4 vendor/ODM。
- **Game Driver**：官方 4.0.4 只有 pre-release 占位包 `com.qualcomm.qti.gpudrivers.pineapple.api34`（8.5KB，无 ABI/原生库），Settings 会过滤掉，没有可用的 stable game driver。
- **NFC**：硬件是用于小米融合设备中心的 NTAG（`ntag@57` / `/dev/fm-ntag`），不是标准 NCI；标准 AOSP NFC 无法启用，Smart Hub 需要小米专有栈。
- **mi_ext / mi_product**：官方 HyperOS 的小米扩展/产品分区；本构建按标准 Lineage 7 分区省略。内容主要是小米应用、AI、overlay、`device_features.xml`，没有传感器/充电/Hypsys 文件。

## 构建要求

- LineageOS 24.0 源码树（目标 `lineage_muyu-cp2a-userdebug`，Android 17）。
- 官方 HyperOS 4.0.4 fastboot 包（vendor/ODM/dlkm、boot 镜像、固件、Hypsys 文件）。
- 自己的 release keys，放在 `vendor/lineage-priv/keys`（仓库不含任何私钥）。
- Linux 主机或 WSL2；参考构建 Soong 分析阶段需要 >27GB 内存/swap，建议 32GB+。
- `vendor/xiaomi/muyu` blobs 需从官方底包提取；仓库不分发。

## 构建步骤概要

1. 同步/复制独立仓库到源码树：
   - `android_device_xiaomi_muyu` → `device/xiaomi/muyu`
   - `android_device_xiaomi_sm8635-common` → `device/xiaomi/sm8635-common`
   - `vendor/xiaomi/muyu` 不是 blob 仓库，需要自行提取官方 blobs（参见 `proprietary_vendor_xiaomi_muyu`）
   - `local_manifests/muyu.xml` 可作为 manifest 起点
2. 把 `overrides/vendor/lineage/...` 与 `overrides/lineage-sdk/...` 复制到源码树对应路径。
3. 应用 framework 补丁：

   ```bash
   git apply patches/frameworks/0001-desktop-optional-auto-enter.patch
   git apply patches/frameworks/0002-camera-keep-refresh-rate.patch
   ```

4. 准备 `device/xiaomi/muyu/prebuilt/` 下的官方 4.0.4 镜像（boot、vendor_boot、init_boot、dtbo、vendor、odm、system_dlkm、vendor_dlkm）。
5. 解包官方 `system_ext` 并运行：

   ```bash
   python3 scripts/install-hypsys-from-official.py --system-ext-dir /path/to/extracted/system_ext
   ```

6. 复制官方固件并更新 SHA1：

   ```bash
   python3 scripts/update-official-firmware-sha1.py \
     --lineage-root /path/to/lineage \
     --official-images /path/to/hyperos/images
   ```

7. 配置 release key 后构建：

   ```bash
   source build/envsetup.sh
   lunch lineage_muyu-cp2a-userdebug
   m otapackage -j4
   ```

## 刷机概要

```powershell
fastboot -s <serial> set_active a
# 用官方 4.0.4 fastboot 包运行 flash_all_noreboot.bat
# 若 recovery/vbmeta 写分区报 Error 0000001B：
fastboot -s <serial> reboot bootloader
fastboot -s <serial> flash recovery_ab recovery.img
fastboot -s <serial> flash vbmeta_ab vbmeta-recovery.img
fastboot -s <serial> erase userdata
fastboot -s <serial> erase metadata
fastboot -s <serial> erase misc
fastboot -s <serial> reboot recovery
# recovery 中 Apply update -> Apply from ADB
adb -s <serial> sideload lineage_muyu-ota.zip
```

## Release 产物

见 [Releases](https://github.com/codecoldcoke/muyu-lineageos-24/releases) 与 [RELEASE.md](RELEASE.md)。

- OTA 3,261,335,217 B，超过 GitHub 单文件 2GiB 限制，拆成 **9 个分卷**（每个约 400MB，最后一个 61,335,217 B）：
  - `lineage_muyu-ota.zip.part1` .. `part8` 各 400,000,000 B
  - `lineage_muyu-ota.zip.part9` 61,335,217 B
- 合并方式（Linux/macOS/Git Bash）：`cat lineage_muyu-ota.zip.part* > lineage_muyu-ota.zip`；Windows 用 7-Zip 或 `copy /b` 列出全部 9 个分卷。每个分卷的 SHA256 见 Release 里的 `RELEASE-SHA256SUMS.txt`。
- 合并后 SHA256：`b6f0d432fc4039692928198f441c39c597c36ebaafac9128adbafad21248dcdb`
- GitHub Release 总大小不限，但单个资产必须 <2GiB（[官方说明](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)）。

## 已知限制

- 无标准 AOSP NFC；Smart Hub/NTAG 未实现。
- 未包含 `mi_ext`/`mi_product`；小米应用/AI/feature XML 不在。
- 官方 4.0.4 无可用的 updatable Game Driver。
- 旧版反馈的 GPU 卡顿尚未确认修复，需要 LogFox/ADB 日志。
- 触摸手套/手写笔/高采样率、LiveDisplay 等可选 Lineage HAL 未实现。
- Hypsys 为 userdebug 兼容使用 permissive coredomain，正式发布前应收紧。
- 后置仅暴露一颗 50MP；非官方、userdebug、自签名。

## 致谢与许可

完整来源见 [CREDITS.md](CREDITS.md)。主要来源：

- [LineageOS](https://github.com/LineageOS) / [AOSP](https://source.android.com/)
- [PixelOS-muyu/android_device_xiaomi_muyu](https://github.com/PixelOS-muyu/android_device_xiaomi_muyu)
- [PixelOS-muyu/android_device_xiaomi_sm8635-common](https://github.com/PixelOS-muyu/android_device_xiaomi_sm8635-common)
- [LineageOS/android_packages_apps_Aperture](https://github.com/LineageOS/android_packages_apps_Aperture)
- 官方 Xiaomi HyperOS 4.0.4 底包、Qualcomm Adreno/CamX、Xiaomi 6.1.157 内核。

本仓库自有补丁/脚本/文档采用 Apache-2.0（见 `LICENSE`）。
