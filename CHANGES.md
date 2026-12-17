# Changes relative to upstream / official 4.0.4

This project is based on the PixelOS-muyu device trees, LineageOS 24.0 and the official **Xiaomi HyperOS 4.0.4.0.XOYCNXM China (CN / domestic)** base. This document lists **everything this project changed** so others can reproduce or review it.

## Repository split

Following the LineageOS device-tree convention, the work is split into:

| Repo | Contents |
|---|---|
| `android_device_xiaomi_muyu` | Device configuration, overlays, sepolicy, Hypsys init/VINTF metadata |
| `android_device_xiaomi_sm8635-common` | Shared SM8635 configuration and HAL sources |
| `muyu-lineageos-24` | Build docs, framework patches, scripts, overlay/SDK overrides, release assets |
| `proprietary_vendor_xiaomi_muyu` | Vendor extraction metadata/scripts only (no blobs; official Xiaomi blobs are not redistributed) |

The kernel is **not forked**: the build uses the official 4.0.4 kernel/boot chain (Linux 6.1.157). No changes were made to kernel source.

## 1. `android_device_xiaomi_muyu`

Base: [PixelOS-muyu/android_device_xiaomi_muyu](https://github.com/PixelOS-muyu/android_device_xiaomi_muyu), commit `e52da96` (Fechinator).

### `device.mk`

- Added `PRODUCT_EXTRA_VNDK_VERSIONS := 34`: official vendor/ODM are Android 14 (API 34); without the VNDK 34 APEX in system_ext, linkerconfig/keystore fail.
- Added fingerprint Soong config + `android.hardware.biometrics.fingerprint-service.xiaomi` and fingerprint permission XML.
- Added keyboard packages (`Vendor_15d9_Product_00a3.idc`, `xiaomi-keyboard`) and overlays (`FrameworksResMuyu`, `SettingsProviderResMuyu`).
- Added `init.muyu.rc`, Soong namespaces and vendor Soong namespaces.
- **Restored product module blocks** from the pre-clean device configuration (`device.mk.bak-before-clean`, 599 lines): display/composer libraries, vendor HAL/audio/display/telephony modules, symlinks, vendor compatibility files, etc. These were removed during an earlier boot-debugging minimal build and caused charging/sensor/LED regressions when left out.
- Declared `vendor.qti.hardware.display.composer-service.rc` and `CneApp.libvndfwk_detect_jni.qti_vendor_symlink` (lost when the prebuilt composer was replaced).
- Added Hypsys system_ext `PRODUCT_COPY_FILES` (binary/libs/jar/init rc/manifest/permission all extracted from the user's official 4.0.4 base by the build-repo script).
  - `prebuilt/hypsys/` itself contains only the edited init rc, VINTF manifest and permission XML in this repository; binaries/libs/jar are populated from the official base and not committed.
- Intentionally **did not** add NFC packages/HALs: hardware is NTAG/Smart Hub, not NCI; no AOSP NFC service is possible.

### `BoardConfig.mk`

- `BOARD_PREBUILT_BOOTIMAGE`, `BOARD_PREBUILT_VENDOR_BOOTIMAGE`, `BOARD_PREBUILT_INIT_BOOT_IMAGE`, `BOARD_PREBUILT_DTBOIMAGE` point at official 4.0.4 images in `prebuilt/` (not committed).
- Release-key AVB configuration:
  - top vbmeta: `releasekey4096.pem`, SHA256_RSA4096, rollback 1, flags 3, chain to `vbmeta_system`;
  - vbmeta_system: `releasekey.pem`, SHA256_RSA2048, rollback 1, flags 0.
- `BUILD_BROKEN_VINTF_PRODUCT_COPY_FILES := true` to allow installing the official Hypsys VINTF fragment via `PRODUCT_COPY_FILES` (it is a valid official fragment; the build's Makefile otherwise rejects any VINTF metadata in copy files).

### `lineage_muyu.mk`

- `PRODUCT_BUILD_VENDOR_BOOT_IMAGE := false`: indispensable to keep the official 4.0.4 `vendor_boot` (otherwise the kernel build regenerates a vendor_boot that is incompatible with the official boot chain).
- Device build-time overlay `PRODUCT_PACKAGE_OVERLAYS += device/xiaomi/muyu/overlay`.
- `ro.surface_flinger.game_default_frame_rate_override=144`.
- Product model `24091RPADG`, `muyu_global` / `muyu`, build fingerprint/version overrides for `OS4.0.4.0.XOYCNXM`.

### Overlays

- `overlay/frameworks/base/core/res/res/values/config.xml`: default peak refresh 144Hz, default 0, keyguard max 60Hz; green battery ARGB integers.
- `overlays/FrameworksResMuyu/.../config.xml`: battery low/medium/full ARGB = `0xFF00FF00` (green charging LED).
- `overlays/SettingsProviderResMuyu/res/values/defaults.xml`: device name, `def_accelerometer_rotation=true`, `def_show_ime_with_hard_keyboard=true`.
- Removed earlier "force desktop off" overlay booleans; desktop support remains true (see section 4).

### `sepolicy/private` (new)

- `hypsys_system.te`: `type hypsys_system, domain, coredomain; permissive hypsys_system; ... init_daemon_domain`.
- `file_contexts`: `/system_ext/bin/hypsys_system u:object_r:hypsys_system_exec:s0`.
- This is a userdebug compatibility measure for the official Hypsys service; tighten before production.

### `prebuilt/hypsys` (text only)

- `hypsys_system.rc`: official init rc with AOSP-incompatible groups (`everybody`, `product_hyperengine`) removed from the `group` line.
- `manifest_hypsys_system.xml`, `xiaomi.system.hypsys.common-V2-java-permission.xml`.
- Binaries (`hypsys_system`, `libmqsas`, `miui.mqsas.native-cpp`, `libmisight`, `misys` NDK libs, Hypsys NDK lib, framework jar) are extracted from the user's official base by `scripts/install-hypsys-from-official.py` in the build repo.

### Other

- Official 4.0.4 boot/recovery images `device/xiaomi/muyu-kernel/dtbo.img` and `device/xiaomi/muyu/prebuilt/dtbo.img` were aligned with the official base. Target dtbo remains the self-built 25,165,824-byte image (SHA256 `8057a894…`).

## 2. `android_device_xiaomi_sm8635-common`

Base: [PixelOS-muyu/android_device_xiaomi_sm8635-common](https://github.com/PixelOS-muyu/android_device_xiaomi_sm8635-common), commit `cf6999b` (Fechinator).

`BoardConfigCommon.mk` changes:

- Dynamic partition layout reduced to the standard Lineage **7 partitions**:
  `system vendor odm product system_ext system_dlkm vendor_dlkm` (no `mi_ext`/`mi_product`).
- `BOARD_SUPER_PARTITION_SIZE := 11274289152`; qti dynamic group size `11263803392`, matching the official 4.0.4 group.
- Official vendor/ODM/dlkm prebuilt images:
  - `BOARD_PREBUILT_VENDORIMAGE`, `BOARD_PREBUILT_ODMIMAGE`, `BOARD_PREBUILT_SYSTEM_DLKMIMAGE`, `BOARD_PREBUILT_VENDOR_DLKMIMAGE`.
- Partition sizes set from the official 4.0.4 images (vendor 1,271,914,496; odm 1,691,033,600; system_dlkm 22,585,344; vendor_dlkm 38,350,848).
- Official `qti_dynamic_partitions` group, EROFS/F2FS/ext4 and postinstall filesystem types aligned (`FILESYSTEM_TYPE_*`), avoiding OTA status 63.
- Removed the earlier custom super/9-partition experiments.

## 3. `proprietary_vendor_xiaomi_muyu`

No blobs or firmware are committed. The repo only carries `proprietary-files.txt`, `proprietary-firmware.txt`, `extract-files.py` and `setup-makefiles.py` to describe/extract the official 4.0.4 blobs from a user's own base. Firmware must come from the official W 4.0.4 package; see `scripts/update-official-firmware-sha1.py` in the build repo.

## 4. LineageOS source changes (outside the device repos)

These files are provided under `overrides/` in the build repo; copy them over the matching paths in the Lineage source tree:

- `vendor/lineage/overlay/common/frameworks/base/core/res/res/values/config.xml`
  - `config_isDesktopModeSupported=true` (restored; do not force desktop off).
- `vendor/lineage/overlay/tablet/frameworks/base/core/res/res/values/config.xml`
  - `config_canInternalDisplayHostDesktops=true`.
- `lineage-sdk/sdk/src/java/org/lineageos/internal/notification/LineageBatteryLights.java`
  - `BATTERY_LIGHT_FULL_CHARGE_DISABLED` default 1 → 0; `BATTERY_LIGHT_PULSE` default 1 → 0, so charging stays a solid green battery LED and no notification/pulse light.

### Framework patches

- `patches/frameworks/0001-desktop-optional-auto-enter.patch`
  - `DesktopDisplayModeController.kt`: keyboard+touchpad auto desktop-first now requires `persist.muyu.desktop_auto_enter=1` (default false). External-display auto desktop preserved; manual Recents add-desktop button remains.
- `patches/frameworks/0002-camera-keep-refresh-rate.patch`
  - `CameraServiceProxy.java`: skips `addRefreshRateRangeForPackage` while a camera is active unless `persist.muyu.camera_low_refresh=1`. Fixes Aperture 48Hz and shade-while-camera 48–60Hz.

### Firmware / build inputs (scripts, not committed)

- `vendor/xiaomi/muyu/radio/*` replaced by official W 4.0.4 firmware (21 images); `vendor/xiaomi/muyu/Android.mk` SHA1s updated. Target RADIO files are official content zero-padded to partition size.
- Full OTA 34 partitions; 7 dynamic partitions; release-key signed; no `mi_ext`/`mi_product`.

## 5. Deliberate design decisions

- **Official boot chain**: official 4.0.4 boot/vendor_boot/init_boot/kernel; self-built boot chain did not boot reliably and was abandoned with user approval.
- **Official vendor/ODM**: no custom vendor/ODM; vendor/ODM are official 4.0.4 prebuilts (`OS4.0.2.1.XOYCN`).
- **7 partitions**: keeps standard Lineage layout; omits Xiaomi `mi_ext`/`mi_product` (content is Xiaomi apps/AI/overlays/device_features; no sensor/charging/Hypsys).
- **Official firmware**: replaced older device-tree radio images; fixes charging/sensor regressions.
- **Hypsys in system_ext**: required for sensors; SELinux permissive coredomain on userdebug.
- **No NFC code**: NTAG hardware for Smart Hub, not NCI; standard AOSP NFC impossible.
- **Game Driver not usable**: official 4.0.4 only ships a placeholder pre-release APK (8.5KB, no ABI/native libs); no stable driver.
- **Compiled artifacts** are published only as GitHub Release assets (OTA split into two <2GiB parts); no OTA/binaries/keys in git.

## 6. Reference build

See `RELEASE.md` for final5 checksums, split asset instructions, and the exact verification commands.
