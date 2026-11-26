#!/usr/bin/env python3
"""光明之魂 GBA 简易版 v3 —— 参数化构建脚本。

从原版 ROM (gmzh1.gba) 重建 v3 简易版成品：
  1) 升级经验表 0x0F9DFC，98 条 u32le (Lv2~99)，每条整除 10
  2) 每级属性点 0x16B12: 0x04(+4) -> 0x10(+16)
  3) 每级技能点 0x16B18: 0x01(+1) -> 0x04(+4)
  4) 职业初始属性表 0x0F9CD8，4 职业 × 0x1C 字节，
     字段 [STR,DEX,INT,VIT] @ +0/+2/+4/+6：STR/DEX/INT ×2，VIT ×3

用法：
  python tools/build_v3.py <原版ROM路径> [输出路径]
  python tools/build_v3.py gmzh1.gba

校验：构建后逐区间回读，白名单外有任何字节变动即报错拒绝出片；
      输出 MD5 必须与定版 3016fd41f4c8261e6fd50e88a35bb4fb 一致。
依赖：Python 3.8+（纯标准库）。仅供已合法持有原版卡带者自用学习研究。
"""
import hashlib
import os
import struct
import sys

EXP_TABLE = 0x0F9DFC
EXP_COUNT = 98
CLASS_TABLE = 0x0F9CD8
CLASS_STRIDE = 0x1C
PATCH_ATTR_POINT = 0x16B12   # 04 -> 10
PATCH_SKILL_POINT = 0x16B18  # 01 -> 04
EXPECTED_MD5 = "3016fd41f4c8261e6fd50e88a35bb4fb"
ORIG_MD5 = "b07858c63176922e33e5a441ef13701d"
ORIG_SIZE = 8388608


def u16(b, off):
    return struct.unpack_from("<H", b, off)[0]


def u32(b, off):
    return struct.unpack_from("<I", b, off)[0]


def w16(b, off, v):
    struct.pack_into("<H", b, off, v & 0xFFFF)


def w32(b, off, v):
    struct.pack_into("<I", b, off, v & 0xFFFFFFFF)


def build(src):
    raw = open(src, "rb").read()
    if len(raw) != ORIG_SIZE:
        raise SystemExit(f"[!] 原版长度异常: {len(raw)} (应为 {ORIG_SIZE})")
    if hashlib.md5(raw).hexdigest() != ORIG_MD5:
        raise SystemExit("[!] 原版 MD5 不匹配，拒绝在不明 ROM 上构建")
    b = bytearray(raw)

    # 1) 经验表 ÷10
    for i in range(EXP_COUNT):
        off = EXP_TABLE + i * 4
        w32(b, off, u32(b, off) // 10)

    # 2) 加点指令
    assert b[PATCH_ATTR_POINT] == 0x04, f"加点原值异常: {b[PATCH_ATTR_POINT]:02X}"
    assert b[PATCH_SKILL_POINT] == 0x01, f"技能点原值异常: {b[PATCH_SKILL_POINT]:02X}"
    b[PATCH_ATTR_POINT] = 0x10
    b[PATCH_SKILL_POINT] = 0x04

    # 3) 职业初始属性 STR/DEX/INT ×2, VIT ×3
    for p in range(4):
        base = CLASS_TABLE + p * CLASS_STRIDE
        w16(b, base + 0, u16(b, base + 0) * 2)  # STR
        w16(b, base + 2, u16(b, base + 2) * 2)  # DEX
        w16(b, base + 4, u16(b, base + 4) * 2)  # INT
        w16(b, base + 6, u16(b, base + 6) * 3)  # VIT

    # 4) 白名单校验：改动必须全部落在允许区间
    allowed = [(EXP_TABLE, EXP_TABLE + EXP_COUNT * 4),
               (CLASS_TABLE, CLASS_TABLE + 4 * CLASS_STRIDE),
               (PATCH_ATTR_POINT, PATCH_ATTR_POINT + 1),
               (PATCH_SKILL_POINT, PATCH_SKILL_POINT + 1)]

    def in_allowed(i):
        return any(a <= i < z for a, z in allowed)

    bad = [i for i in range(len(raw)) if raw[i] != b[i] and not in_allowed(i)]
    if bad:
        raise SystemExit(f"[!] 白名单外有 {len(bad)} 字节变动，首处 {bad[0]:06X}，拒绝出片")

    return bytes(b)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "光明之魂_简易版v3.gba"
    data = build(src)
    md5 = hashlib.md5(data).hexdigest()
    print(f"[+] 构建完成: {len(data)} 字节, MD5 {md5}")
    if md5 != EXPECTED_MD5:
        raise SystemExit(f"[!] MD5 与定版不符 (期望 {EXPECTED_MD5})，拒绝出片")
    open(out, "wb").write(data)
    print(f"[+] 已写出 {out} — MD5 校验通过")


if __name__ == "__main__":
    main()
