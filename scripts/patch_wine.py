#!/usr/bin/env python3
"""修正 Gcenx Wine Stable 11.0_1 的兩個檔案（只改 Wine，不動遊戲）。

mfplat.dll   讓 MFCreateDXGIDeviceManager 回傳 E_NOTIMPL。Wine 解碼影片用的貼圖不能共享，
             Unity 拿不到畫面；回傳這個錯誤後，Unity 會改用一般記憶體傳送畫面。
userenv.dll  補上 DeriveAppContainerSidFromAppContainerName，內嵌瀏覽器會呼叫它。
             機器碼由 src/derive_sid.c 編譯而來。

只接受 SHA-256 相符的已知檔案。用法: python3 patch_wine.py <Wine 的 x86_64-windows 資料夾>
"""
import base64
import hashlib
import os
import pathlib
import struct
import sys

KNOWN_SHA256 = {
    "mfplat.dll": "77fe553018561738b5354843b2e4d0f9bf396652699e2a01392aa2e03e0f5d96",
    "userenv.dll": "ef092a8d14e66be8ef618005b85700d5b22d3eef34b76c54a2c308dd5443ff2f",
}
NEW_EXPORT = "DeriveAppContainerSidFromAppContainerName"

# src/derive_sid.c 編譯後的 .text，以及函式和位址表在其中的位移
CODE_ENTRY, CODE_SLOTS = 0x0, 0x3f0
CODE = base64.b64decode("""
QVZWV1NIgexYAQAASLir2YMfGc3gW0iJRCR4SLh/Ug5RjGgFm0iJRCRwSLhy8248OvVPpUiJRCRoSLhn5glqha5nu0iJRCRg
uFcAB4BIhdIPhKABAABIidZIxwIAAAAASIXJD4SNAQAARA+3MWZFhfYPhH8BAABFMcBCxoQEkAAAAABJ/8BJgfjAAAAAdetJ
x8D6////QbkPAAAAScfC+v///0G7AAAAAEn/wkUPRNlGiJwEkAAAAE2J0HXmMdsx/0iB/4AAAAAPhCgBAABFjUa/RInyg8og
ZkGD+BpBD0PWiJQ8kAAAAIi0PJEAAABED7d0OQJIg8cCg8MQZkWF9nW/jUdIg+DAxoQ8kAAAAICNSP6JwoPqAYicFJAAAACI
vAyQAAAAciaJw0Ux9kiNfCRgSo0UNEiBwpAAAABIifnovgAAAEmDxkBJOd5y5DHAi0yEYA/JiUyEYEj/wEiD+Ah17UiNBYYC
AACLCItQBExjwUhjykiLPAhIjQ28AwAAQv8UAEiNFZUDAABIicH/10iFwHRci0wkeItUJHREi0QkcESLVCRsRItcJGhEi0wk
YIt8JGRIiXQkUIlMJEiJVCRARIlEJDhEiVQkMESJXCQoiXwkIEiNjCSKAAAAsghBuAIAAAD/0MH4HyUOAAeA6wW4AUAAgEiB
xFgBAABbX15BXsNBV0FWQVVBVFZXVVNIgewoAQAAMcBEiwSCQQ/IRIlEhCBI/8BIg/gQdeu4EAAAAESLRCQgi1SE5EGJ0UHB
wRlBidJBwcIORTHKQYnRQcHpA0Ux0UUBwUQDTIQERItEhBhFicJBwcIPRYnDQcHDDUUx00HB6ApFMdhFAchEiUSEIEj/wEGJ
0EiD+EB1qDHAixSBiRSESP/ASIP4CHXxi1wkHItsJBCLRCQUi1QkGESLHCSLdCQERItEJAhEi3QkDEUxyUyNFVQBAACJ14nC
iehEifVBicdBwccaRYnGQYnEQcHEFUGJ8EGJxUHBxQdFMfxFMeVBAd2J1jH+IcZHAywRMf5BAfVGA2wMIESJ3kHBwx6J88HD
E0Qx20GJ90HBxwpBMd9EifNEMcMh80WJ80Uhw0Ex20UB+0QB7UUB60mDwQSJ+0mB+QABAAAPhXn///+JfCQciWwkEIlEJBSJ
VCQYRIkcJIl0JAREiUQkCESJdCQMMcCLFIQBFIFI/8BIg/gIdfFIgcQoAQAAW11fXkFcQV1BXkFfw7gBAAAAwwAAAAAAAAAA
AAAAAMgTAAABAAAAAgAAAAIAAADOEwAA1hMAAN4TAABzLmRsbAAAEAAA8BMAAOITAADpEwAAAAABAGRlcml2ZQByZWwAzMzM
ERERESIiIiIAAAAAAAAAAGfmCWqFrme7cvNuPDr1T6V/Ug5RjGgFm6vZgx8ZzeBbmC+KQpFEN3HP+8C1pdu16VvCVjnxEfFZ
pII/ktVeHKuYqgfYAVuDEr6FMSTDfQxVdF2+cv6x3oCnBtybdPGbwcFpm+SGR77vxp3BD8yhDCRvLOktqoR0StypsFzaiPl2
UlE+mG3GMajIJwOwx39Zv/ML4MZHkafVUWPKBmcpKRSFCrcnOCEbLvxtLE0TDThTVHMKZbsKanYuycKBhSxykqHov6JLZhqo
cItLwqNRbMcZ6JLRJAaZ1oU1DvRwoGoQFsGkGQhsNx5Md0gntbywNLMMHDlKqthOT8qcW/NvLmjugo90b2OleBR4yIQIAseM
+v++kOtsUKT3o/m+8nhxxlJ0bEFsbG9jYXRlQW5kSW5pdGlhbGl6ZVNpZABuAHQAZABsAGwALgBkAGwAbAAAAA==
""")


class PE:
    def __init__(self, data):
        self.data = bytearray(data)
        self.header = self.u32(60)[0]
        self.count = struct.unpack_from("<H", self.data, self.header + 6)[0]
        self.optional = self.header + 24
        self.table = self.optional + struct.unpack_from("<H", self.data, self.header + 20)[0]
        self.sections = [struct.unpack_from("<8sIIII", self.data, self.table + 40 * i) for i in range(self.count)]

    def u32(self, offset, count=1):
        return struct.unpack_from(f"<{count}I", self.data, offset)

    def offset(self, rva):
        for _, _, start, size, raw in self.sections:
            if start <= rva < start + size:
                return raw + rva - start
        raise ValueError(f"找不到 RVA {rva:#x}")

    def text(self, rva):
        start = self.offset(rva)
        return self.data[start:self.data.index(0, start)].decode()

    def exports(self):
        """名稱 -> (序號索引, RVA)"""
        directory = self.offset(self.u32(self.optional + 112)[0])
        _, names, funcs_rva, names_rva, ords_rva = self.u32(directory + 20, 5)
        result = {}
        for i in range(names):
            index = struct.unpack_from("<H", self.data, self.offset(ords_rva) + 2 * i)[0]
            result[self.text(self.u32(self.offset(names_rva) + 4 * i)[0])] = (
                index, self.u32(self.offset(funcs_rva) + 4 * index)[0])
        return result

    def import_slots(self):
        """匯入函式名稱 -> 位址表中的 RVA"""
        result = {}
        entry = self.offset(self.u32(self.optional + 120)[0])
        while True:
            lookup, _, _, name, slots = self.u32(entry, 5)
            if not name:
                return result
            i = 0
            while True:
                value = struct.unpack_from("<Q", self.data, self.offset(lookup) + 8 * i)[0]
                if not value:
                    break
                result[self.text(value + 2)] = slots + 8 * i
                i += 1
            entry += 20


def patch_mfplat(data):
    pe = PE(data)
    start = pe.offset(pe.exports()["MFCreateDXGIDeviceManager"][1])
    pe.data[start:start + 6] = bytes.fromhex("b801400080c3")  # mov eax, E_NOTIMPL; ret
    return pe.data


def patch_userenv(data):
    pe = PE(data)
    exports = pe.exports()
    slots = pe.import_slots()
    base = pe.u32(pe.optional + 56)[0]  # 新區段接在映像最後面
    body = bytearray(CODE)
    here = base + CODE_SLOTS
    struct.pack_into("<ii", body, CODE_SLOTS, slots["GetModuleHandleW"] - here, slots["GetProcAddress"] - here)
    body += bytes(-len(body) % 16)

    # 重建匯出表，加上新函式
    header = list(struct.unpack_from("<IIHHIIIIIII", pe.data, pe.offset(pe.u32(pe.optional + 112)[0])))
    old_count = header[6]
    funcs = [*pe.u32(pe.offset(header[8]), old_count), base + CODE_ENTRY]
    names = sorted([(name, index) for name, (index, _) in exports.items()] + [(NEW_EXPORT, old_count)])
    directory = base + len(body)
    funcs_rva = directory + 40
    names_rva = funcs_rva + 4 * len(funcs)
    ords_rva = names_rva + 4 * len(names)
    strings_rva = ords_rva + 2 * len(names)
    strings, name_rvas = bytearray(), []
    for name, _ in names:
        name_rvas.append(strings_rva + len(strings))
        strings += name.encode() + b"\0"
    header[6:11] = [len(funcs), len(names), funcs_rva, names_rva, ords_rva]
    body += struct.pack("<IIHHIIIIIII", *header)
    body += struct.pack(f"<{len(funcs)}I", *funcs)
    body += struct.pack(f"<{len(names)}I", *name_rvas)
    body += struct.pack(f"<{len(names)}H", *[index for _, index in names])
    body += strings

    size = len(body)
    body += bytes(-size % 0x1000)
    pe.data += bytes(-len(pe.data) % 0x1000)
    struct.pack_into("<8sIIIIIIHHI", pe.data, pe.table + 40 * pe.count,
                     b".bd2", size, base, len(body), len(pe.data), 0, 0, 0, 0, 0x60000060)
    struct.pack_into("<H", pe.data, pe.header + 6, pe.count + 1)
    struct.pack_into("<I", pe.data, pe.optional + 56, base + len(body))
    struct.pack_into("<II", pe.data, pe.optional + 112, directory, base + size - directory)
    return pe.data + body


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = pathlib.Path(sys.argv[1])
    results = {}
    for name, patch in (("mfplat.dll", patch_mfplat), ("userenv.dll", patch_userenv)):
        data = (folder / name).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest != KNOWN_SHA256[name]:
            sys.exit(f"不是已測試的 {name}，停止，沒有修改任何檔案。\n  SHA-256: {digest}")
        results[name] = patch(data)
    for name, data in results.items():
        temporary = folder / (name + ".new")
        temporary.write_bytes(data)
        os.replace(temporary, folder / name)
        print(f"已修正 {name}")


if __name__ == "__main__":
    main()
