# 易涨EasyUp × OpenClaw 量化工作流深度研究报告

> **研究日期**: 2026-04-05
> **研究对象**: 抖音博主「易涨EasyUp🦞」(10万粉丝，开源) + OpenClaw AI Agent框架
> **研究目的**: 深度学习成熟量化工作流架构，提取可复用到 QuantBrain/AlphaForge 的技术方案

---

## 一、博主概览

### 易涨EasyUp 🦞
| 属性 | 详情 |
|------|------|
| **平台** | 抖音 |
| **粉丝** | 10万+ |
| **获赞** | 7276+ |
| **标签** | #openclaw #量化 #aiagent #每天跟我涨知识 #开源 |
| **定位** | 开源量化AI Agent实践者、OpenClaw中文推广者 |

### 核心视频作品（已确认）

| 标题 | 发布时间 | 获赞 | 关键词 |
|------|---------|------|--------|
| EasyUp：AGENT 数据层揭秘 | 2026-03-16 | - | #openclaw #量化编程 |
| EasyUp SKILL分享之东财篇 | 2026-03-14 | 2144 | #openclaw #skills |
| EasyUp：免费数据源解析 | 2026-03-23 | 4954 | #openclaw #量化 #aiagent |
| EasyUp：23 Days v1.0.0 RELEASED！ | 2026-03-22 | 4663 | #openclaw #ai #agent #量化交易 |
| EASYUP - AI交易搭档Day1 | 2026-03 | - | 竞价快报、盘中快照、收盘复盘、飞书推送 |
| EasyUP：板块联动量化 AI Agent开发实录 | 2026-03-30 | 11 | #openclaw #量化交易策略 #行情分析系统 |

---

## 二、核心技术栈全景图

```
┌─────────────────────────────────────────────────────────────────────┐
│                    OpenClaw 量化工作流完整架构                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐         │
│   │  大模型层     │───▶│ Agent调度层  │───▶│  交易执行层  │         │
│   │              │    │ (OpenClaw)   │    │ (QMT-MCP)    │         │
│   │ 阿里云百炼    │    │              │    │              │         │
│   │ Qwen-7B      │    │ 任务拆解      │    │ 下单/查询     │         │
│   │ 或兼容API    │    │ 工具调用      │    │ 持仓管理      │         │
│   └──────────────┘    └──────┬───────┘    └──────────────┘         │
│                              │                                     │
│                    ┌─────────▼─────────┐                           │
│                    │   数据层 (Skill)   │                           │
│                    ├───────────────────┤                           │
│                    │ akshare-data Skill │ ◀── 98个标准化接口        │
│                    │ tushare-data Skill │                           │
│                    │ qveris-data Skill  │ ◀── 免费A股数据           │
│                    │ eastmoney Skill    │ ◀── 东方财富             │
│                    └─────────┬─────────┘                           │
│                              │                                     │
│         ┌────────────────────┼────────────────────┐               │
│         ▼                    ▼                     ▼               │
│  ┌────────────┐     ┌────────────┐       ┌────────────┐          │
│  │  AKShare   │     │  Tushare   │       │ BaoStock   │          │
│  │ (主数据源)  │     │ (备选)     │       │ (备选)     │          │
│  │ 免费/无Token│     │ 需Token    │       │ 免费/稳定  │          │
│  └────────────┘     └────────────┘       └────────────┘          │
│                                                                     │
│   ┌──────────────────────────────────────────────────────────┐     │
│   │              量化分析引擎（三件套）                        │     │
│   ├──────────────────────────────────────────────────────────┤     │
│   │  数据源 → Qlib(加工厂) → RD-Agent(智能质检员)            │     │
│   │                                                          │     │
│   │  • 微软Qlib: AI量化投资平台                               │     │
│   │    - 数据加载/特征工程/模型训练/回测一体化                 │     │
│   │    - 内置LightGBM/XGBoost/LSTM等模型                      │     │
│   │                                                          │     │
│   │  • RD-Agent: AI因子挖掘                                   │     │
│   │    - 自动因子表达式生成                                    │     │
│   │    - 因子组合优化                                         │     │
│   │    - 实测年化59%收益率（回测）                             │     │
│   └──────────────────────────────────────────────────────────┘     │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 三、数据层深度解析

### 3.1 数据源优先级（从易涨内容推断）

| 优先级 | 数据源 | 特点 | 费用 | 适用场景 |
|--------|--------|------|------|----------|
| ⭐⭐⭐ | **AKShare** | 多源聚合(新浪/腾讯/东财)，98+接口 | 免费 | 主力数据源 |
| ⭐⭐⭐ | **东方财富** | 实时行情、涨停板、资金流 | 免费 | 实时监控 |
| ⭐⭐ | **Tushare Pro** | 数据规范、结构化好 | 免费积分制 | 量化研究 |
| ⭐⭐ | **BaoStock** | A股日线稳定 | 免费 | 历史回测 |
| ⭐ | **长桥SDK** | 港股/美股 | 需注册 | 跨市场 |
| ⭐ | **QVeris** | A股免费接口 | 免费 | 备选 |

### 3.2 akshare-data Skill 架构

```python
# OpenClaw 的 akshare-data Skill 核心结构

class AkShareDataSkill:
    """封装98个AKShare标准接口为AI可调用的Skill"""
    
    # ===== 行情数据 (核心) =====
    - stock_zh_a_spot_em()        # A股实时行情
    - stock_zh_a_hist()           # A股历史K线
    - index_zh_a_hist()           # 指数历史K线
    - stock_board_industry_name() # 行业板块
    
    # ===== 财务数据 =====
    - financial_analysis_indicator()  # 财务指标
    - stock_profit_sheet()            # 利润表
    
    # ===== 资金流向 =====
    - stock_individual_fund_flow()    # 个股资金流向
    - stock_fund_flow_rank()          # 资金流向排名
    
    # ===== 特色数据 =====
    - stock_zt_pool_em()          # 涨停板池
    - stock_zt_pool_dtgc_em()     # 涨停板打开/跌停
```

### 3.3 博主的数据哲学（评论区提炼）

> **"好几个和在一起用、一个不行"**
> 
> —— 易涨EasyUp 在评论区的回复

**核心理念**: 
- ❌ 不依赖单一数据源
- ✅ 多源聚合 + 自动降级
- ✅ 免费优先 + 付费兜底
- ✅ 稳定性 > 实时性（对于回测场景）

---

## 四、"开源三件套"详解

### 4.1 组件关系图

```
┌──────────┐     ┌──────────┐     ┌───────────┐
│  数据源   │ ──▶ │   Qlib   │ ──▶ │ RD-Agent  │
│          │     │          │     │           │
│ AKShare  │     │ 加工厂    │     │ 智能质检员 │
│ Tushare  │     │ 特征工程  │     │ 因子挖掘   │
│ BaoStock │     │ 模型训练  │     │ 策略生成   │
└──────────┘     │ 回测引擎  │     │ 效果评估   │
                 └──────────┘     └───────────┘
                 
                 "原材料"        "加工"         "智能质检"
```

### 4.2 Qlib（微软开源AI量化平台）

| 维度 | 详情 |
|------|------|
| **GitHub** | microsoft/qlib (15k+ stars) |
| **定位** | AI-oriented Quantitative Investment Platform |
| **核心能力** | 数据加载→特征工程→模型训练→回测一体化 |
| **内置模型** | LightGBM, XGBoost, LSTM, Transformer, TabNet |
| **数据格式** | 自研二进制格式（高效） |
| **支持市场** | A股, 美股, 港股 |

### 4.3 RD-Agent（AI因子挖掘工具）

| 维度 | 详情 |
|------|------|
| **定位** | 基于LLM的自动化因子挖掘Agent |
| **核心功能** | 自动生成因子表达式、因子组合、效果评估 |
| **工作方式** | 结合大语言模型的推理能力探索因子空间 |
| **实测效果** | 回测年化59%（需谨慎看待，过拟合风险） |

---

## 五、OpenClaw 技术架构

### 5.1 项目概况（GitHub: github.com/openclaw）

| 仓库 | Stars | 功能 |
|------|-------|------|
| **openclaw** (主项目) | **69.7k** | 个人开源AI助手框架 (TypeScript) |
| **clawhub** | 1.2k | 技能目录/Skill Market |
| **skills** | 1.1k | 所有技能版本存档 |
| **lobster** | 240 | 原生工作流Shell引擎 |
| **acpx** | 180 | ACP协议CLI客户端 |

### 5.2 MCP协议集成

```
用户指令
    │
    ▼
┌─────────────┐
│  OpenClaw   │ ← 大模型认知层 (qwen-7b-chat等)
│  (大脑)     │
└──────┬──────┘
       │ MCP协议 (Model Context Protocol)
       ▼
┌─────────────┐     ┌─────────────┐
│  akshare-   │     │  QMT-MCP    │
│  data Skill │     │ (交易执行)  │
│  (数据获取) │     │ (下单/查询) │
└─────────────┘     └─────────────┘
```

### 5.3 部署方案

| 环境 | 方案 | 成本 |
|------|------|------|
| **阿里云ECS** | 预装镜像, 放行18789端口 | ~50元/月 |
| **Windows 11** | PowerShell + npm install -g openclaw | 免费 |
| **macOS/Linux** | Homebrew/apt + npm | 免费 |
| **Docker** | 容器化部署 | 免费 |

---

## 六、易涨EasyUp 工作流特点总结

### 🔑 为什么他能成功搭建成熟工作流？

#### 1. **站在巨人肩膀上**
- 不是从零造轮子，而是基于 **OpenClaw** (69.7k stars) 成熟框架
- 使用微软 **Qlib** 量化平台（工业级）
- 利用 **RD-Agent** AI因子挖掘

#### 2. **数据源策略精明**
```
多源聚合 → 自动降级 → 免费优先 → 组合使用
AKShare(主力) + 东财(实时) + Tushare(规范) + BaoStock(稳定)
```

#### 3. **Skill化封装**
- 将每个数据源/工具封装成 **OpenClaw Skill**
- Agent 通过自然语言调用，无需写代码
- 98个标准化接口开箱即用

#### 4. **全流程自动化**
```
数据采集 → 因子挖掘(Qlib+RD-Agent) → 策略生成 → 回测验证 → 
实盘执行(QMT-MCP) → 风控监控 → 飞书通知
```

#### 5. **开源社区驱动**
- 所有方案都是开源的
- 社区贡献者持续维护
- 文档和教程丰富

---

## 七、与 QuantBrain/AlphaForge 的对标分析

| 维度 | EasyUp/OpenClaw 方案 | 我们的 QuantBrain/AlphaForge |
|------|---------------------|------------------------------|
| **AI框架** | OpenClaw (TS) + 大模型 | AlphaForge (Python) + GP进化 |
| **数据源** | AKShare + Tushare + 东财 + BaoStock | AkShare + BaoStock + 模拟数据 |
| **因子挖掘** | RD-Agent(LLM) + Qlib(LightGBM) | Genetic Programming + IC/IR |
| **回测引擎** | Qlib内置 | Backtrader |
| **前端** | OpenClaw Web UI / 飞书 | Streamlit |
| **部署** | 阿里云 + Docker | HuggingFace Spaces |
| **实盘对接** | QMT-MCP | 未实现 |
| **特色** | 自然语言驱动 | 自动进化流水线 |
| **成熟度** | 生产级（有实盘案例） | 研发中（进化流程调试中） |

---

## 八、可落地的改进建议

### 📋 高优先级改进项

1. **【数据层】多源聚合策略升级**
   - 参考akshare-data Skill的98接口设计
   - 实现 AkShare → BaoStock → Tushare 自动降级链
   - 新增东方财富实时行情接口

2. **【因子挖掘】引入Qlib生态**
   - 集成Qlib作为回测引擎备选
   - 对标RD-Agent的因子自动发现能力
   - 支持LightGBM/XGBoost模型集成

3. **【工作流】全流程闭环**
   - 参考 EasyUp Day1 模式: 竞价→盘中→收盘→推送
   - 增加飞书/微信通知模块
   - 实盘对接预留接口

4. **【知识库】补充OpenClaw生态内容**
   - 将本报告关键内容整合到 strategy_knowledge.py
   - 添加数据源对比和使用指南
   - 添加三件套使用教程入口

### 🔧 技术实现路径

```
Phase 1 (立即):  数据层重写 → BaoStock主 + AkShare辅 + 模拟兜底
Phase 2 (本周):  进化流水线跑通 → 本地端到端验证
Phase 3 (下周):  Qlib集成 → 引入LightGBM模型作为备选
Phase 4 (未来):  实盘对接 → 飞书通知 → 全自动运营
```

---

## 九、关键资源链接汇总

| 资源 | 链接 |
|------|------|
| OpenClaw GitHub | https://github.com/openclaw/openclaw |
| ClawHub技能市场 | https://github.com/openclaw/clawhub |
| SkillsBot中文站 | https://www.skillsbot.cn/ |
| Qlib微软量化平台 | https://github.com/microsoft/qlib |
| RD-Agent因子挖掘 | https://quant-wiki.com/advanced/最新技术/rd-agent/ |
| AKShare数据接口 | https://github.com/akfamily/akshare |
| QMT-MCP交易桥接 | https://github.com/guangxiangdebizi/QMT-MCP |
| EasyUp抖音主页 | https://v.douyin.com/2zV2myrh1Eg/ |

---

*本报告基于公开网络信息整理，仅供技术研究参考。*
*所有回测收益数据均来自原文，不构成投资建议。*
