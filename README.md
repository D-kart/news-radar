# 舆情雷达.skill · news-radar

> 投研台的耳朵。只负责听清外面在说什么，不负责判断该怎么办。

![version](https://img.shields.io/badge/version-1.0.0-blue)
![license](https://img.shields.io/badge/license-MIT-green)
![layer](https://img.shields.io/badge/layer-L1%20tool-orange)
![platforms](https://img.shields.io/badge/platforms-Claude%20%7C%20WorkBuddy%20%7C%20OpenClaw%20%7C%20Hermes%20%7C%20SkillHub-lightgrey)
![made by](https://img.shields.io/badge/made%20by-OPC--Studio-black)

---

## 这是什么

`news-radar` 是 **VC-Desk 投研矩阵**的工具层（L1）组件，符合
[agentskills.io](https://agentskills.io) 开放规范。

它做一件事：**给定关注对象，返回去重后的结构化信号条目。**

```
输入：公司名 / 赛道关键词 / 投资机构名 + 时间窗
  ↓
输出：干净的信号数组（日期 / 标题 / 链接 / 分类 / 情绪 / 置信度）
```

不写报告、不下判断、不做投资建议——那是上层 skill 的事。

## 为什么它值得单独存在

一级市场投研里有三个高频动作，本质是**同一个抓取行为**：

| 动作 | 关注对象 |
|---|---|
| 每天看行业动态 | 关注赛道 |
| 捕捉新赛道趋势 / 扫头部机构在投什么 | 赛道关键词 + 机构名 |
| 盯已投项目有没有出事 | 已投公司名 |

把它抽成一个工具，三处复用，改一次全都受益。

## 核心能力

| # | 能力 | 说明 |
|---|---|---|
| 1 | **三类关注对象解析** | 公司（含工商全称 / 简称 / 品牌名 / **曾用名**）、赛道（含排除词降噪）、机构（含投资动作限定词）|
| 2 | **主动找负面** | deep 模式单独跑负面定向检索轮（诉讼 / 处罚 / 裁员 / 欠款 / 纠纷 / 停产）|
| 3 | **三层去重** | URL → 标题相似 → 事件（同标的+日期±2天+同分类）。附 `dedup.py` 工具 |
| 4 | **七类信号分类** | 司法行政 / 股权融资 / 人员 / 业务 / 财务 / 舆情 / 政策行业 |
| 5 | **置信度分级** | 官方与权威署名报道 high；主流转载 mid；自媒体与传闻性表述 low |
| 6 | **写回底档** | 命中在库项目时追加写入 `deal.yaml` 的 `news_log`（只 append 不覆盖）|

## 三条设计取舍

**1. 负面优先排序。** 投研台时间成本高，坏消息的时效价值远高于好消息——
融资喜讯晚看一天没损失，诉讼晚看一天可能错过窗口。

**2. 「没查到」≠「没有」。** 深扫报告里"未发现负面信号"必须配盲区说明。
下游据此判断能否给"平稳"结论，混淆这两者会害人。

**3. low 置信度条目保留但标明。** 投后监控中传闻常先于事实，
不许因为拿不准就静默丢弃。

## 中国一级市场的四个已知局限

这四条会写进每份输出的免责段，不隐瞒：

1. 大量交易不披露，早期轮次尤其低，检索不到不等于没发生
2. 融资金额与估值常有水分，一律标「媒体口径，未经核实」
3. 机构投资动作公开滞后 1-3 个月是常态
4. 司法信息上网有延迟，部分案件不公开

## 快速上手

### Claude / WorkBuddy
把 `news-radar/` 放入 `~/.claude/skills/` 或 `~/.workbuddy/skills/`，重启客户端。

### OpenClaw / Hermes
放入 `skills/` 目录，通过 `skill_view` 加载 SKILL.md。

### SkillHub
`zip -r news-radar.zip news-radar/` 后上传。

### 去重工具单独使用
```bash
python scripts/dedup.py items.yaml --report   # 看合并了哪些
python scripts/dedup.py items.yaml            # 输出去重后 YAML
```
需要 `pyyaml`。

## 何时触发

> 舆情、舆情监控、新闻抓取、行业动态、赛道动态、融资事件、机构动作、
> 投资动作、负面信号、风险预警、盯项目、盯赛道、最近有什么动静……

## 目录结构（16 件 · 三层架构）

```
news-radar/
├── SKILL.md                        # 主文档
├── README.md                       # GitHub 门面
├── CHANGELOG.md                    # 版本日志
├── GLOSSARY.md                     # 信号类术语表
├── LICENSE                         # MIT
├── assets/
│   ├── design-tokens.css           # 视觉令牌（涨红跌绿）
│   ├── page-shells/
│   │   └── digest-shell.md         # 早报 HTML 骨架
│   └── templates/
│       ├── news-item.yaml          # 单条目标准结构
│       ├── daily-digest.md         # 早报模板（≤15 条）
│       └── deep-scan.md            # 单标的深扫模板
├── scripts/
│   └── dedup.py                    # 三层去重工具
└── references/
    ├── 01-target-resolution.md     # 关注对象解析
    ├── 02-retrieval.md             # 检索策略
    ├── 03-dedup.md                 # 去重规则
    ├── 04-writeback.md             # 写回底档
    └── case-studies/
        └── case-template.md        # 案例模板
```

## 在 VC-Desk 矩阵中的位置

```
L3 编排层    vc-desk
L2 业务层    deal-sourcing · deal-execution · portfolio-watch · desk-ops
L1 工具层    news-radar ←── 你在这里 ── fin-forensics
L0 契约层    vc-deal-schema（deal.yaml 底档卡）
```

被 `desk-ops`（早报）、`deal-sourcing`（赛道扫描、机构对标）、
`portfolio-watch`（投后监控）三个 skill 调用。

## 边界

- ❌ 不写报告、不下投资判断、不做定性指控
- ❌ 不自建爬虫、不接付费数据源（v1）
- ❌ 不做情绪打分（只三档，不给分值）
- ❌ 不自行写入 `risk_flags`（风险判定属 portfolio-watch）

## 许可证

MIT License · © 2026 OPC-Studio

---

*OPC-Studio 出品 · VC-Desk 投研矩阵 · 工具层*
