# 04 · 写回底档（Writeback）

> **何时加载我**：Step 4 末尾，且运行在 VC-Desk 环境（存在 `deals/` 目录）时。

---

## 1. 什么情况才写回

**只有 `type: company` 的 target 且能对应到在库项目时才写回。**

| target 类型 | 是否写回 |
|---|---|
| `company` 且 `deals/<slug>/` 存在 | ✅ 写入该项目的 `news_log` |
| `company` 但不在库 | ❌ 不写。提示用户是否要建档（走 deal-sourcing）|
| `sector` | ❌ 不写。赛道信号属于报告内容，不属于某个项目 |
| `institution` | ❌ 不写 |

---

## 2. 写回规则（追加型字段的铁律）

`news_log` 是**追加型字段**，规则来自 VC-Desk L0 数据契约：

1. **只许 append，绝不覆盖**。读出原数组，追加新条目，写回全量。
2. **写入前先去重**：新条目的 `url` 或（`date` + 标题主干）若已存在于
   `news_log`，跳过。
3. **按日期倒序排列**，最新的在最前。
4. **同时更新 `updated_at`** 为今天。这是 desk-ops 看板算"停滞天数"的依据，
   漏更新会导致项目被误判为停滞。

---

## 3. 写入 news_log 的字段（精简版）

底档卡里不需要存全部字段，只存关键的：

```yaml
news_log:
  - date: 2026-08-13
    title: 完成 A 轮融资，投资方为某某资本
    url: https://...
    signal_class: equity
    sentiment: positive
    confidence: high
```

`source`、`target`、`note` 不写入底档（避免卡片膨胀），但要在本次输出的报告里保留。

---

## 4. 负面信号的额外动作

若命中条目满足以下任一条件，**除写 news_log 外还要提示调用方**：

| 条件 | 提示内容 |
|---|---|
| `sentiment: negative` 且 `confidence: high` | 建议触发 `portfolio-watch` 单项目风险体检 |
| `signal_class: judicial` | 同上，且建议核实是否影响交易 |
| `signal_class: equity` 且涉及股权出质 / 股东退出 | 同上 |

**注意**：news-radar **不自己写 `risk_flags`**。
风险判定是 `portfolio-watch` 的职责，我只提示。这是层级边界。

---

## 5. 写回的技术方式

**必须通过 VC-Desk 的 `deal.py` 或等效的 yaml 读写，不许手工拼字符串。**

```bash
PY=/Users/zhangrenzheng/.workbuddy/binaries/python/envs/default/bin/python
```

**YAML 写入的已知坑**（来自 vc-deal-onboarding 的经验）：

- 在 block sequence（`- item` 列表）后面直接接 `  key: value` 会导致
  `ParserError: expected <block end>, but found '?'`
- 写完必须跑 `yaml.safe_load` 校验，不许靠肉眼
- 未获取到的字段写 `~`，绝不写 0 或空字符串

---

## 6. 写回后的校验

```bash
cd <VC-Desk 根目录>
$PY -c "
import yaml
d = yaml.safe_load(open('deals/<slug>/deal.yaml', encoding='utf-8'))
print('news_log 条数:', len(d.get('news_log') or []))
print('updated_at:', d.get('updated_at'))
"
```

---

## 7. 自检清单

- [ ] 只对 company 类且在库的 target 写回
- [ ] news_log 是 append 而非覆盖
- [ ] 写入前做了去重（url 或 date+标题）
- [ ] 按日期倒序
- [ ] `updated_at` 已同步更新为今天
- [ ] 未自行写入 `risk_flags`（那是 portfolio-watch 的职责）
- [ ] 高置信负面信号已提示调用方触发风险体检
- [ ] 写回后跑了 `yaml.safe_load` 校验
- [ ] 未获取的字段为 `~` 而非 0
