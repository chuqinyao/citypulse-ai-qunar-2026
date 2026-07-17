# 热城先知 CityPulse AI

> 在热搜前 7-30 天融合多源弱信号，发现下一座具备真实旅游转化与承载能力的潜力小城。

[![CI](https://github.com/chuqinyao/citypulse-ai-qunar-2026/actions/workflows/ci.yml/badge.svg)](https://github.com/chuqinyao/citypulse-ai-qunar-2026/actions/workflows/ci.yml)

**演示声明：当前结果用于产品和模型能力演示，不构成真实商业预测。仓库数据均为结构化演示数据，`is_synthetic=true`。**

## 1. 项目简介

CityPulse AI 是面向去哪儿目的地运营、供给拓展和风险团队的早期决策系统。它不让大模型直接生成城市名单，而是用多源时间序列、变点/异常检测、概率模型和可解释指数回答四个问题：哪座城市可能升温、多久后升温、为什么、去哪儿现在可以做什么。

## 2. 企业命题

- 赛事：2026 AI先锋未来人才大赛 · AI for Future Talent
- 企业：去哪儿
- 赛区：北部赛区（北京）
- 命题：继淄博、天水、哈尔滨之后——你会如何用 AI 抢在热搜之前，预测出下一座爆火的小城？

## 3. 一句话方案

把“目的地发现—需求预测—供给准备—营销承接—风险监控”连成闭环，让热搜从起点变成被提前预测的滞后信号。

## 4. 痛点分析

| 业务问题 | 常见误区 | CityPulse AI 的处理 |
|---|---|---|
| 早期弱信号 | 只看绝对热度 | 看增长、加速度、变点和跨源一致性 |
| 旅游转化 | 把娱乐话题当需求 | 单独识别攻略、票务、住宿等意图 |
| 小城承载 | 预测对了却引发涨价和拥堵 | 交通、住宿、价格与投诉进入指数和护栏 |
| 热门惯性 | 常年热门城市霸榜 | 新颖度校正与候选池分层 |
| 业务解释 | 黑盒概率无法行动 | 特征贡献、证据链和三级行动建议 |
| 效果验证 | 用爆火后数据“回测” | 固定截止日，严格禁止未来数据泄漏 |

## 5. 产品截图

![CityPulse AI 首页与今日候选](docs/screenshots/dashboard-overview.png)

![城市趋势与八维指数](docs/screenshots/city-detail.png)

## 6. 系统架构

```mermaid
flowchart LR
  A[候选城市库] --> B[多源信号适配器]
  B --> C[时间对齐 / 质量校验]
  C --> D[滚动窗口特征]
  D --> E[变点与异常检测]
  D --> F[7/14/30 日概率模型]
  E --> G[CityPulse 指数]
  F --> G
  G --> H[贡献解释与置信度]
  H --> I[业务行动引擎]
  H --> J[风险护栏]
  I --> K[FastAPI]
  J --> K
  K --> L[React + ECharts Dashboard]
```

## 7. 数据流程

```mermaid
sequenceDiagram
  participant S as 公开/授权数据源
  participant Q as 数据质量层
  participant F as 特征仓
  participant M as 数值模型
  participant B as 业务人员
  S->>Q: 城市日级聚合信号
  Q->>Q: event_time <= as_of_date
  Q->>F: 仅写入截止日前数据
  F->>M: 窗口增长、变点、承载、风险
  M->>B: 排名、概率、解释、行动与护栏
  B->>M: 人工核验与结果复盘
```

演示版不访问任何受限站点，不含去哪儿内部订单。生产接入方向见 [数据源策略](docs/data-sources.md)。

## 8. 核心算法

1. 7/14/28 日滚动窗口增长率与增长加速度；
2. 内容、搜索、旅游意图跨源同向比例；
3. 基于历史中位数与 MAD 的鲁棒变点分；
4. Isolation Forest 异常强度；
5. HistGradientBoosting 未来 30 日概率与透明逻辑先验融合；
6. 数据完整率、跨源一致性与窗口稳定性构成置信度；
7. 等价特征贡献解释，生产版可替换为 Tree SHAP。

大语言模型只规划为公开事件抽取、标签归类和摘要工具，不参与核心概率计算。

## 9. CityPulse 城市爆火指数

| 维度 | 权重 |
|---|---:|
| 早期关注 | 16% |
| 传播加速度 | 15% |
| 旅游转化意图 | 18% |
| 独特内容资产 | 10% |
| 交通住宿承载 | 16% |
| 事件触发 | 10% |
| 用户口碑 | 10% |
| 新颖度校正 | 5% |

```text
CityPulse = clamp(Σ(维度分 × 权重) - 风险扣分, 0, 100)
```

住宿价格、投诉和承载不足最多扣 20 分。完整逻辑见 [方法论](docs/methodology.md)。

## 10. 历史回测方法

淄博、哈尔滨、天水案例先固定预测截止日，再只使用截止日及之前的模拟信号。特征填补、标准化和训练按日期前后切分，不随机打散。

指标包括 Hit Rate@K、Precision@K、Recall@K、NDCG@K、AUC/F1、Brier/ECE、平均提前量和误报率。详细防泄漏清单见 [回测设计](docs/backtesting.md)。

## 11. 演示结果

以下均为**可复现模拟结果**：

- 城市日序列：12 城 × 180 日，共 2,160 行；
- 时间切分模型验证：AUC 0.967；
- 三案例模拟回测：Hit Rate@3 100%、NDCG@3 100%、平均提前 16 天、误报率@3 22.2%、Brier 0.133；
- 结果只证明工程与评估链路可运行，不能替代真实数据验证。

## 12. 去哪儿业务价值

- **目的地运营**：从 100+ 城人工浏览转为 Top K 证据化研判；
- **供给团队**：提前核实酒店、交通、门票和商户承载；
- **内容团队**：在需求上升而非热搜爆发后建设搜索承接页；
- **风险团队**：在集中投放前拦截涨价、拥堵与负面口碑。

试点目标（不是已取得效果）：平均提前 ≥14 天、Hit Rate@10 ≥60%、人工研判耗时降低 50%、高风险动作拦截率 ≥80%。

## 13. 快速启动

### macOS / Linux

```bash
./scripts/dev.sh
```

### Windows PowerShell

```powershell
.\scripts\dev.ps1
```

浏览器打开 `http://localhost:5173`。首次启动会安装依赖并在缺少数据时自动生成演示数据。

### 分开启动

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
cd frontend && npm install && cd ..
.venv/bin/python scripts/generate_demo_data.py
.venv/bin/python scripts/run_backtest.py
cd backend && ../.venv/bin/uvicorn app.main:app --reload --port 8000
# 另开终端
cd frontend && npm run dev
```

## 14. Docker 启动

```bash
docker compose up --build
```

本项目已提供 Dockerfile、健康检查和反向代理配置。当前开发机未安装 Docker，因此容器命令未在本机执行；Python、API、测试和前端构建已实际验证。

## 15. API 说明

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health` | 健康与 DEMO_MODE |
| GET | `/api/meta` | 数据时间、演示标识、免责声明 |
| GET | `/api/cities` | 城市排名摘要 |
| GET | `/api/cities/{city_id}` | 趋势、维度、解释、动作与风险 |
| GET | `/api/compare?ids=yanji&ids=rongcheng` | 1-4 城对比 |
| GET | `/api/backtest` | 模拟回测案例和指标 |

启动后可访问 `http://localhost:8000/docs` 查看 OpenAPI 文档。

## 16. 数据来源

研究证据来自文化和旅游部、中国旅游研究院、地方文旅部门、去哪儿公开产品页、同行评审论文、scikit-learn 与 SHAP 官方文档。真实标题、机构、链接和访问日期见 [公开资料清单](docs/references.md)。

## 17. 数据合规声明

- 不绕过登录、验证码、付费墙、访问控制或反爬机制；
- 不收集个人身份、精确轨迹、账号或原始用户文本；
- 不包含、不伪造去哪儿内部订单；
- 演示数据全部 `is_synthetic=true`；
- 生产接入必须获得授权，采用城市/日级聚合与最小权限；
- 高分只触发人工验证，不自动投放预算、调整价格或处罚商户。

详见 [伦理、合规与风险控制](docs/ethics-and-compliance.md) 和 [模型卡](docs/model-card.md)。

## 18. 已知限制

1. 演示数据无法证明真实预测能力；
2. 当前候选池只有 12 城，用于产品和模型链路展示；
3. 未接入经授权的真实搜索、预订、余票和酒店库存；
4. 概率尚未在真实标签上校准；
5. 极端天气、政策与突发舆情需要专门事件通道；
6. 前端 ECharts 主包较大，后续可按图表拆分加载。

## 19. 后续真实落地计划

- 第 1-2 周：与去哪儿确认标签、数据口径、城市池和风险红线；
- 第 3-4 周：接入授权聚合信号并完成质量监控；
- 第 5-7 周：滚动回测、概率校准、误报分层与人工标注；
- 第 8-10 周：目的地运营小范围影子测试；
- 第 11-12 周：复盘提前量、Hit Rate、决策时长和风险拦截，决定推广。

## 20. 团队成员

- 参赛者：待在报名资料中补全姓名、学校/机构与分工；
- 建议分工：数据科学 / 旅游策略 / 产品与全栈（1-3 人均可覆盖）。

仓库不保存手机号、身份证号等报名身份信息。

## 21. 赛事材料

- [开题报告 Part 1](submission/part1.txt)
- [开题报告 Part 2](submission/part2.txt)
- [执行摘要](submission/executive-summary.md)
- [前置研究报告](submission/research-report.md)
- [3 分钟演示稿](submission/demo-script.md)
- [补充材料 PDF](submission/CityPulse_AI_开题补充材料.pdf)

## 22. 开源许可证

代码以 [MIT License](LICENSE) 开源。公开数据和第三方资料仍遵循各自许可与引用要求。

