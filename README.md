**English** | [简体中文](README.zh-CN.md)

> **AI processing note:** This repository and its documentation were prepared and are maintained with **DeepSeek V4.1 Flash 1214** on behalf of the device owner.

# Xiaomi Pad 7 Pro (muyu) — LineageOS 24.0 / Android 17 build notes

Unofficial build notes, device configuration, patches and scripts for bringing **LineageOS 24.0 (Android 17)** up on **Xiaomi Pad 7 Pro (`muyu`, SM8635)** using the official **HyperOS 4.0.4** vendor/ODM prebuilts and boot chain.

> **Base package:** official **HyperOS 4.0.4.0.XOYCNXM China (CN / domestic / 国行) fastboot package**. The vendor/ODM, kernel, boot chain, firmware and Hypsys files all come from this CN package.
>
> **Status:** reference build **final5** was built, installed and tested on a real device (2026-12-17).
> This repository is a configuration/patch collection; it does **not** ship proprietary blobs, firmware, official base images, private keys, or the 3.2GB OTA. See [Releases](../../releases) for test artifacts.
> This is not an official LineageOS or Xiaomi project. Flashing is at your own risk.

## Repositories

Following the LineageOS device-tree convention, this project is split into separate repositories (all under the same GitHub account):

| Repository | Purpose |
|---|---|
| [android_device_xiaomi_muyu](https://github.com/codecoldcoke/android_device_xiaomi_muyu) | Device tree: `device/xiaomi/muyu` configs, overlays, sepolicy, Hypsys init/VINTF metadata |
| [android_device_xiaomi_sm8635-common](https://github.com/codecoldcoke/android_device_xiaomi_sm8635-common) | Shared SM8635 device tree and HAL sources |
| [muyu-lineageos-24](https://github.com/codecoldcoke/muyu-lineageos-24) | This repository: build notes, framework patches, scripts, overlay/SDK overrides, release assets |
| [proprietary_vendor_xiaomi_muyu](https://github.com/codecoldcoke/proprietary_vendor_xiaomi_muyu) | Vendor extraction metadata/scripts only; official blobs/firmware are **not** redistributed |

The kernel is not forked; the build uses the official HyperOS 4.0.4 kernel and boot chain (Linux 6.1.157). Framework changes are provided as patches here rather than a full `frameworks/base` fork; for upstream LineageOS they would go through Gerrit.

See [CHANGES.md](CHANGES.md) for the full list of modifications and [CREDITS.md](CREDITS.md) for upstream attribution.

## What this build does

- Uses official **HyperOS 4.0.4.0.XOYCNXM** vendor/ODM (`OS4.0.2.1.XOYCN`) and the official 4.0.4 boot/vendor_boot/init_boot chain and kernel.
- 7 dynamic partitions, standard Lineage layout: `system`, `system_ext`, `product`, `vendor`, `odm`, `system_dlkm`, `vendor_dlkm` (no `mi_ext`/`mi_product`).
- Full OTA: 34 partitions including official 4.0.4 firmware images; signed with the builder's own release keys.
- Target variant: `lineage_muyu-cp2a-userdebug`; final props: `ro.build.tags=release-keys`, `ro.build.version.release=17`, `ro.build.type=userdebug`.

## Fixes included here

### Device tree / base integration

- Restored the device product module blocks (`device.mk`), keeping VNDK 34, release-key AVB, overlays, keyboard and refresh-rate fixes.
- **Official 4.0.4 firmware**: the original device tree radio images were older; `vendor/xiaomi/muyu/radio` is replaced with the official W 4.0.4 firmware images and `vendor/xiaomi/muyu/Android.mk` SHA1 checks are updated accordingly. Target RADIO images are the official content zero-padded to partition size.
- **Hypsys system_ext service**: vendor services (`hypsys_vendor`, `citsensorservice`) need `xiaomi.system.hypsys.common.IHypSysSsi` / `IHypSysSsiIntl` from the official `system_ext`. The service binary/libs/jar are extracted from the user's own official base by `scripts/install-hypsys-from-official.py`; this repo contains the init rc, VINTF manifest/permission XML and a permissive coredomain SELinux policy for `hypsys_system`.
  - Result: `hypsys_system` runs, the two AIDL services register, and the sensor HAL reports real sensors (53 sensors; accelerometer/gyroscope/light/proximity/rotation vector were missing before).
- AOSP keyboard default (`show_ime_with_hard_keyboard=1`), RGB battery LED colors, refresh peak 144Hz / min 90Hz and the Settings refresh-rate controls.

### Desktop mode: tablet by default, desktop on demand

- AOSP `DesktopDisplayModeController` auto-enters desktop-first when a physical keyboard + touchpad are attached. That made the tablet boot into desktop mode with the Xiaomi Keyboard.
- Patch `patches/frameworks/0001-desktop-optional-auto-enter.patch` makes the keyboard+touchpad auto-enter conditional on `persist.muyu.desktop_auto_enter` (default `false`); external-display auto desktop is kept.
- Desktop mode itself is not disabled: Recents still shows the right-side **Desktop / add desktop** button (`com.android.launcher3:id/add_desktop_button`) which enters desktop mode manually.
- `setprop persist.muyu.desktop_auto_enter 1` restores the stock auto-enter behavior.

### Camera refresh rate: no forced 48Hz

- `CameraServiceProxy` calls `WindowManagerInternal.addRefreshRateRangeForPackage(clientName, minFps, MAX_PREVIEW_FPS)` when a camera session becomes active, clamping the display to roughly 30–60Hz and selecting 48Hz. Pulling down the notification shade while Aperture is still active kept the low range.
- Patch `patches/frameworks/0002-camera-keep-refresh-rate.patch` skips that range by default; `persist.muyu.camera_low_refresh=1` restores the stock behavior.
- Verified: while Aperture is active the display policy stays 90–144Hz (mode 1), and returns to 144Hz (mode 2) after closing; shade pulls are not clamped.

## Hardware notes

- Rear camera: **single 50MP** sensor (`s5kjn1sq03_wide_i`) in the official camera blobs; CameraService exposes one Back ID. The device-tree README/GSMArena mention a 2MP depth sensor, but the official 4.0.4 camera blobs expose only one rear sensor; Aperture only sees the 50MP rear. Front is 32MP (`ov32d40_front`).
- GPU: Adreno 735; system compositor/HWUI use **OpenGL ES 3.2** (`V@0762.49`, 2026-07-31); Vulkan 1.3 driver is present but not used by SurfaceFlinger/SystemUI. Drivers come from official 4.0.4 vendor/ODM.
- Game Driver: official 4.0.4 only ships a pre-release placeholder package `com.qualcomm.qti.gpudrivers.pineapple.api34` (8.5KB APK, no native ABI/libs), so Android's Graphics driver preferences filters it out; there is no working stable game driver in this base.
- NFC: the tablet has NTAG hardware for Xiaomi Smart Hub (`ntag@57`/`/dev/fm-ntag`), not a standard NCI controller. Standard AOSP NFC cannot be enabled; Smart Hub needs Xiaomi's proprietary stack.
- `mi_ext`/`mi_product`: Xiaomi extension/product partitions from official HyperOS; omitted in this standard 7-partition Lineage layout. They contain Xiaomi apps/AI/overlays/`device_features.xml`; no sensor/charging/Hypsys files.

## Repository layout

```
README.md / CHANGES.md / CREDITS.md / RELEASE.md / LICENSE
overrides/                     # LineageOS overlay/SDK files used by this device
patches/frameworks/            # two framework patches (desktop, camera refresh)
scripts/                       # Hypsys/firmware extraction + SHA1 helpers
screenshots/                   # tablet mode, Recents add-desktop button, manual desktop
local_manifests/muyu.xml       # example local manifest for the device repos
```

The device trees live in the sibling `android_device_xiaomi_muyu` and `android_device_xiaomi_sm8635-common` repos; see [CHANGES.md](CHANGES.md).

## Build requirements

- LineageOS 24.0 source tree (`lineage_muyu-cp2a-userdebug` target; Android 17).
- Official HyperOS 4.0.4 fastboot package (for vendor/ODM/dlkm images, boot/vendor_boot/init_boot, firmware, and Hypsys system_ext files).
- Your own release keys in `vendor/lineage-priv/keys` (do not use the builder's private keys; none are published here).
- Linux host or WSL2; the reference build needed >27GB RAM/swap during Soong analysis, so 32GB+ is recommended.
- Device tree vendor blobs (`vendor/xiaomi/muyu`) extracted from the official base; this repo does not redistribute them.

## Setup outline

1. Sync/copy the separate repos into the Lineage tree:
   - `android_device_xiaomi_muyu` → `device/xiaomi/muyu`
   - `android_device_xiaomi_sm8635-common` → `device/xiaomi/sm8635-common`
   - `proprietary_vendor_xiaomi_muyu` → `vendor/xiaomi/muyu` is **not** a blob repo; extract the official blobs there yourself.
   - Use `local_manifests/muyu.xml` as a starting point (replace `<GITHUB_USER>` with your account).
2. Copy `overrides/vendor/lineage/...` and `overrides/lineage-sdk/...` files over their matching paths.
3. Apply framework patches in the Lineage tree:

   ```bash
   git apply patches/frameworks/0001-desktop-optional-auto-enter.patch
   git apply patches/frameworks/0002-camera-keep-refresh-rate.patch
   ```

4. Populate `device/xiaomi/muyu/prebuilt/` with the official 4.0.4 images (`boot`, `vendor_boot`, `init_boot`, `dtbo`, `vendor`, `odm`, `system_dlkm`, `vendor_dlkm`). These are not included here.
5. Extract official `system_ext` and run:

   ```bash
   python3 scripts/install-hypsys-from-official.py --system-ext-dir /path/to/extracted/system_ext
   ```

6. Copy official firmware into `vendor/xiaomi/muyu/radio` and update SHA1s (assuming `vendor/xiaomi/muyu` blobs are already present):

   ```bash
   python3 scripts/update-official-firmware-sha1.py \
     --lineage-root /path/to/lineage \
     --official-images /path/to/hyperos/images
   ```

7. Configure release keys, then build:

   ```bash
   source build/envsetup.sh
   lunch lineage_muyu-cp2a-userdebug
   m otapackage -j4
   ```

## Flash outline

Use the builder's release-key images; never flash another person's keys. Keep a backup and expect data loss on a clean flash.

```powershell
# clean flow (slot A shown)
fastboot -s <serial> set_active a
# flash official HyperOS 4.0.4 fastboot package with flash_all_noreboot.bat
# if recovery/vbmeta writes fail with Error flashing partition : 0000001B:
fastboot -s <serial> reboot bootloader
fastboot -s <serial> flash recovery_ab recovery.img
fastboot -s <serial> flash vbmeta_ab vbmeta-recovery.img
fastboot -s <serial> erase userdata
fastboot -s <serial> erase metadata
fastboot -s <serial> erase misc
fastboot -s <serial> reboot recovery
# In Lineage recovery: Apply update -> Apply from ADB
adb -s <serial> sideload lineage_muyu-ota.zip
```

An incremental update over an existing final4+ install can use `adb reboot sideload` followed by `adb sideload lineage_muyu-ota.zip` (data preserved).

## Verification

```text
ro.boot.slot_suffix=_a
ro.build.tags=release-keys
ro.build.version.release=17
ro.build.type=userdebug
ro.build.display.id=CP2A.260605.016 release-keys
ro.vendor.build.version.incremental=OS4.0.2.1.XOYCN

init.svc.hypsys_system=running
xiaomi.system.hypsys.common.IHypSysSsi/default      (registered)
xiaomi.system.hypsys.common.IHypSysSsiIntl/default  (registered)
dumpsys sensorservice -> 53 h/w sensors, lsm6dso accelerometer/gyroscope etc.
settings get system accelerometer_rotation -> 1
```

Desktop/camera checks:

```text
# keyboard + touchpad connected, tablet-default
Recents -> right-side add_desktop_button -> manual desktop works
# camera active
dumpsys display -> appRequest/physical/render 90-144Hz; no 48Hz mode
```

## Reference build (final5)

Not stored in git. Available as split Release assets; see [Releases](../../releases).

```text
b6f0d432fc4039692928198f441c39c597c36ebaafac9128adbafad21248dcdb  lineage_muyu-ota.zip  (3,261,335,217 B)
b91e190ca12953d20669e3a1536e095aea0cc3d141581ee8fc74680aaee7caff  recovery.img
92552183f9625f2245fc89f66c88060c1de2e256d6c933579b2de24572f97511  vbmeta-recovery.img
b2e21ec77d2913b8bbefb54f19308229a7729ff75319b8060dd4be110aa9eda4  boot.img
122a10a135740318544f6468b5d187f43d22c48ed1e41c9ac5f9d403c9da6dd1  vendor_boot.img
971473a720d45130aa2250723abf0a2b5b4fe62f25091cc3df1cf226a245e824  init_boot.img
8057a8944d5dee402ee7dfae7bfaae27b824e79dd385cdefdce26874746267fe  dtbo.img
```

OTA release assets are split because GitHub enforces **<2 GiB per file** (total release size is unlimited). final5 uses **9 parts** (~400MB each; the last is 61,335,217 B):

```text
lineage_muyu-ota.zip.part1 .. part8   400,000,000 B each
lineage_muyu-ota.zip.part9             61,335,217 B
```

Join on Linux/macOS/Git Bash: `cat lineage_muyu-ota.zip.part* > lineage_muyu-ota.zip`. On Windows use 7-Zip or `copy /b` with all nine part names. Verify SHA256 `b6f0d432…`. Per-part hashes are in the Release's `RELEASE-SHA256SUMS.txt`.

## Known limitations

- No standard AOSP NFC; Smart Hub/NTAG stack not implemented.
- `mi_ext`/`mi_product` omitted; Xiaomi apps/AI/feature XML not present.
- No working updatable Game Driver in the official 4.0.4 base.
- GPU stutter observed in an older build is not confirmed fixed; LogFox/ADB logs needed.
- Optional Lineage touch glove/stylus/high-polling and LiveDisplay HALs are not implemented.
- Hypsys runs in a permissive coredomain for userdebug compatibility; tighten the policy before using this as a daily release.
- Only one rear camera is exposed; see Hardware notes.
- Unofficial, userdebug, self-signed; not affiliated with Xiaomi, Qualcomm or LineageOS.

## Credits & references

See [CREDITS.md](CREDITS.md) for full links. Key sources:

- [LineageOS](https://github.com/LineageOS) and [AOSP](https://source.android.com/)
- [PixelOS-muyu/android_device_xiaomi_muyu](https://github.com/PixelOS-muyu/android_device_xiaomi_muyu)
- [PixelOS-muyu/android_device_xiaomi_sm8635-common](https://github.com/PixelOS-muyu/android_device_xiaomi_sm8635-common)
- [LineageOS/android_packages_apps_Aperture](https://github.com/LineageOS/android_packages_apps_Aperture)
- Xiaomi HyperOS 4.0.4.0.XOYCNXM official package (vendor/ODM/firmware/Hypsys); Qualcomm Adreno/CamX.
- GitHub Releases storage limits: [About releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
