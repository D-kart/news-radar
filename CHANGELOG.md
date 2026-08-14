# Changelog

本 skill 遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/) 与
[Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 规范。

---

## [1.0.0] - 2026-08-15

首个公开版本。VC-Desk 投研矩阵工具层（L1）第一个组件。

### Added

- **三类关注对象解析**（`references/01-target-resolution.md`）
  - company：展开工商全称 / 常用简称 / 品牌名 / **曾用名** 四种写法
  - sector：以 `exclude` 排除词降噪为核心，keywords 逐个独立检索
  - institution：中英文与新旧品牌名展开 + 投资动作限定词
- **检索策略**（`references/02-retrieval.md`）
  - 分次检索而非长 OR 合并查询
  - deep 模式五轮换角度：常规 / 负面定向 / 融资 / 创始人 / 产品客户
  - 三层信息源可信度映射（官方与权威署名 high、主流转载 mid、自媒体与传闻 low）
  - 检索停止条件，避免无限检索
- **三层去重**（`references/03-dedup.md` + `scripts/dedup.py`）
  - URL 去重（剥离 query 参数、移动版归一）
  - 标题相似去重（去媒体名 / 修饰词 / 标点后计算相似度，阈值 0.75）
  - 事件去重（同标的 + 日期 ±2 天 + 同分类）
  - `judicial` 类不做事件去重（同期多起独立诉讼各有意义）
- **写回底档**（`references/04-writeback.md`）
  - 仅对在库 company 类 target 写入 `news_log`，只 append 不覆盖
  - 同步更新 `updated_at`（下游看板据此算停滞天数）
- **七类信号分类**，与 portfolio-watch 的风险信号体系对齐，可直接消费
- **三档情绪 + 三级置信度**，均不输出数值分数
- 输出模板三份：`daily-digest.md`（早报 ≤15 条）、`deep-scan.md`（单标的深扫）、
  `news-item.yaml`（条目契约）
- `assets/design-tokens.css`：视觉令牌，含涨红跌绿语义色与七类信号标签底色

### Rationale

**为什么把抓取抽成独立工具**：一级市场投研里"每天看行业动态""捕捉赛道趋势 /
扫机构动作""盯已投项目"三个高频动作，本质是同一个抓取行为，只是关注对象不同。
分散实现会得到三套互不兼容的抓取逻辑，改一处要改三遍。

**为什么去重是核心价值**：中国财经媒体转载率极高，一次真实事件通常产生
1 条首发 + 5-15 条转载 + 2-5 条二次解读。不去重的话，一份 15 条上限的早报
会被同一件事占满。

**为什么强调「没查到 ≠ 没有」**：这是本 skill 最重要的一条硬规则。
深扫报告的"未发现负面信号"必须配盲区说明，因为下游 `portfolio-watch`
会据此判断能否给出"平稳"结论。混淆"没查到"与"没有"在投后监控中会害人。

**为什么保留 low 置信度条目**：投后监控场景下，传闻常先于事实出现。
静默丢弃"据悉""或将"类报道会漏掉最早的预警信号，因此保留但显式降级标注。

**为什么负面优先排序**：投研台时间成本高。融资喜讯晚看一天没有损失，
诉讼或股权冻结晚看一天可能错过处理窗口。

### Known limitations

v1 刻意收窄的范围，均已在 SKILL.md 与 README 中声明：

- 不自建爬虫，依赖 Agent 宿主的公开检索能力
- 不接付费数据源（IT桔子 / 投中 / 企查查 / 天眼查 API）
- 不做情绪分值化，只三档定性
- 不自行写入 `risk_flags`（层级边界，风险判定属 portfolio-watch）
