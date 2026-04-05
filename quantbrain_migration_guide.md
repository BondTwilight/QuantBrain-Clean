# QuantBrain Agent 迁移指南

> 从当前 WorkBuddy 账号迁移到新账号所需的一切

## 📦 需要迁移的文件清单

### 必需文件（核心）

| 文件 | 说明 | 大小 |
|------|------|------|
| `.workbuddy/MEMORY.md` | Agent长期记忆（项目上下文、技术决策、踩坑经验） | ~8KB |
| `.workbuddy/skills/SKILL.md` | 对话指令系统（7大核心指令定义） | ~5KB |
| `.workbuddy/memory/` | 历史工作日志（可选，提供上下文） | 多个文件 |

### 核心代码文件

| 文件 | 说明 |
|------|------|
| `quantbrain_auto_strategy.py` | 全自动策略系统（学习→因子→策略→回测→可视化） |
| `workflow_e2e_test.py` | 端到端测试脚本 |
| `workflow_integration_test.py` | 组件集成测试 |

### 项目代码（QuantBrain主项目）

整个 QuantBrain 项目在:
```
c:\Users\Twilight\WorkBuddy\20260402202410\QuantAnalyzer\quant-analyzer\
```

建议通过 Git 克隆到新环境:
```bash
git clone https://github.com/BondTwilight/QuantAnalyzer.git
```

---

## 🚀 新账号快速启动步骤

### Step 1: 创建项目
在新 WorkBuddy 中创建一个新项目（或使用现有项目）

### Step 2: 复制记忆文件
将以下文件复制到新项目的 `.workbuddy/` 目录下:

```
新项目/
├── .workbuddy/
│   ├── MEMORY.md          ← Agent的长期记忆
│   ├── skills/
│   │   └── SKILL.md       ← 对话指令系统
│   └── memory/
│       └── 2026-04-05.md  ← 最新工作日志（可选）
```

### Step 3: 克隆主项目
```bash
git clone https://github.com/BondTwilight/QuantAnalyzer.git
```

### Step 4: 安装 Python 依赖
```bash
pip install pandas numpy plotly matplotlib akshare baostock backtrader streamlit
```

### Step 5: 验证
在新 WorkBuddy 对话中说:
- "进化策略" → 应触发 AlphaForge 因子进化
- "茅台该不该买" → 应触发交易分析
- "看行情" → 应触发行情查询

---

## 🔑 自动化任务配置

迁移后需要重新创建以下自动化任务（自动化任务不随项目迁移）:

| 任务名 | 触发时间 | 说明 |
|--------|----------|------|
| AlphaForge每日进化 | 周一至周五 15:30 | 每日自动因子进化 |
| 量化知识自主进化 | 每周一 8:00 | 每周学习新知识 |
| 每日量化计划 | 每天 8:30 | 推送当日计划 |
| GitHub+HF推送 | 每小时 | 自动推送代码 |

**创建方法**: 在新 WorkBuddy 中告诉我:
- "帮我配置每天15:30自动进化策略"
- "帮我配置每周一自动学习量化知识"

---

## 📝 MEMORY.md 内容摘要

以下是 MEMORY.md 的核心内容（如果不想复制文件，可以把这些内容手动粘贴到新项目的 MEMORY.md 中）:

### 关键信息
- **项目**: QuantBrain 量化策略分析系统
- **QuantBrain 主项目路径**: 需要更新为新环境的路径
- **HuggingFace**: huggingface.co/spaces/BondTwilight/quantbrain
- **GitHub**: github.com/BondTwilight/QuantAnalyzer
- **用户偏好**: 完成工作后自动提交+推送

### 核心模块
- FactorEngine / GeneticProgrammer / FactorAnalyzer / StrategyEnsemble / EvolutionScheduler
- Alpha101因子解析器 / 策略情报采集器
- 多数据源系统 (AkShare + BaoStock + Tushare)

### 技术决策
- 混合架构: Agent驱动执行 + 网站纯展示
- 数据哲学: 多源聚合+免费优先+自动降级
- 策略理念: 多因子动态组合 + 市场状态自适应

### 踩坑经验
- pandas date_range(freq='B') 可能导致长度不一致
- PowerShell CLIXML 进度条会覆盖 stdout
- HuggingFace 推送需用 upload_folder() 而非 git push
- FactorEngine.compute() 接收表达式字符串
- EvolutionScheduler 接收 Dict 配置

---

## 💡 关键提醒

1. **MEMORY.md 是灵魂** — 它是跨会话记忆的唯一来源，务必迁移
2. **SKILL.md 是能力** — 它定义了 Agent 能做什么，务必迁移
3. **自动化任务需要重建** — 它们绑定在 WorkBuddy 平台层，不随项目走
4. **路径需要更新** — MEMORY.md 中的绝对路径需要改为新环境的路径
5. **Git 是最好的迁移方式** — 代码部分直接 git clone 即可
