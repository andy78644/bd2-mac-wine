#!/usr/bin/env python3
"""修正 Sikarugir Wine 11.0 的 winemac.so，讓它能搭配 Gcenx Wine Stable 11.0_1 的 wineserver。

兩者的 wineserver 請求編號差 1，導致視窗與滑鼠事件收不到。
只接受 SHA-256 相符的已知檔案；其他版本的位移不同，會直接拒絕。

用法: python3 patch_winemac.py <原始 winemac.so> <輸出檔>
"""
import hashlib
import pathlib
import struct
import subprocess
import sys

KNOWN_SHA256 = "24b1744bc54b1023359ffe5125c70c03714d7646046591d232ee7949cf1e97be"

# (檔案位移, Sikarugir 的請求編號, Gcenx 的請求編號)
PATCHES = [
    (0x2C0D7, 0x74, 0x73),  # macdrv_init_thread_data：登記事件佇列
    (0x2FDF1, 0xA5, 0xA4),  # 滑鼠事件
    (0x3007B, 0xA5, 0xA4),  # 滑鼠滾輪
    (0x3018E, 0xA5, 0xA4),  # 滑鼠事件
    (0x38CD9, 0x9D, 0x9C),  # macdrv_SetDesktopWindow
    (0x38D3E, 0x9C, 0x9B),  # macdrv_SetDesktopWindow
    (0x3E77A, 0xC4, 0xC3),
]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source, target = map(pathlib.Path, sys.argv[1:])
    if target.exists():
        sys.exit(f"輸出檔已存在，不覆寫: {target}")
    data = bytearray(source.read_bytes())
    digest = hashlib.sha256(data).hexdigest()
    if digest != KNOWN_SHA256:
        sys.exit(f"不是已測試的 winemac.so，停止。\n  SHA-256: {digest}")
    for offset, old, new in PATCHES:
        # c7 85 <disp32> <imm32> = movl $imm32, disp32(%rbp)
        opcode = bytes(data[offset:offset + 2])
        value = struct.unpack_from("<I", data, offset + 6)[0]
        if opcode != b"\xc7\x85" or value != old:
            sys.exit(f"位移 {offset:#x} 的內容不符，停止。")
        struct.pack_into("<I", data, offset + 6, new)
    target.write_bytes(data)
    subprocess.run(["codesign", "-f", "-s", "-", str(target)], check=True)
    print(f"已修正 {len(PATCHES)} 處並重新簽章: {target}")


if __name__ == "__main__":
    main()
