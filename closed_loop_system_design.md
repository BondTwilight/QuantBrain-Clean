# 闭环量化交易系统架构设计

**设计目标**: 将 AlphaForge 从"因子研究平台"升级为"自动交易系统"
**设计原则**: 模块化、可扩展、风险可控、实盘就绪

## 一、系统总体架构

### 1.1 架构图
```
┌─────────────────────────────────────────────────────────────┐
│                    AlphaForge 核心引擎                       │
│  FactorEngine → GeneticProgrammer → FactorAnalyzer →        │
│  StrategyEnsemble → EvolutionScheduler                      │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   闭环交易增强层                             │
├─────────────────────────────────────────────────────────────┤
│ 1. 仓位管理模块  2. 风险控制模块  3. 回测增强模块            │
│ 4. 实盘接口模块  5. 监控报警模块  6. 自动优化模块            │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   执行与监控层                               │
├─────────────────────────────────────────────────────────────┤
│ 交易执行器 → 持仓管理器 → 绩效分析器 → 报告生成器            │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   数据与接口层                               │
├─────────────────────────────────────────────────────────────┤
│ 市场数据源 → 交易接口 → 消息推送 → 数据库存储                │
└─────────────────────────────────────────────────────────────┘
```

## 二、核心模块设计

### 2.1 仓位管理模块 (PositionManager)

#### 功能职责
- 根据策略信号计算具体仓位
- 管理多种仓位分配算法
- 处理加仓/减仓逻辑
- 监控持仓风险

#### 类设计
```python
class PositionManager:
    """仓位管理器"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.position_methods = {
            "fixed": self._fixed_position,
            "kelly": self._kelly_position,
            "volatility": self._volatility_adjusted,
            "risk_parity": self._risk_parity,
            "pyramid": self._pyramid_position,
            "grid": self._grid_trading
        }
    
    def calculate_position(self, signal: TradingSignal, 
                          account_info: AccountInfo,
                          market_data: MarketData) -> PositionDecision:
        """计算具体仓位"""
        method = self.config.get("position_method", "fixed")
        return self.position_methods[method](signal, account_info, market_data)
    
    def _fixed_position(self, signal, account_info, market_data):
        """固定仓位：每次交易固定金额或比例"""
        pass
    
    def _kelly_position(self, signal, account_info, market_data):
        """凯利公式仓位：基于胜率和赔率"""
        pass
    
    def _volatility_adjusted(self, signal, account_info, market_data):
        """波动率调整仓位：基于ATR或历史波动率"""
        pass
    
    def _risk_parity(self, signal, account_info, market_data):
        """风险平价：等风险贡献"""
        pass
    
    def _pyramid_position(self, signal, account_info, market_data):
        """金字塔加仓：盈利加仓策略"""
        pass
    
    def _grid_trading(self, signal, account_info, market_data):
        """网格交易：区间内分批建仓"""
        pass
```

### 2.2 风险控制模块 (RiskManager)

#### 功能职责
- 止损止盈管理
- 最大回撤控制
- 波动率监控
- 相关性风险控制

#### 类设计
```python
class RiskManager:
    """风险控制器"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.stop_loss_methods = {
            "fixed": self._fixed_stop_loss,
            "trailing": self._trailing_stop_loss,
            "atr": self._atr_stop_loss,
            "volatility": self._volatility_stop_loss
        }
        
        self.position_sizing_methods = {
            "fixed_risk": self._fixed_risk_sizing,
            "percent_risk": self._percent_risk_sizing,
            "optimal_f": self._optimal_f_sizing
        }
    
    def check_risk(self, position: Position, 
                   market_data: MarketData,
                   portfolio: Portfolio) -> RiskCheckResult:
        """检查风险并返回调整建议"""
        result = RiskCheckResult()
        
        # 检查止损
        result.stop_loss_triggered = self._check_stop_loss(position, market_data)
        
        # 检查止盈
        result.take_profit_triggered = self._check_take_profit(position, market_data)
        
        # 检查组合风险
        result.portfolio_risk = self._check_portfolio_risk(portfolio, market_data)
        
        # 检查相关性风险
        result.correlation_risk = self._check_correlation_risk(portfolio)
        
        return result
    
    def calculate_position_size(self, signal: TradingSignal,
                               account: AccountInfo,
                               risk_params: RiskParams) -> float:
        """基于风险计算仓位大小"""
        method = self.config.get("position_sizing_method", "fixed_risk")
        return self.position_sizing_methods[method](signal, account, risk_params)
```

### 2.3 回测增强模块 (EnhancedBacktester)

#### 功能职责
- 完整的交易成本模拟
- 市场限制模拟
- 资金曲线分析
- 绩效指标计算

#### 类设计
```python
class EnhancedBacktester:
    """增强版回测引擎"""
    
    def __init__(self, config: Dict):
        self.config = config
        
        # 交易成本模型
        self.commission_model = CommissionModel(
            commission_rate=config.get("commission", 0.0003),
            stamp_tax=config.get("stamp_tax", 0.001),
            transfer_fee=config.get("transfer_fee", 0.00002)
        )
        
        # 滑点模型
        self.slippage_model = SlippageModel(
            slippage_type=config.get("slippage_type", "fixed"),
            slippage_value=config.get("slippage", 0.001)
        )
        
        # 市场限制
        self.market_constraints = MarketConstraints(
            tplus1=config.get("tplus1", True),
            price_limit=config.get("price_limit", True),
            min_trade_units=config.get("min_trade_units", 100)
        )
    
    def run_backtest(self, strategy: Strategy, 
                     data: pd.DataFrame,
                     initial_capital: float = 100000) -> BacktestResult:
        """运行增强回测"""
        # 初始化
        portfolio = Portfolio(initial_capital)
        trade_log = TradeLog()
        
        # 逐日回测
        for date in data.index:
            # 获取当日数据
            daily_data = data.loc[date]
            
            # 生成信号
            signals = strategy.generate_signals(daily_data)
            
            # 应用仓位管理
            positions = self.position_manager.calculate_positions(signals, portfolio)
            
            # 应用风险控制
            risk_check = self.risk_manager.check_risk(positions, daily_data, portfolio)
            
            # 执行交易（考虑成本、滑点、限制）
            executed_trades = self._execute_trades(positions, daily_data, risk_check)
            
            # 更新持仓
            portfolio.update(executed_trades, daily_data)
            
            # 记录
            trade_log.record(date, portfolio, executed_trades)
        
        # 计算绩效指标
        performance = self._calculate_performance(trade_log, portfolio)
        
        return BacktestResult(
            portfolio=portfolio,
            trade_log=trade_log,
            performance=performance
        )
```

### 2.4 实盘接口模块 (TradingInterface)

#### 功能职责
- 统一交易接口抽象
- 多券商/QMT支持
- 订单管理
- 持仓同步

#### 类设计
```python
class TradingInterface:
    """统一交易接口"""
    
    def __init__(self, interface_type: str, config: Dict):
        self.interface_type = interface_type
        self.config = config
        
        # 根据类型初始化具体接口
        if interface_type == "qmt":
            self.impl = QMTInterface(config)
        elif interface_type == "easytrader":
            self.impl = EasyTraderInterface(config)
        elif interface_type == "ths":
            self.impl = THSInterface(config)
        elif interface_type == "simulation":
            self.impl = SimulationInterface(config)
        else:
            raise ValueError(f"不支持的接口类型: {interface_type}")
    
    def connect(self) -> bool:
        """连接交易接口"""
        return self.impl.connect()
    
    def place_order(self, order: Order) -> OrderResult:
        """下单"""
        return self.impl.place_order(order)
    
    def cancel_order(self, order_id: str) -> bool:
        """撤单"""
        return self.impl.cancel_order(order_id)
    
    def get_positions(self) -> List[Position]:
        """获取持仓"""
        return self.impl.get_positions()
    
    def get_account_info(self) -> AccountInfo:
        """获取账户信息"""
        return self.impl.get_account_info()
    
    def get_market_data(self, symbols: List[str]) -> Dict[str, MarketData]:
        """获取行情数据"""
        return self.impl.get_market_data(symbols)

class QMTInterface:
    """华泰QMT接口"""
    
    def __init__(self, config: Dict):
        import PyQt5
        # QMT SDK初始化
        pass

class SimulationInterface:
    """模拟交易接口（用于回测和模拟盘）"""
    
    def __init__(self, config: Dict):
        self.positions = {}
        self.account = AccountInfo(
            total_assets=config.get("initial_capital", 100000),
            available_cash=config.get("initial_capital", 100000),
            market_value=0
        )
    
    def place_order(self, order: Order) -> OrderResult:
        """模拟下单"""
        # 模拟成交逻辑
        filled_price = self._simulate_fill(order)
        filled_qty = order.quantity
        
        # 更新持仓
        if order.symbol not in self.positions:
            self.positions[order.symbol] = Position(
                symbol=order.symbol,
                quantity=0,
                avg_cost=0
            )
        
        position = self.positions[order.symbol]
        if order.side == "buy":
            new_qty = position.quantity + filled_qty
            new_avg = (position.quantity * position.avg_cost + 
                      filled_qty * filled_price) / new_qty
            position.quantity = new_qty
            position.avg_cost = new_avg
            self.account.available_cash -= filled_qty * filled_price
        else:  # sell
            position.quantity -= filled_qty
            self.account.available_cash += filled_qty * filled_price
        
        return OrderResult(
            order_id=order.order_id,
            status="filled",
            filled_price=filled_price,
            filled_quantity=filled_qty
        )
```

### 2.5 监控报警模块 (MonitorAlert)

#### 功能职责
- 策略表现监控
- 异常检测
- 自动报警
- 健康检查

#### 类设计
```python
class MonitorAlert:
    """监控报警系统"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.alert_channels = {
            "wechat": WeChatAlert(),
            "feishu": FeishuAlert(),
            "email": EmailAlert(),
            "sms": SMSAlert()
        }
        
        # 监控指标
        self.monitor_metrics = [
            "sharpe_ratio",
            "max_drawdown",
            "win_rate",
            "profit_factor",
            "daily_pnl",
            "position_concentration",
            "factor_ic_decay",
            "market_correlation"
        ]
    
    def start_monitoring(self, strategy_id: str):
        """开始监控策略"""
        # 启动监控线程
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(strategy_id,),
            daemon=True
        )
        self.monitor_thread.start()
    
    def _monitor_loop(self, strategy_id: str):
        """监控循环"""
        while True:
            # 获取策略当前表现
            performance = self._get_strategy_performance(strategy_id)
            
            # 检查各项指标
            alerts = self._check_metrics(performance)
            
            # 发送报警
            for alert in alerts:
                self._send_alert(alert)
            
            # 等待下次检查
            time.sleep(self.config.get("check_interval", 300))  # 5分钟
    
    def _check_metrics(self, performance: Dict) -> List[Alert]:
        """检查监控指标"""
        alerts = []
        
        # 检查夏普比率
        if performance["sharpe_ratio"] < self.config.get("min_sharpe", 0.5):
            alerts.append(Alert(
                level="warning",
                title="夏普比率过低",
                message=f"当前夏普比率: {performance['sharpe_ratio']:.2f}",
                metric="sharpe_ratio"
            ))
        
        # 检查最大回撤
        if performance["max_drawdown"] > self.config.get("max_drawdown_limit", 0.3):
            alerts.append(Alert(
                level="critical",
                title="最大回撤超限",
                message=f"当前最大回撤: {performance['max_drawdown']:.2%}",
                metric="max_drawdown"
            ))
        
        # 检查因子IC衰减
        if performance.get("ic_decay_rate", 0) > self.config.get("max_ic_decay", 0.1):
            alerts.append(Alert(
                level="warning",
                title="因子IC衰减过快",
                message=f"IC衰减率: {performance['ic_decay_rate']:.2%}",
                metric="ic_decay"
            ))
        
        return alerts
```

### 2.6 自动优化模块 (AutoOptimizer)

#### 功能职责
- 参数自动优化
- 策略自动调整
- 因子轮动
- 组合再平衡

#### 类设计
```python
class AutoOptimizer:
    """自动优化器"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.optimization_methods = {
            "grid_search": GridSearchOptimizer(),
            "bayesian": BayesianOptimizer(),
            "genetic": GeneticOptimizer(),
            "random_search": RandomSearchOptimizer()
        }
    
    def optimize_strategy(self, strategy: Strategy,
                         data: pd.DataFrame,
                         param_space: Dict) -> OptimizationResult:
        """优化策略参数"""
        method = self.config.get("optimization_method", "bayesian")
        optimizer = self.optimization_methods[method]
        
        return optimizer.optimize(
            strategy=strategy,
            data=data,
            param_space=param_space,
            objective_function=self._objective_function
        )
    
    def auto_adjust(self, strategy: Strategy,
                   market_condition: MarketCondition):
        """根据市场条件自动调整策略"""
        # 检测市场状态
        market_state = self._detect_market_state(market_condition)
        
        # 根据市场状态调整策略
        if market_state == "bull":
            # 牛市：增加风险暴露，减少对冲
            strategy.adjust_parameters(
                position_size_multiplier=1.2,
                stop_loss_width=0.15,
                take_profit_width=0.25
            )
        elif market_state == "bear":
            # 熊市：减少仓位，增加对冲
            strategy.adjust_parameters(
                position_size_multiplier=0.6,
                stop_loss_width=0.08,
                take_profit_width=0.12
            )
        elif market_state == "volatile":
            # 高波动：减少仓位，放宽止损
            strategy.adjust_parameters(
                position_size_multiplier=0.8,
                stop_loss_width=0.12,
                take_profit_width=0.18
            )
    
    def factor_rotation(self, factor_pool: List[Factor],
                       recent_performance: Dict[str, float]) -> List[Factor]:
        """因子轮动：选择近期表现好的因子"""
        # 计算因子动量
        factor_momentum = self._calculate_factor_momentum(factor_pool, recent_performance)
        
        # 选择top N因子
        selected_factors = sorted(
            factor_pool,
            key=lambda f: factor_momentum.get(f.name, 0),
            reverse=True
        )[:self.config.get("top_factors", 10)]
        
        return selected_factors
```

## 三、集成方案

### 3.1 与AlphaForge集成
```python
class ClosedLoopAlphaForge:
    """闭环版AlphaForge"""
    
    def __init__(self, config: Dict):
        # 原有AlphaForge组件
        self.factor_engine = FactorEngine()
        self.genetic_programmer = GeneticProgrammer()
        self.factor_analyzer = FactorAnalyzer()
        self.strategy_ensemble = StrategyEnsemble()
        self.evolution_scheduler = EvolutionScheduler()
        
        # 新增闭环组件
        self.position_manager = PositionManager(config.get("position", {}))
        self.risk_manager = RiskManager(config.get("risk", {}))
        self.backtester = EnhancedBacktester(config.get("backtest", {}))
        self.trading_interface = TradingInterface(
            config.get("interface_type", "simulation"),
            config.get("interface", {})
        )
        self.monitor = MonitorAlert(config.get("monitor", {}))
        self.optimizer = AutoOptimizer(config.get("optimization", {}))
        
        # 状态管理
        self.strategies = {}
        self.portfolios = {}
        self.performance_history = {}
    
    def run_closed_loop(self, mode: str = "simulation"):
        """运行闭环系统"""
        # 1. 因子进化
        evolution_result = self.evolution_scheduler.run_evolution()
        
        # 2. 策略构建
        strategy = self.strategy_ensemble.build_ensemble(
            evolution_result.factor_results
        )
        
        # 3. 参数优化
        optimized_strategy = self.optimizer.optimize_strategy(strategy)
        
        # 4. 回测验证
        backtest_result = self.backtester.run_backtest(optimized_strategy)
        
        # 5. 实盘/模拟盘运行
        if mode == "simulation":
            self._run_simulation(optimized_strategy)
        elif mode == "live":
            self._run_live_trading(optimized_strategy)
        
        # 6. 监控与优化
        self.monitor.start_monitoring(optimized_strategy.id)
        
        return {
            "evolution": evolution_result,
            "strategy": optimized_strategy,
            "backtest": backtest_result
        }
```

### 3.2 工作流程
1. **每日开盘前**:
   - 运行AlphaForge进化流程
   - 优化策略参数
   - 生成当日交易计划

2. **交易时段**:
   - 实时监控市场
   - 执行交易信号
   - 风险控制检查

3. **收盘后**:
   - 计算当日绩效
   - 更新策略参数
   - 生成日报
   - 发送报警（如有）

4. **每周/每月**:
   - 深度回测分析
   - 因子轮动调整
   - 策略再平衡
   - 生成周报/月报

## 四、部署架构

### 4.1 组件部署
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  数据采集服务    │    │  策略计算服务    │    │  交易执行服务    │
│  - 市场数据     │◄──►│  - AlphaForge   │◄──►│  - 订单管理     │
│  - 基本面数据   │    │  - 风险计算     │    │  - 持仓同步     │
│  - 新闻舆情     │    │  - 信号生成     │    │  - 接口适配     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  监控报警服务    │    │  数据库集群      │    │  前端展示界面    │
│  - 策略监控     │    │  - PostgreSQL   │    │  - Streamlit    │
│  - 异常检测     │    │  - Redis        │    │  - 仪表盘       │
│  - 报警推送     │    │  - TimescaleDB  │    │  - 报告         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 4.2 技术栈选择
- **后端**: Python + FastAPI
- **数据库**: PostgreSQL + TimescaleDB（时序数据）
- **缓存**: Redis
- **消息队列**: RabbitMQ / Kafka
- **任务调度**: Celery
- **监控**: Prometheus + Grafana
- **前端**: Streamlit / Vue.js
- **部署**: Docker + Kubernetes

## 五、风险控制体系

### 5.1 多层次风控
1. **策略层风控**:
   - 因子有效性检查
   - 过拟合检测
   - 样本外测试

2. **交易层风控**:
   - 单笔交易风险限制
   - 日度交易限额
   - 持仓集中度限制

3. **账户层风控**:
   - 最大回撤控制
   - 杠杆限制
   - 流动性管理

4. **系统层风控**:
   - 心跳检测
   - 故障转移
   - 数据一致性检查

### 5.2 熔断机制
- **轻度熔断**: 暂停新开仓，允许平仓
- **中度熔断**: 强制平仓部分仓位
- **重度熔断**: 全部平仓，停止交易

## 六、实施路线图

### 阶段一：基础增强（2-3周）
1. 实现仓位管理模块
2. 实现风险控制模块
3. 增强回测引擎
4. 集成模拟交易接口

### 阶段二：实盘对接（3-4周）
1. 实现QMT/券商接口
2. 添加监控报警系统
3. 实现自动报告生成
4. 部署到生产环境

### 阶段三：智能优化（2-3周）
1. 实现参数自动优化
2. 添加因子轮动逻辑
3. 实现自适应策略调整
4. 添加机器学习增强

### 阶段四：规模化（持续）
1. 多策略并行运行
2. 跨市场扩展
3. 机构级功能
4. 生态建设

## 七、总结

闭环量化交易系统的核心是将**AlphaForge的因子研究能力**与**专业的交易执行能力**相结合。通过模块化设计，我们可以逐步增强系统功能，最终实现从因子挖掘到自动交易的完整闭环。

**关键成功因素**：
1. **稳健的风险控制**：避免重大亏损
2. **可靠的实盘接口**：确保交易执行
3. **全面的监控体系**：及时发现问题
4. **持续的优化迭代**：适应市场变化

**预期收益**：
1. **自动化程度提升**：减少人工干预
2. **风险控制加强**：降低回撤风险
3. **策略适应性增强**：适应不同市场环境
4. **绩效可追溯性**：完整的交易记录和分析