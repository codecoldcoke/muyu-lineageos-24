#!/usr/bin/env python3
"""Populate the Hypsys system_ext prebuilts from the user's own official W 4.0.4 system_ext.

No Xiaomi binaries are stored in this repository. Extract system_ext.img from the official
HyperOS 4.0.4 super image (for example with fsck.erofs) and point this script at that
directory:

    python3 scripts/install-hypsys-from-official.py --system-ext-dir /path/to/w404_system_ext

The target directory is device/xiaomi/muyu/prebuilt/hypsys (relative to this repository).
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

FILES = [
    "bin/hypsys_system",
    "lib64/xiaomi.system.hypsys.common-V2-ndk.so",
    "lib64/libmqsas.so",
    "lib64/miui.mqsas.native-cpp.so",
    "lib64/libmisight.so",
    "lib64/vendor.xiaomi.hardware.misys.common-V3-ndk.so",
    "lib64/vendor.xiaomi.hardware.misys.core-V1-ndk.so",
    "framework/xiaomi.system.hypsys.common-V2-java.jar",
    "etc/permissions/xiaomi.system.hypsys.common-V2-java-permission.xml",
    "etc/vintf/manifest/manifest_hypsys_system.xml",
    "etc/init/hypsys_system.rc",
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--system-ext-dir", required=True, help="extracted official system_ext root")
    ap.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[1]))
    args = ap.parse_args()

    src = Path(args.system_ext_dir)
    repo = Path(args.repo_root).resolve()
    dst = repo / "device/xiaomi/muyu/prebuilt/hypsys"

    for rel in FILES:
        sp = src / rel
        if not sp.exists():
            print(f"missing source file: {sp}", file=sys.stderr)
            return 1
    for rel in FILES:
        dp = dst / rel
        dp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / rel, dp)

    rc = dst / "etc/init/hypsys_system.rc"
    text = rc.read_text()
    # AOSP has neither everybody nor product_hyperengine groups.
    text = text.replace("group system root cache log everybody product_hyperengine",
                        "group system root cache log")
    rc.write_text(text)
    print(f"Hypsys files installed into {dst}")
    print("AOSP-compatible init rc group line:", [l for l in text.splitlines() if l.strip().startswith("group ")])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
