# Credits and references

This repository is an unofficial, community-oriented configuration/patch collection. It would not exist without the work below.

## Core projects

- **LineageOS** — ROM source, build system, overlays, Aperture camera, `lineage-sdk`.
  - https://github.com/LineageOS
  - https://github.com/LineageOS/android_packages_apps_Aperture
- **Android Open Source Project (AOSP)** — framework, WindowManager Shell, CameraService, build tools.
  - https://source.android.com/
  - https://android.googlesource.com/

## Device trees (upstream base)

The `device/xiaomi/muyu` and `device/xiaomi/sm8635-common` trees in this repository are modified snapshots of the **PixelOS-muyu** device trees:

- https://github.com/PixelOS-muyu/android_device_xiaomi_muyu
  - Upstream commit at import: `e52da96` ("muyu: overlays: Enable auto-rotate by default"), author **Fechinator**.
- https://github.com/PixelOS-muyu/android_device_xiaomi_sm8635-common
  - Upstream commit at import: `cf6999b` ("sm8635-common: parts: Translate the performance tile"), author **Fechinator**.

This project's modifications include the restored product module blocks, official 4.0.4 prebuilt/firmware integration, Hypsys system_ext support, desktop-mode and camera-refresh framework patches, and related configuration changes. Upstream device-tree authors and PixelOS-muyu contributors retain credit for the base work.

- `hardware/xiaomi` (dependency of sm8635-common): LineageOS/Xiaomi hardware repository.

## Family / firmware / camera stack

- **Xiaomi HyperOS 4.0.4.0.XOYCNXM official fastboot package** — official vendor/ODM/system_dlkm/vendor_dlkm prebuilts, boot/vendor_boot/init_boot images, firmware images, and system_ext Hypsys files. These are **not redistributed** in this repository's git tree.
- **Xiaomi SM8635 Linux kernel 6.1.157** — kernel source/boot chain shipped with the official 4.0.4 base.
- **Qualcomm** — Adreno 735 GPU drivers (OpenGL ES/Vulkan), CamX camera HAL, firmware.

## Framework changes in this repository

- Desktop auto-enter patch: `frameworks/base/libs/WindowManager/Shell/src/com/android/wm/shell/desktopmode/desktopfirst/DesktopDisplayModeController.kt`
  - Original code: AOSP / LineageOS.
  - Modification: make keyboard+touchpad auto-enter conditional on `persist.muyu.desktop_auto_enter`.
- Camera refresh-rate patch: `frameworks/base/services/core/java/com/android/server/camera/CameraServiceProxy.java`
  - Original code: AOSP / LineageOS.
  - Modification: skip camera `addRefreshRateRangeForPackage` by default, gated by `persist.muyu.camera_low_refresh`.

## Tools and references

- Android platform-tools (`adb`, `fastboot`), `avbtool`, `fsck.erofs`, `simg2img`, `signapk`, and the LineageOS build system.
- **LogFox** by f0x1d — optional logcat reader used during device testing (not redistributed here).
- GitHub Docs, *About releases* (release asset limits: under 2 GiB per file, up to 1000 assets, no total release size limit):
  - https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases

## AI assistance

- This repository, its patches/scripts and the build/release documentation were prepared and handled by **DeepSeek V4.1 Flash 1214** (AI coding assistant) for the device owner, based on the owner's instructions and test results.

## Licensing / disclaimer

- The repository's own patches, scripts and documentation are provided under the **Apache License 2.0** (see `LICENSE`).
- Upstream device trees, LineageOS, AOSP, Xiaomi, Qualcomm and other components remain under their respective licenses and copyrights. No proprietary binaries or private signing keys are included.
- This is an **unofficial** project, not affiliated with or endorsed by Xiaomi, Qualcomm, Google, or LineageOS. Build and flash at your own risk.
