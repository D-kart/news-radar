---
name: news-radar
description: 舆情雷达 —— 一级市场投研的信号抓取工具。给定关注对象（公司名 / 赛道关键词 / 投资机构名），返回去重后的结构化新闻条目（日期 / 标题 / 链接 / 信号分类 / 情绪倾向），供上层 skill 消费。适用场景：行业动态早报、赛道趋势捕捉、头部机构投资动作扫描、已投项目风险舆情监控、融资事件检索、被投企业负面信号预警。本 skill 只做抓取与结构化，不写报告、不下投资判断。触发词：舆情、舆情监控、新闻抓取、行业动态、赛道动态、融资事件、机构动作、投资动作、负面信号、风险预警、news radar、舆情雷达、盯项目、盯赛道、有什么新闻、最近动态、公开信号。
description_zh: 舆情雷达 · 投研信号抓取
description_en: News radar for VC signal capture
license: MIT
compatibility: 纯 Markdown 技能 + 可选 Python 脚本；兼容 Claude Skills / WorkBuddy / OpenClaw / Hermes / SkillHub。
metadata:
  chinese-name: 舆情雷达.skill
  author: OPC-Studio
  version: 1.0.0
  category: finance-investment
  layer: L1-tool
  target-platforms:
    - claude-skills
    - workbuddy
    - openclaw
    - hermes
    - skillhub
  mcp-server: none
  tags:
    - news-monitoring
    - venture-capital
    - signal-detection
    - portfolio-monitoring
spec: agentskills.io/v1
---

# 舆情雷达.skill · news-radar

> 投研台的耳朵。只负责听清外面在说什么，不负责判断该怎么办。

---

## 1. 我是什么

我是 **VC-Desk 工具层（L1）**的一个单一职责组件：

**输入**关注对象 → **输出**结构化信号条目。

我被三个上层 skill 反复调用：

| 调用方 | 用我做什么 | 关注对象是 |
|---|---|---|
| `desk-ops` | 行业动态早报 | 关注赛道 + 已投/在跟项目 |
| `deal-sourcing` | 趋势捕捉、机构对标 | 赛道关键词 + 头部机构名 |
| `portfolio-watch` | 投后风险舆情 | 已投项目公司名 |

**同一个抓取动作，三种关注对象。** 这就是我被抽成独立工具的原因。

---

## 2. 边界（先说不做什么）

- ❌ **不写报告**：我输出条目数组，报告由调用方组织
- ❌ **不下投资判断**：不说"值得看""建议 pass"
- ❌ **不做定性指控**：不说"该公司造假""必然暴雷"
- ❌ **不自建爬虫**：用 Agent 宿主的检索能力，不写爬虫代码
- ❌ **不接付费数据源**：v1 只用公开检索
- ❌ **不做情绪打分**：情绪只三档（positive / neutral / negative），不给分值

**我的价值在于：把散乱的检索结果压成干净、去重、可归档的结构。**

---

## 3. 输入契约

| 字段 | 必填 | 说明 |
|---|---|---|
| `targets` | ✅ | 关注对象数组，每项含 `type` 与 `value` |
| `window` | ✅ | 时间窗，如 `24h` / `7d` / `30d` / `6m` |
| `mode` | 推荐 | `daily`（早报，宽而浅）/ `deep`（单标的，窄而深）|
| `exclude` | 推荐 | 排除词数组，降噪关键 |
| `max_items` | 推荐 | 上限条数，默认 15 |

`targets[].type` 三种：

```yaml
targets:
  - type: company        # 具体公司，用于投后监控
    value: 深圳爱莫科技
    aliases: [AiMall, 爱莫科技]      # 别名很重要，中文公司名写法常不统一
  - type: sector         # 赛道关键词
    value: 具身智能
    keywords: [人形机器人, 灵巧手, VLA]
    exclude: [扫地机器人, 教育机器人]
  - type: institution    # 投资机构
    value: 红杉中国
```

> **别名字段不可省**。中国公司常有"工商全称 / 品牌名 / 英文名 / 简称"四套叫法，
> 漏了别名会直接漏掉信号。

---

## 4. 输出契约

### 4.1 标准条目结构

```yaml
- date: 2026-08-13              # 事件日期，非检索日期
  title: 完成 A 轮融资，投资方为某某资本
  url: https://...
  source: 36氪                   # 媒体名
  target: 深圳爱莫科技            # 命中的关注对象
  signal_class: funding          # 见 4.2 信号分类
  sentiment: positive            # positive / neutral / negative
  confidence: high               # high / mid / low，见 4.3
  note: ~                        # 需要提示调用方的限定语
```

### 4.2 信号分类（signal_class）

与 `portfolio-watch` 的七类风险信号对齐，方便直接消费：

| class | 含义 | 典型内容 |
|---|---|---|
| `judicial` | 司法与行政 | 涉诉、被执行、股权冻结、行政处罚、经营异常 |
| `equity` | 股权与融资 | 融资、股权出质、股东退出、老股转让 |
| `personnel` | 人员 | 高管变更、大规模招聘或裁员、社保人数变动 |
| `business` | 业务 | 产品发布、客户签约、产品下架、备案注销 |
| `financial` | 财务 | 业绩披露、亏损、审计意见 |
| `sentiment` | 舆情 | 负面报道、创始人争议、投诉集中 |
| `policy` | 政策与行业 | 监管变化、补贴调整、上下游价格剧变 |
| `other` | 其他 | 不属于以上七类 |

### 4.3 置信度（confidence）

| 级别 | 判定 |
|---|---|
| `high` | 官方公告、监管平台、公司官方渠道、权威财经媒体署名报道 |
| `mid` | 主流媒体转载、行业垂媒、券商研报引用 |
| `low` | 自媒体、未署名、传闻性表述（"据悉""或将"）|

**`low` 的条目必须保留但标明**，不许因为拿不准就丢掉——投后监控中传闻常常先于事实。

---

## 5. 工作流（4 步）

### Step 1 · 解析关注对象

- 读 `config/watchlist.yaml`（若在 VC-Desk 环境）或用户直接给定
- 展开别名与关键词，组装检索式
- 应用 `exclude` 排除词

细则见 `references/01-target-resolution.md`。

### Step 2 · 检索

- 用宿主的 web 检索能力，**每个 target 独立检索**，不要合并成一个大查询
- 时间窗按 `window` 限定
- 中文优先，公司有英文名时补一次英文检索

细则见 `references/02-retrieval.md`。

### Step 3 · 去重与结构化

**去重是本 skill 最核心的工程价值**：中国财经媒体转载率极高，
同一事件常有 5-20 条几乎相同的报道。

去重三层：
1. **URL 去重**：同链接直接去
2. **标题相似去重**：标题高度相似（去掉媒体名后主干一致）视为同一事件
3. **事件去重**：同一 target + 同一日期 ± 2 天 + 同一 signal_class，保留 confidence 最高的一条

细则见 `references/03-dedup.md`。

### Step 4 · 分类与输出

- 打 `signal_class`、`sentiment`、`confidence`
- 按 `mode` 裁剪条数（daily 默认 ≤15，deep 默认 ≤30）
- 排序：负面优先 → 置信度高优先 → 日期新优先
- 若在 VC-Desk 环境且命中 company 类 target，**追加写入** `deals/<slug>/deal.yaml` 的 `news_log`

写回规则见 `references/04-writeback.md`。

---

## 6. 硬性规则

1. **事件日期 ≠ 检索日期**。抓不到事件日期时标 `date: ~` 并在 note 说明，不许用今天填充。
2. **负面信号不软化**。标题原文保留，不改写成中性表述。
3. **不做定性指控**。转述媒体表述时保留"媒体报道称""公司公告称"的归属。
4. **金额标注口径**。融资金额多为媒体口径，`note` 里标 `媒体口径，未经核实`。
5. **币种严格区分** CNY / HKD / USD。
6. **`low` 置信度条目必须保留**并标明，不许静默丢弃。
7. **无事可报就返回空数组**，不许为了凑数放低相关度的条目。
8. **不输出情绪分值**，只三档。

---

## 7. 资产目录

```
news-radar/
├── SKILL.md                        ← 本文件
├── README.md                       ← GitHub 门面
├── CHANGELOG.md                    ← 版本日志
├── GLOSSARY.md                     ← 信号类术语表
├── LICENSE                         ← MIT
├── assets/
│   ├── design-tokens.css           ← 输出 HTML 时的视觉令牌
│   ├── page-shells/
│   │   └── digest-shell.md         ← 早报骨架壳
│   └── templates/
│       ├── news-item.yaml          ← 单条目标准结构
│       ├── daily-digest.md         ← 早报模板
│       └── deep-scan.md            ← 单标的深扫模板
├── scripts/
│   └── dedup.py                    ← 标题相似去重工具
└── references/
    ├── 01-target-resolution.md     ← 关注对象解析
    ├── 02-retrieval.md             ← 检索策略
    ├── 03-dedup.md                 ← 去重规则
    ├── 04-writeback.md             ← 写回 deal.yaml
    └── case-studies/
        └── case-template.md        ← 案例模板
```

---

## 8. 与 VC-Desk 其他组件的关系

| 组件 | 关系 |
|---|---|
| `vc-deal-schema`（底档） | 我写 `news_log`，读 `config/watchlist.yaml` |
| `desk-ops` | 调我做早报 |
| `deal-sourcing` | 调我做赛道扫描与机构对标 |
| `portfolio-watch` | 调我做投后监控 |
| `fin-forensics` | 平级工具，互不调用 |

---

## 9. 触发示例

- "帮我看下具身智能这周有什么动静" → sector 模式，window 7d
- "AiMall 最近有什么新闻" → company 模式，deep
- "红杉最近投了什么" → institution 模式
- "今天有什么值得看的" → daily 模式，读 watchlist 全量

---

*OPC-Studio · VC-Desk 工具层 · v1.0.0*
