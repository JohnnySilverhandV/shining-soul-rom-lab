# shining-soul-rom-lab · 光明之魂 GBA 简易版改造

世嘉 GBA《光明之魂》(SHINING SOUL) **简易版 ROM 改造**的参数化构建脚本：更快升级（经验 ÷10）、更多成长（属性点 +16 / 技能点 +4）、更高初始属性（STR/DEX/INT ×2、VIT ×3，1 级不再暴毙）。

> 📦 资料包下载：Gitee Releases(https://gitee.com/johnny-silver-hand123/shining-soul-rom-lab/releases) ｜ GitHub Releases(https://github.com/JohnnySilverhandV/shining-soul-rom-lab/releases)

## 源码仓库

| 平台 | 地址 |
|---|---|
| GitHub | https://github.com/JohnnySilverhandV/shining-soul-rom-lab |
| Gitee（国内直连） | https://gitee.com/johnny-silver-hand123/shining-soul-rom-lab |

> 本仓库只收构建脚本与文档；ROM 本体、成品 bin 与资料包一律走 Release 附件，不进 git。补丁仅供已合法持有原版卡带者自用学习研究。

---

## 🆕 更新日志

### v1.0.0 — GBA 简易版 v3 定稿（2026-11-26）

- 升级所需经验 ÷10（300→30 / 750→75 …，98 条 u32 表逐项整除）
- 每级属性点 +4→+16、技能点 +1→+4（两条 Thumb 立即数指令）
- 四职业初始 STR/DEX/INT ×2、VIT ×3（弓箭手 HP 约 74，1 级不再暴毙）
- 全部改动上机实测通过；构建脚本逐字节重建定版，MD5 `3016fd41...` 一致
- 遗留项（掉落金币 / 爆率 / 鉴定极品率）为运行时计算，无静态表，经排查后主动收手未纳入

---

## ✨ 功能

| 项 | 原版 | v3 简易版 | 上机验证 |
|---|---|---|---|
| 升级所需经验 | 300 / 750 / 1350 … | 30 / 75 / 135 …（÷10） | ✅ |
| 每级属性点 | +4 | +16 | ✅ |
| 每级技能点 | +1 | +4 | ✅ |
| 初始 STR / DEX / INT | 各职业原值 | ×2 | ✅ |
| 初始 VIT（管 HP） | 各职业原值 | ×3 | ✅ |

四职业初始属性明细（STR/DEX/INT/VIT）：

| 职业 | 原值 | v3 |
|---|---|---|
| 职业0 | 15/15/0/15 | 30/30/0/45 |
| 职业1 | 5/10/20/10 | 10/20/40/30 |
| 职业2（弓箭手） | 13/20/0/12 | 26/40/0/36 |
| 职业3 | 16/12/0/17 | 32/24/0/51 |

## 🚀 使用

直接用模拟器打开资料包内 `光明之魂_简易版v3.gba` 开新游戏即可——免补丁成品，不需要打补丁、不需要原版。

如需从原版重建：

```bash
python tools/build_v3.py <原版gmzh1.gba路径> [输出路径]
# 例: python tools/build_v3.py gmzh1.gba
```

- 脚本校验原版 MD5（`b07858c6...`）与长度，非原版拒绝构建
- 构建后白名单断言：经验表 / 职业表 / 两条加点指令之外有任何字节变动即拒绝出片
- 成品 MD5 必须为 `3016fd41f4c8261e6fd50e88a35bb4fb`，否则拒绝出片
- 依赖：Python 3.8+（纯标准库，无第三方依赖）

## 🛠 技术要点

- 平台：GBA（SHINING SOUL，8,388,608 字节，Thumb 指令）
- 经验表 `0x0F9DFC`：98 条 u32le（Lv2~99），`0x16AD0` 反汇编确认为减法式经验判定
- 加点指令 `0x16B12`（属性点）、`0x16B18`（技能点），Thumb 立即数单字节改
- 角色初始属性表 `0x0F9CD8`：4 职业 × 0x1C 字节，字段 `[STR,DEX,INT,VIT]`，由 `0x14D00` / `0x169D8` 两处引用确认；字段语义经 v2 签名诊断版上机实测锁定（STR→攻击、DEX→命中/回避、VIT×2+2→HP）
- 角色结构：元数据基址 `0x03003D10`（+0x24 经验 / +0x28 等级 / +0x2C 属性点 / +0x30 技能点）
- 方法论：静态推断连续翻车即收手，未经上机实证不交付；详见 ima 逆向库案例 04

## 📄 License

MIT © 2026 JohnnySilverhandV
