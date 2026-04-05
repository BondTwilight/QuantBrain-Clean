"""
优化协调器 (OptimizationCoordinator)
负责协调自动优化模块、模型更新器和策略进化器的协同工作
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import pickle
import time
import threading
from enum import Enum
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 尝试导入其他模块
try:
    from enhanced_auto_optimizer import EnhancedAutoOptimizer, OptimizationResult, MarketState, Factor, MarketCondition
    from model_updater import ModelUpdater, ModelVersion, ModelPerformance, UpdateTrigger, ModelType
    from strategy_evolver import StrategyEvolver, StrategyChromosome, StrategyType, StrategyPerformance, StrategyGene
    from optimization_scheduler import OptimizationScheduler, OptimizationTask, OptimizationTaskType, OptimizationPriority
except ImportError:
    logger.warning("部分模块导入失败，使用简化版本")
    
    # 简化版本定义
    class MarketState(Enum):
        BULL = "bull"
        BEAR = "bear"
        VOLATILE = "volatile"
        SIDEWAYS = "sideways"
        TRENDING = "trending"
    
    class MarketCondition:
        def __init__(self, volatility, trend_strength, market_return, volume_ratio, adv_ratio):
            self.volatility = volatility
            self.trend_strength = trend_strength
            self.market_return = market_return
            self.volume_ratio = volume_ratio
            self.adv_ratio = adv_ratio
    
    class Factor:
        def __init__(self, name, expression, weight=1.0, performance=None):
            self.name = name
            self.expression = expression
            self.weight = weight
            self.performance = performance
    
    class ModelType(Enum):
        XGBOOST = "xgboost"
        LIGHTGBM = "lightgbm"
        RANDOM_FOREST = "random_forest"
    
    class StrategyType(Enum):
        MOMENTUM = "momentum"
        MEAN_REVERSION = "mean_reversion"
        BREAKOUT = "breakout"
    
    class OptimizationTaskType(Enum):
        PARAMETER_OPTIMIZATION = "parameter_optimization"
        MODEL_UPDATE = "model_update"
        STRATEGY_EVOLUTION = "strategy_evolution"
    
    class OptimizationPriority(Enum):
        CRITICAL = "critical"
        HIGH = "high"
        NORMAL = "normal"
        LOW = "low"


@dataclass
class StrategyInfo:
    """策略信息"""
    strategy_id: str
    strategy_type: StrategyType
    parameters: Dict[str, Any]
    performance_history: List[Dict]
    last_optimized: Optional[datetime] = None
    optimization_count: int = 0
    active: bool = True


@dataclass
class ModelInfo:
    """模型信息"""
    model_id: str
    model_type: ModelType
    current_version: str
    performance_history: List[ModelPerformance]
    last_updated: Optional[datetime] = None
    update_count: int = 0
    active: bool = True


@dataclass
class FactorPool:
    """因子池"""
    factors: List[Factor]
    performance_history: Dict[str, List[float]]  # 因子名 -> 性能历史
    last_rotation: Optional[datetime] = None
    rotation_count: int = 0


@dataclass
class CoordinationPlan:
    """协调计划"""
    plan_id: str
    market_condition: MarketCondition
    recommended_actions: List[Dict]
    priority: OptimizationPriority
    expected_improvement: float
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


class OptimizationCoordinator:
    """优化协调器"""
    
    def __init__(self, config: Dict):
        self.config = config
        
        # 初始化组件
        self.auto_optimizer = EnhancedAutoOptimizer(config.get("optimization", {}))
        self.model_updater = ModelUpdater(config.get("model_update", {}))
        self.strategy_evolver = StrategyEvolver(config.get("strategy_evolution", {}))
        self.scheduler = OptimizationScheduler(config.get("scheduler", {}))
        
        # 状态管理
        self.strategies: Dict[str, StrategyInfo] = {}
        self.models: Dict[str, ModelInfo] = {}
        self.factor_pool = FactorPool(factors=[], performance_history={})
        
        # 市场状态
        self.current_market_state = MarketState.SIDEWAYS
        self.market_condition_history: List[MarketCondition] = []
        
        # 协调计划
        self.coordination_plans: List[CoordinationPlan] = []
        self.active_plan: Optional[CoordinationPlan] = None
        
        # 性能跟踪
        self.performance_tracking = {
            "total_optimizations": 0,
            "successful_optimizations": 0,
            "average_improvement": 0.0,
            "last_improvement": 0.0
        }
        
        logger.info("优化协调器初始化完成")
    
    def register_strategy(self, strategy_id: str, strategy_type: StrategyType, 
                         parameters: Dict[str, Any]) -> bool:
        """注册策略"""
        if strategy_id in self.strategies:
            logger.warning(f"策略 {strategy_id} 已存在")
            return False
        
        strategy_info = StrategyInfo(
            strategy_id=strategy_id,
            strategy_type=strategy_type,
            parameters=parameters,
            performance_history=[]
        )
        
        self.strategies[strategy_id] = strategy_info
        logger.info(f"注册策略: {strategy_id} ({strategy_type.value})")
        return True
    
    def register_model(self, model_id: str, model_type: ModelType, 
                      initial_version: str) -> bool:
        """注册模型"""
        if model_id in self.models:
            logger.warning(f"模型 {model_id} 已存在")
            return False
        
        model_info = ModelInfo(
            model_id=model_id,
            model_type=model_type,
            current_version=initial_version,
            performance_history=[]
        )
        
        self.models[model_id] = model_info
        logger.info(f"注册模型: {model_id} ({model_type.value})")
        return True
    
    def add_factors(self, factors: List[Factor]):
        """添加因子到因子池"""
        for factor in factors:
            if factor.name not in [f.name for f in self.factor_pool.factors]:
                self.factor_pool.factors.append(factor)
                self.factor_pool.performance_history[factor.name] = []
        
        logger.info(f"添加了 {len(factors)} 个因子到因子池")
    
    def analyze_market_condition(self, market_data: pd.DataFrame) -> MarketCondition:
        """分析市场条件"""
        logger.info("分析市场条件...")
        
        # 计算波动率（20日年化波动率）
        returns = market_data['close'].pct_change().dropna()
        volatility = returns.std() * np.sqrt(252)
        
        # 计算趋势强度（ADX指标简化版）
        high = market_data['high']
        low = market_data['low']
        close = market_data['close']
        
        tr = pd.DataFrame({
            'hl': high - low,
            'hc': abs(high - close.shift()),
            'lc': abs(low - close.shift())
        }).max(axis=1)
        
        atr = tr.rolling(14).mean()
        trend_strength = atr.iloc[-1] / close.iloc[-1] if len(atr) > 0 else 0
        
        # 计算市场收益率
        market_return = (close.iloc[-1] / close.iloc[0] - 1) if len(close) > 1 else 0
        
        # 计算成交量比率
        volume_ratio = market_data['volume'].iloc[-20:].mean() / market_data['volume'].iloc[-40:-20].mean() if len(market_data) > 40 else 1
        
        # 计算涨跌比
        adv = (market_data['close'] > market_data['close'].shift()).sum()
        dec = (market_data['close'] < market_data['close'].shift()).sum()
        adv_ratio = adv / (adv + dec) if (adv + dec) > 0 else 0.5
        
        condition = MarketCondition(
            volatility=volatility,
            trend_strength=trend_strength,
            market_return=market_return,
            volume_ratio=volume_ratio,
            adv_ratio=adv_ratio
        )
        
        # 更新市场状态
        self._update_market_state(condition)
        self.market_condition_history.append(condition)
        
        logger.info(f"市场条件分析完成: 波动率={volatility:.4f}, 趋势强度={trend_strength:.4f}, 收益率={market_return:.2%}")
        
        return condition
    
    def _update_market_state(self, condition: MarketCondition):
        """更新市场状态"""
        if condition.market_return > 0.1 and condition.trend_strength > 0.02:
            self.current_market_state = MarketState.BULL
        elif condition.market_return < -0.1 and condition.volatility > 0.25:
            self.current_market_state = MarketState.BEAR
        elif condition.volatility > 0.3:
            self.current_market_state = MarketState.VOLATILE
        elif abs(condition.market_return) < 0.05 and condition.trend_strength < 0.01:
            self.current_market_state = MarketState.SIDEWAYS
        else:
            self.current_market_state = MarketState.TRENDING
        
        logger.info(f"市场状态更新为: {self.current_market_state.value}")
    
    def create_coordination_plan(self, market_condition: MarketCondition) -> CoordinationPlan:
        """创建协调计划"""
        logger.info("创建协调计划...")
        
        plan_id = f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        recommended_actions = []
        
        # 根据市场状态推荐行动
        if self.current_market_state == MarketState.BULL:
            # 牛市：积极优化，增加风险暴露
            recommended_actions.extend([
                {
                    "action": "parameter_optimization",
                    "target": "all_momentum_strategies",
                    "priority": OptimizationPriority.HIGH,
                    "reason": "牛市适合动量策略"
                },
                {
                    "action": "factor_rotation",
                    "target": "factor_pool",
                    "priority": OptimizationPriority.NORMAL,
                    "reason": "选择强势因子"
                }
            ])
            expected_improvement = 0.15
        
        elif self.current_market_state == MarketState.BEAR:
            # 熊市：保守优化，减少仓位
            recommended_actions.extend([
                {
                    "action": "parameter_optimization",
                    "target": "all_mean_reversion_strategies",
                    "priority": OptimizationPriority.HIGH,
                    "reason": "熊市适合均值回归策略"
                },
                {
                    "action": "model_update",
                    "target": "risk_models",
                    "priority": OptimizationPriority.CRITICAL,
                    "reason": "更新风险模型"
                }
            ])
            expected_improvement = 0.10
        
        elif self.current_market_state == MarketState.VOLATILE:
            # 高波动：优化波动率策略，更新止损
            recommended_actions.extend([
                {
                    "action": "strategy_evolution",
                    "target": "volatility_strategies",
                    "priority": OptimizationPriority.HIGH,
                    "reason": "高波动市场需要适应"
                },
                {
                    "action": "parameter_optimization",
                    "target": "all_strategies",
                    "priority": OptimizationPriority.NORMAL,
                    "reason": "调整参数适应波动"
                }
            ])
            expected_improvement = 0.12
        
        else:
            # 震荡市或趋势市：正常优化
            recommended_actions.extend([
                {
                    "action": "parameter_optimization",
                    "target": "underperforming_strategies",
                    "priority": OptimizationPriority.NORMAL,
                    "reason": "优化表现不佳的策略"
                },
                {
                    "action": "model_update",
                    "target": "aging_models",
                    "priority": OptimizationPriority.NORMAL,
                    "reason": "更新旧模型"
                }
            ])
            expected_improvement = 0.08
        
        # 添加定期任务
        recommended_actions.extend([
            {
                "action": "portfolio_rebalance",
                "target": "all_portfolios",
                "priority": OptimizationPriority.LOW,
                "reason": "定期再平衡"
            }
        ])
        
        plan = CoordinationPlan(
            plan_id=plan_id,
            market_condition=market_condition,
            recommended_actions=recommended_actions,
            priority=OptimizationPriority.HIGH if self.current_market_state in [MarketState.BULL, MarketState.BEAR] else OptimizationPriority.NORMAL,
            expected_improvement=expected_improvement
        )
        
        self.coordination_plans.append(plan)
        self.active_plan = plan
        
        logger.info(f"创建协调计划 {plan_id}: {len(recommended_actions)} 个推荐行动")
        
        return plan
    
    def execute_coordination_plan(self, plan: CoordinationPlan) -> Dict:
        """执行协调计划"""
        logger.info(f"执行协调计划 {plan.plan_id}...")
        
        results = {
            "plan_id": plan.plan_id,
            "actions_executed": [],
            "tasks_created": [],
            "errors": [],
            "start_time": datetime.now(),
            "end_time": None,
            "success": False
        }
        
        try:
            for action in plan.recommended_actions:
                action_type = action["action"]
                target = action["target"]
                priority = action["priority"]
                
                logger.info(f"执行行动: {action_type} -> {target}")
                
                try:
                    task_id = self._create_task_from_action(action_type, target, priority)
                    
                    if task_id:
                        results["tasks_created"].append({
                            "action": action_type,
                            "target": target,
                            "task_id": task_id
                        })
                    
                    results["actions_executed"].append({
                        "action": action_type,
                        "target": target,
                        "status": "success"
                    })
                    
                except Exception as e:
                    error_msg = f"执行行动失败: {action_type} -> {target}: {str(e)}"
                    logger.error(error_msg)
                    results["errors"].append(error_msg)
                    results["actions_executed"].append({
                        "action": action_type,
                        "target": target,
                        "status": "failed",
                        "error": str(e)
                    })
            
            # 运行调度器执行任务
            if results["tasks_created"]:
                logger.info(f"运行调度器执行 {len(results['tasks_created'])} 个任务...")
                cycle_result = self.scheduler.run_optimization_cycle()
                
                results["scheduler_result"] = {
                    "tasks_executed": len(cycle_result.tasks_executed),
                    "new_models": len(cycle_result.new_models_created),
                    "new_strategies": len(cycle_result.new_strategies_created),
                    "errors": cycle_result.errors
                }
            
            results["end_time"] = datetime.now()
            results["success"] = len(results["errors"]) == 0
            
            duration = (results["end_time"] - results["start_time"]).total_seconds()
            logger.info(f"协调计划执行完成: 耗时 {duration:.2f}秒, 成功: {results['success']}")
            
            # 更新性能跟踪
            self._update_performance_tracking(results)
            
        except Exception as e:
            results["end_time"] = datetime.now()
            results["errors"].append(f"协调计划执行失败: {str(e)}")
            logger.error(f"协调计划执行失败: {str(e)}")
        
        return results
    
    def _create_task_from_action(self, action_type: str, target: str, priority: OptimizationPriority) -> Optional[str]:
        """根据行动创建任务"""
        if action_type == "parameter_optimization":
            # 参数优化任务
            if target == "all_momentum_strategies":
                # 为所有动量策略创建任务
                task_ids = []
                for strategy_id, strategy_info in self.strategies.items():
                    if strategy_info.strategy_type == StrategyType.MOMENTUM and strategy_info.active:
                        param_space = self._get_param_space_for_strategy(strategy_info.strategy_type)
                        task_id = self.scheduler.create_parameter_optimization_task(
                            strategy_id=strategy_id,
                            param_space=param_space,
                            priority=priority
                        )
                        task_ids.append(task_id)
                return task_ids[0] if task_ids else None
            
            elif target == "underperforming_strategies":
                # 为表现不佳的策略创建任务
                underperforming = self._identify_underperforming_strategies()
                if underperforming:
                    strategy_id = underperforming[0]
                    param_space = self._get_param_space_for_strategy(self.strategies[strategy_id].strategy_type)
                    return self.scheduler.create_parameter_optimization_task(
                        strategy_id=strategy_id,
                        param_space=param_space,
                        priority=priority
                    )
        
        elif action_type == "model_update":
            # 模型更新任务
            if target == "risk_models":
                # 为风险模型创建任务
                risk_models = [mid for mid, minfo in self.models.items() if "risk" in mid.lower()]
                if risk_models:
                    return self.scheduler.create_model_update_task(
                        model_id=risk_models[0],
                        trigger="scheduled",
                        priority=priority
                    )
            
            elif target == "aging_models":
                # 为旧模型创建任务
                aging_models = self._identify_aging_models()
                if aging_models:
                    return self.scheduler.create_model_update_task(
                        model_id=aging_models[0],
                        trigger="scheduled",
                        priority=priority
                    )
        
        elif action_type == "strategy_evolution":
            # 策略进化任务
            if target == "volatility_strategies":
                # 为波动率策略创建进化任务
                return self.scheduler.create_strategy_evolution_task(
                    strategy_type=StrategyType.MEAN_REVERSION,  # 均值回归策略适合波动市场
                    market_data=pd.DataFrame(),  # 需要实际数据
                    priority=priority
                )
        
        elif action_type == "factor_rotation":
            # 因子轮动任务
            if target == "factor_pool" and self.factor_pool.factors:
                # 创建因子轮动任务
                task = OptimizationTask(
                    task_id=f"factor_rotation_{datetime.now().strftime('%H%M%S')}",
                    task_type=OptimizationTaskType.FACTOR_ROTATION,
                    priority=priority,
                    target_id="factor_pool",
                    parameters={"top_n": 10, "lookback_period": 20},
                    scheduled_time=datetime.now(),
                    max_duration=900
                )
                return self.scheduler.add_task(task)
        
        return None
    
    def _get_param_space_for_strategy(self, strategy_type: StrategyType) -> Dict:
        """获取策略的参数空间"""
        if strategy_type == StrategyType.MOMENTUM:
            return {
                "lookback_window": [5, 10, 20, 30, 50],
                "momentum_threshold": [0.01, 0.02, 0.03, 0.05, 0.08],
                "position_size": [0.1, 0.2, 0.3, 0.4, 0.5],
                "stop_loss": [0.05, 0.08, 0.1, 0.12, 0.15]
            }
        elif strategy_type == StrategyType.MEAN_REVERSION:
            return {
                "mean_window": [10, 20, 30, 50, 100],
                "std_multiplier": [1.0, 1.5, 2.0, 2.5, 3.0],
                "reversion_speed": [0.1, 0.2, 0.3, 0.4, 0.5],
                "max_holding": [5, 10, 15, 20, 30]
            }
        elif strategy_type == StrategyType.BREAKOUT:
            return {
                "breakout_window": [20, 30, 50, 100, 200],
                "confirmation_period": [1, 2, 3, 5, 10],
                "breakout_threshold": [0.01, 0.02, 0.03, 0.05],
                "trailing_stop": [0.05, 0.08, 0.1, 0.12]
            }
        else:
            return {
                "param1": [0.1, 0.3, 0.5, 0.7, 0.9],
                "param2": [10, 20, 30, 50, 100]
            }
    
    def _identify_underperforming_strategies(self) -> List[str]:
        """识别表现不佳的策略"""
        underperforming = []
        
        for strategy_id, strategy_info in self.strategies.items():
            if not strategy_info.active:
                continue
            
            if len(strategy_info.performance_history) < 5:
                continue
            
            # 检查最近5次表现
            recent_performance = [p.get("sharpe_ratio", 0) for p in strategy_info.performance_history[-5:]]
            avg_performance = np.mean(recent_performance) if recent_performance else 0
            
            if avg_performance < 0.5:  # 夏普比率低于0.5
                underperforming.append(strategy_id)
        
        return underperforming
    
    def _identify_aging_models(self) -> List[str]:
        """识别需要更新的旧模型"""
        aging_models = []
        now = datetime.now()
        
        for model_id, model_info in self.models.items():
            if not model_info.active:
                continue
            
            if model_info.last_updated:
                days_since_update = (now - model_info.last_updated).days
                if days_since_update > 30:  # 超过30天未更新
                    aging_models.append(model_id)
            elif model_info.update_count == 0:
                # 从未更新过的模型
                aging_models.append(model_id)
        
        return aging_models
    
    def _update_performance_tracking(self, results: Dict):
        """更新性能跟踪"""
        self.performance_tracking["total_optimizations"] += 1
        
        if results.get("success"):
            self.performance_tracking["successful_optimizations"] += 1
            
            # 假设有10%的性能提升（实际应该从结果中计算）
            improvement = 0.10
            self.performance_tracking["last_improvement"] = improvement
            
            # 更新平均改进
            total_improvements = self.performance_tracking["average_improvement"] * (self.performance_tracking["successful_optimizations"] - 1)
            new_avg = (total_improvements + improvement) / self.performance_tracking["successful_optimizations"]
            self.performance_tracking["average_improvement"] = new_avg
    
    def get_coordination_summary(self) -> Dict:
        """获取协调器摘要"""
        return {
            "total_strategies": len(self.strategies),
            "active_strategies": len([s for s in self.strategies.values() if s.active]),
            "total_models": len(self.models),
            "active_models": len([m for m in self.models.values() if m.active]),
            "factors_in_pool": len(self.factor_pool.factors),
            "current_market_state": self.current_market_state.value if self.current_market_state else None,
            "active_plan": self.active_plan.plan_id if self.active_plan else None,
            "total_plans": len(self.coordination_plans),
            "performance_tracking": self.performance_tracking
        }


def test_optimization_coordinator():
    """测试优化协调器"""
    print("=== 测试优化协调器 ===")
    
    # 创建配置
    config = {
        "optimization": {
            "default_method": "bayesian",
            "max_iterations": 50
        },
        "model_update": {
            "performance_threshold": 0.05,
            "retrain_frequency": "weekly"
        },
        "strategy_evolution": {
            "population_size": 30,
            "max_generations": 20
        },
        "scheduler": {
            "check_interval_minutes": 60
        }
    }
    
    # 创建协调器
    coordinator = OptimizationCoordinator(config)
    
    # 注册测试策略
    coordinator.register_strategy(
        strategy_id="momentum_strategy_001",
        strategy_type=StrategyType.MOMENTUM,
        parameters={"lookback_window": 20, "threshold": 0.02}
    )
    
    coordinator.register_strategy(
        strategy_id="mean_reversion_strategy_001",
        strategy_type=StrategyType.MEAN_REVERSION,
        parameters={"mean_window": 30, "std_multiplier": 2.0}
    )
    
    # 注册测试模型
    coordinator.register_model(
        model_id="risk_model_001",
        model_type=ModelType.XGBOOST,
        initial_version="v1.0"
    )
    
    coordinator.register_model(
        model_id="price_prediction_model_001",
        model_type=ModelType.LIGHTGBM,
        initial_version="v1.0"
    )
    
    # 添加测试因子
    test_factors = [
        Factor(name="momentum_20d", expression="close / close.shift(20) - 1", weight=1.0),
        Factor(name="volatility_20d", expression="close.rolling(20).std() / close", weight=0.8),
        Factor(name="volume_ratio", expression="volume / volume.rolling(20).mean()", weight=0.6)
    ]
    coordinator.add_factors(test_factors)
    
    # 创建模拟市场数据
    dates = pd.date_range(start='2024-01-01', end='2024-03-01', freq='D')
    np.random.seed(42)
    
    market_data = pd.DataFrame({
        'date': dates,
        'open': 100 + np.cumsum(np.random.randn(len(dates)) * 0.5),
        'high': 100 + np.cumsum(np.random.randn(len(dates)) * 0.6),
        'low': 100 + np.cumsum(np.random.randn(len(dates)) * 0.4),
        'close': 100 + np.cumsum(np.random.randn(len(dates)) * 0.5),
        'volume': 1000000 + np.random.randn(len(dates)) * 200000
    })
    market_data.set_index('date', inplace=True)
    
    # 分析市场条件
    print("\n分析市场条件...")
    market_condition = coordinator.analyze_market_condition(market_data)
    print(f"市场条件: 波动率={market_condition.volatility:.4f}, 收益率={market_condition.market_return:.2%}")
    
    # 创建协调计划
    print("\n创建协调计划...")
    plan = coordinator.create_coordination_plan(market_condition)
    print(f"协调计划 {plan.plan_id}: {len(plan.recommended_actions)} 个推荐行动")
    
    for i, action in enumerate(plan.recommended_actions, 1):
        print(f"  {i}. {action['action']} -> {action['target']} ({action['priority'].value})")
    
    # 执行协调计划
    print("\n执行协调计划...")
    results = coordinator.execute_coordination_plan(plan)
    
    print(f"执行结果: 成功={results['success']}")
    print(f"创建了 {len(results.get('tasks_created', []))} 个任务")
    
    if results.get('scheduler_result'):
        sr = results['scheduler_result']
        print(f"调度器结果: 执行了 {sr['tasks_executed']} 个任务")
    
    if results['errors']:
        print(f"错误: {results['errors']}")
    
    # 获取协调器摘要
    print("\n协调器摘要:")
    summary = coordinator.get_coordination_summary()
    for key, value in summary.items():
        if key == "performance_tracking":
            print(f"  性能跟踪:")
            for k, v in value.items():
                print(f"    {k}: {v}")
        else:
            print(f"  {key}: {value}")
    
    return coordinator


if __name__ == "__main__":
    # 运行测试
    coordinator = test_optimization_coordinator()
    print("\n优化协调器测试完成！")