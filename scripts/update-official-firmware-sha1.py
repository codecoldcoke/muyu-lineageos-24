#!/usr/bin/env python3
"""Replace the device tree radio images with official HyperOS 4.0.4 firmware and update Android.mk SHA1s.

The device tree normally expects the radio images under
    <lineage>/vendor/xiaomi/muyu/radio
and has SHA1 checks in
    <lineage>/vendor/xiaomi/muyu/Android.mk

Usage:
    python3 scripts/update-official-firmware-sha1.py \
        --lineage-root /path/to/lineage \
        --official-images /path/to/hyperos/hyperos/hyperos/images
"""
import argparse
import hashlib
import re
import shutil
import sys
from pathlib import Path

# target radio filename -> official fastboot filename
MAPPING = {
    "abl.img": "abl.elf",
    "aop.img": "aop.mbn",
    "aop_config.img": "aop_devcfg.mbn",
    "bluetooth.img": "BTFM.bin",
    "cpucp.img": "cpucp.elf",
    "cpucp_dtb.img": "cpucp_dtbs.elf",
    "devcfg.img": "devcfg.mbn",
    "dsp.img": "dspso.bin",
    "featenabler.img": "featenabler.mbn",
    "hyp.img": "hypvmperformance.mbn",
    "imagefv.img": "imagefv.elf",
    "keymaster.img": "keymint.mbn",
    "modem.img": "NON-HLOS.bin",
    "qupfw.img": "qupv3fw.elf",
    "shrm.img": "shrm.elf",
    "tz.img": "tz.mbn",
    "uefi.img": "uefi.elf",
    "uefisecapp.img": "uefi_sec.mbn",
    "xbl.img": "xbl_s.melf",
    "xbl_config.img": "xbl_config.elf",
    "xbl_ramdump.img": "XblRamdump.elf",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lineage-root", required=True)
    ap.add_argument("--official-images", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    lineage = Path(args.lineage_root).resolve()
    official = Path(args.official_images).resolve()
    radio = lineage / "vendor/xiaomi/muyu/radio"
    mk = lineage / "vendor/xiaomi/muyu/Android.mk"
    backup = lineage / "vendor/xiaomi/muyu/radio.before-official"
    if not radio.is_dir():
        print(f"radio dir not found: {radio}", file=sys.stderr)
        return 1
    if not mk.is_file():
        print(f"Android.mk not found: {mk}", file=sys.stderr)
        return 1

    for dst, src in MAPPING.items():
        if not (official / src).is_file():
            print(f"missing official image: {official / src}", file=sys.stderr)
            return 1

    print(f"{'dry-run: ' if args.dry_run else ''}radio dir: {radio}")
    if not args.dry_run and not backup.exists():
        shutil.copytree(radio, backup)
        print("backed up old radio to", backup)

    for dst, src in MAPPING.items():
        if not args.dry_run:
            shutil.copy2(official / src, radio / dst)
        print(f"  {dst:16s} <- {src}")
    if args.dry_run:
        return 0

    text = mk.read_text()
    pat = re.compile(r"(\$\(call add-radio-file-sha1-checked,radio/([^,]+),)([0-9a-f]+)(\))")

    def repl(m):
        name = m.group(2)
        h = hashlib.sha1((radio / name).read_bytes()).hexdigest()
        return m.group(1) + h + m.group(4)

    new_text = pat.sub(repl, text)
    mk.write_text(new_text)
    print("updated SHA1s in", mk)
    print("Now rebuild the OTA. Target RADIO images are zero-padded to partition size by the build.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
