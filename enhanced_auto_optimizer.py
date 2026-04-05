"""
增强版自动优化模块 (Enhanced AutoOptimizer)
基于现有auto_optimizer.py增强，添加更多功能：
1. 专门的优化器类
2. 市场状态检测和自动调整
3. 因子轮动功能
4. 组合再平衡
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import pickle
from enum import Enum
import random
from abc import ABC, abstractmethod

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OptimizationMethod(Enum):
    GRID_SEARCH = "grid_search"
    RANDOM_SEARCH = "random_search"
    BAYESIAN_OPTIMIZATION = "bayesian_optimization"
    GENETIC_ALGORITHM = "genetic_algorithm"


class ModelType(Enum):
    LINEAR_REGRESSION = "linear_regression"
    RANDOM_FOREST = "random_forest"
    XGBOOST = "xgboost"
    LIGHTGBM = "lightgbm"


class MarketState(Enum):
    BULL = "bull"  # 牛市
    BEAR = "bear"  # 熊市
    VOLATILE = "volatile"  # 高波动
    SIDEWAYS = "sideways"  # 震荡市
    TRENDING = "trending"  # 趋势市


@dataclass
class OptimizationResult:
    best_params: Dict[str, Any]
    best_score: float
    optimization_time: float
    method: OptimizationMethod
    timestamp: datetime


@dataclass
class ModelUpdate:
    model_id: str
    model_type: ModelType
    validation_score: float
    update_reason: str
    timestamp: datetime


@dataclass
class StrategyEvolution:
    strategy_id: str
    parent_strategy_id: Optional[str]
    evolution_type: str
    performance_improvement: float
    timestamp: datetime


@dataclass
class MarketCondition:
    """市场条件"""
    volatility: float  # 波动率
    trend_strength: float  # 趋势强度
    market_return: float  # 市场收益率
    volume_ratio: float  # 成交量比率
    adv_ratio: float  # 涨跌比


@dataclass
class Factor:
    """因子"""
    name: str
    expression: str
    weight: float = 1.0
    performance: Optional[float] = None
    last_updated: Optional[datetime] = None


# ==================== 优化器基类和实现 ====================

class BaseOptimizer(ABC):
    """优化器基类"""
    
    @abstractmethod
    def optimize(self, param_space: Dict[str, List[Any]], 
                objective_function: Callable[[Dict[str, Any]], float]) -> Dict[str, Any]:
        """优化方法"""
        pass


class GridSearchOptimizer(BaseOptimizer):
    """网格搜索优化器"""
    
    def optimize(self, param_space: Dict[str, List[Any]], 
                objective_function: Callable[[Dict[str, Any]], float]) -> Dict[str, Any]:
        from itertools import product
        
        param_names = list(param_space.keys())
        param_values = list(param_space.values())
        
        best_score = -np.inf
        best_params = {}
        
        param_combinations = list(product(*param_values))
        logger.info(f"网格搜索: {len(param_combinations)}个参数组合")
        
        for i, combination in enumerate(param_combinations):
            params = dict(zip(param_names, combination))
            
            try:
                score = objective_function(params)
                
                if score > best_score:
                    best_score = score
                    best_params = params.copy()
                    
                if (i + 1) % 10 == 0:
                    logger.debug(f"进度: {i+1}/{len(param_combinations)}")
                    
            except Exception as e:
                logger.warning(f"参数组合评估失败: {e}")
                continue
        
        return {"best_params": best_params, "best_score": best_score}


class RandomSearchOptimizer(BaseOptimizer):
    """随机搜索优化器"""
    
    def __init__(self, max_iterations: int = 100):
        self.max_iterations = max_iterations
    
    def optimize(self, param_space: Dict[str, List[Any]], 
                objective_function: Callable[[Dict[str, Any]], float]) -> Dict[str, Any]:
        
        best_score = -np.inf
        best_params = {}
        
        logger.info(f"随机搜索: {self.max_iterations}次迭代")
        
        for i in range(self.max_iterations):
            params = {}
            for param_name, values in param_space.items():
                params[param_name] = random.choice(values)
            
            try:
                score = objective_function(params)
                
                if score > best_score:
                    best_score = score
                    best_params = params.copy()
                    
                if (i + 1) % 10 == 0:
                    logger.debug(f"进度: {i+1}/{self.max_iterations}")
                    
            except Exception as e:
                logger.warning(f"参数组合评估失败: {e}")
                continue
        
        return {"best_params": best_params, "best_score": best_score}


class BayesianOptimizer(BaseOptimizer):
    """贝叶斯优化器"""
    
    def __init__(self, max_iterations: int = 100):
        self.max_iterations = max_iterations
    
    def optimize(self, param_space: Dict[str, List[Any]], 
                objective_function: Callable[[Dict[str, Any]], float]) -> Dict[str, Any]:
        try:
            from skopt import gp_minimize
            from skopt.space import Categorical
            from skopt.utils import use_named_args
            
            dimensions = []
            param_names = []
            
            for param_name, values in param_space.items():
                dimensions.append(Categorical(values, name=param_name))
                param_names.append(param_name)
            
            @use_named_args(dimensions=dimensions)
            def objective(**params):
                try:
                    score = objective_function(params)
                    return -score
                except Exception as e:
                    logger.warning(f"贝叶斯优化评估失败: {e}")
                    return 1e6
            
            result = gp_minimize(
                func=objective,
                dimensions=dimensions,
                n_calls=self.max_iterations,
                random_state=42,
                verbose=False
            )
            
            best_params = dict(zip(param_names, result.x))
            best_score = -result.fun
            
            return {"best_params": best_params, "best_score": best_score}
            
        except ImportError:
            logger.warning("skopt未安装，回退到随机搜索")
            return RandomSearchOptimizer(self.max_iterations).optimize(param_space, objective_function)


class GeneticOptimizer(BaseOptimizer):
    """遗传算法优化器"""
    
    def __init__(self, population_size: int = 20, mutation_rate: float = 0.1, max_iterations: int = 100):
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.max_iterations = max_iterations
    
    def optimize(self, param_space: Dict[str, List[Any]], 
                objective_function: Callable[[Dict[str, Any]], float]) -> Dict[str, Any]:
        
        param_names = list(param_space.keys())
        
        # 初始化种群
        population = []
        for _ in range(self.population_size):
            individual = {}
            for param_name, values in param_space.items():
                individual[param_name] = random.choice(values)
            population.append(individual)
        
        best_score = -np.inf
        best_params = {}
        
        logger.info(f"遗传算法: 种群大小={self.population_size}")
        
        for iteration in range(self.max_iterations):
            # 评估种群
            scores = []
            for individual in population:
                try:
                    score = objective_function(individual)
                    scores.append(score)
                except Exception as e:
                    logger.warning(f"个体评估失败: {e}")
                    scores.append(-np.inf)
            
            # 更新最佳结果
            max_score = max(scores)
            if max_score > best_score:
                best_score = max_score
                best_params = population[scores.index(max_score)].copy()
            
            if (iteration + 1) % 10 == 0:
                logger.debug(f"迭代 {iteration+1}/{self.max_iterations}: 最佳分数={best_score:.4f}")
            
            # 选择（简单选择）
            selected_indices = np.argsort(scores)[-self.population_size//2:]
            selected_population = [population[i] for i in selected_indices]
            
            # 交叉和突变
            new_population = []
            while len(new_population) < self.population_size:
                parent1 = random.choice(selected_population)
                parent2 = random.choice(selected_population)
                
                child = parent1.copy()
                
                # 交叉
                if random.random() < 0.7:
                    for param_name in param_names:
                        if random.random() < 0.5:
                            child[param_name] = parent2[param_name]
                
                # 突变
                if random.random() < self.mutation_rate:
                    param_to_mutate = random.choice(param_names)
                    values = param_space[param_to_mutate]
                    child[param_to_mutate] = random.choice(values)
                
                new_population.append(child)
            
            population = new_population[:self.population_size]
        
        return {"best_params": best_params, "best_score": best_score}


# ==================== 增强版AutoOptimizer ====================

class EnhancedAutoOptimizer:
    """增强版自动优化器"""
    
    def __init__(self, config: Dict):
        self.config = config
        
        # 初始化优化器
        self.optimization_methods = {
            "grid_search": GridSearchOptimizer(),
            "random_search": RandomSearchOptimizer(
                max_iterations=config.get("optimization", {}).get("max_iterations", 100)
            ),
            "bayesian": BayesianOptimizer(
                max_iterations=config.get("optimization", {}).get("max_iterations", 100)
            ),
            "genetic": GeneticOptimizer(
                population_size=config.get("strategy_evolution", {}).get("population_size", 20),
                mutation_rate=config.get("strategy_evolution", {}).get("mutation_rate", 0.1),
                max_iterations=config.get("optimization", {}).get("max_iterations", 100)
            )
        }
        
        # 配置
        self.optimization_config = config.get("optimization", {
            "default_method": "bayesian",
            "max_iterations": 100,
            "scoring_metric": "sharpe_ratio"
        })
        
        self.model_update_config = config.get("model_update", {
            "performance_threshold": 0.05,
            "max_models_to_keep": 10
        })
        
        self.strategy_evolution_config = config.get("strategy_evolution", {
            "mutation_rate": 0.1,
            "population_size": 20
        })
        
        self.market_adjustment_config = config.get("market_adjustment", {
            "volatility_threshold": 0.02,
            "trend_threshold": 0.1
        })
        
        # 历史记录
        self.optimization_history: List[OptimizationResult] = []
        self.model_update_history: List[ModelUpdate] = []
        self.strategy_evolution_history: List[StrategyEvolution] = []
        self.market_state_history: List[Dict] = []
        
        logger.info("EnhancedAutoOptimizer初始化完成")
    
    def optimize_parameters(self, 
                          param_space: Dict[str, List[Any]], 
                          objective_function: Callable[[Dict[str, Any]], float],
                          method: Optional[str] = None) -> OptimizationResult:
        """优化参数"""
        if method is None:
            method = self.optimization_config["default_method"]
        
        if method not in self.optimization_methods:
            raise ValueError(f"不支持的优化方法: {method}")
        
        logger.info(f"开始参数优化，方法: {method}")
        start_time = datetime.now()
        
        optimizer = self.optimization_methods[method]
        result = optimizer.optimize(param_space, objective_function)
        
        optimization_time = (datetime.now() - start_time).total_seconds()
        
        # 将字符串方法名映射到枚举值
        method_enum_map = {
            "grid_search": OptimizationMethod.GRID_SEARCH,
            "random_search": OptimizationMethod.RANDOM_SEARCH,
            "bayesian": OptimizationMethod.BAYESIAN_OPTIMIZATION,
            "genetic": OptimizationMethod.GENETIC_ALGORITHM
        }
        
        optimization_result = OptimizationResult(
            best_params=result["best_params"],
            best_score=result["best_score"],
            optimization_time=optimization_time,
            method=method_enum_map[method],
            timestamp=datetime.now()
        )
        
        self.optimization_history.append(optimization_result)
        logger.info(f"参数优化完成，最佳分数: {result['best_score']:.4f}")
        
        return optimization_result
    
    def detect_market_state(self, market_data: pd.DataFrame) -> MarketState:
        """检测市场状态"""
        if len(market_data) < 20:
            return MarketState.SIDEWAYS
        
        # 计算技术指标
        returns = market_data['close'].pct_change().dropna()
        volatility = returns.std() * np.sqrt(252)  # 年化波动率
        
        # 计算趋势强度（使用ADX或简单趋势）
        price_diff = market_data['close'].diff(5).iloc[-1]
        price_range = market_data['high'].max() - market_data['low'].min()
        trend_strength = abs(price_diff) / price_range if price_range > 0 else 0
        
        # 计算市场收益率
        market_return = (market_data['close'].iloc[-1] / market_data['close'].iloc[0] - 1)
        
        # 计算成交量比率
        volume_ratio = market_data['volume'].iloc[-5:].mean() / market_data['volume'].iloc[-20:-5].mean()
        
        # 判断市场状态
        if volatility > self.market_adjustment_config["volatility_threshold"]:
            return MarketState.VOLATILE
        elif trend_strength > self.market_adjustment_config["trend_threshold"]:
            if market_return > 0:
                return MarketState.BULL
            else:
                return MarketState.BEAR
        elif trend_strength > 0.05:
            return MarketState.TRENDING
        else:
            return MarketState.SIDEWAYS
    
    def auto_adjust_strategy(self, strategy: Dict, market_state: MarketState) -> Dict:
        """根据市场状态自动调整策略参数"""
        adjusted_strategy = strategy.copy()
        
        if market_state == MarketState.BULL:
            # 牛市：增加风险暴露，减少对冲
            adjusted_strategy.update({
                "position_size_multiplier": 1.2,
                "stop_loss_width": 0.15,
                "take_profit_width": 0.25,
                "leverage": 1.0,
                "hedge_ratio": 0.1
            })
        elif market_state == MarketState.BEAR:
            # 熊市：减少仓位，增加对冲
            adjusted_strategy.update({
                "position_size_multiplier": 0.6,
                "stop_loss_width": 0.08,
                "take_profit_width": 0.12,
                "leverage": 0.5,
                "hedge_ratio": 0.3
            })
        elif market_state == MarketState.VOLATILE:
            # 高波动：减少仓位，放宽止损
            adjusted_strategy.update({
                "position_size_multiplier": 0.8,
                "stop_loss_width": 0.12,
                "take_profit_width": 0.18,
                "leverage": 0.7,
                "hedge_ratio": 0.2
            })
        elif market_state == MarketState.TRENDING:
            # 趋势市：跟随趋势
            adjusted_strategy.update({
                "position_size_multiplier": 1.1,
                "stop_loss_width": 0.10,
                "take_profit_width": 0.20,
                "leverage": 0.9,
                "hedge_ratio": 0.15
            })
        else:  # SIDEWAYS
            # 震荡市：减少仓位，收紧止损
            adjusted_strategy.update({
                "position_size_multiplier": 0.7,
                "stop_loss_width": 0.05,
                "take_profit_width": 0.08,
                "leverage": 0.6,
                "hedge_ratio": 0.25
            })
        
        logger.info(f"策略根据{market_state.value}市场状态自动调整")
        return adjusted_strategy
    
    def factor_rotation(self, factor_pool: List[Factor], 
                       recent_performance: Dict[str, float],
                       top_n: int = 10) -> List[Factor]:
        """因子轮动：选择近期表现好的因子"""
        if not factor_pool:
            return []
        
        # 计算因子动量（简单使用近期表现）
        for factor in factor_pool:
            factor.performance = recent_performance.get(factor.name, 0)
        
        # 选择top N因子
        selected_factors = sorted(
            factor_pool,
            key=lambda f: f.performance if f.performance is not None else -np.inf,
            reverse=True
        )[:top_n]
        
        # 重新分配权重（基于表现）
        total_performance = sum(f.performance for f in selected_factors if f.performance is not None)
        if total_performance > 0:
            for factor in selected_factors:
                if factor.performance is not None:
                    factor.weight = factor.performance / total_performance
                else:
                    factor.weight = 1.0 / len(selected_factors)
        
        logger.info(f"因子轮动完成，选择了{len(selected_factors)}个因子")
        return selected_factors
    
    def portfolio_rebalance(self, portfolio: Dict[str, float], 
                          target_weights: Dict[str, float],
                          rebalance_threshold: float = 0.05) -> Dict[str, float]:
        """组合再平衡"""
        rebalance_actions = {}
        
        for asset, current_weight in portfolio.items():
            target_weight = target_weights.get(asset, 0)
            
            # 计算偏离度
            deviation = abs(current_weight - target_weight)
            
            if deviation > rebalance_threshold:
                rebalance_actions[asset] = {
                    "current_weight": current_weight,
                    "target_weight": target_weight,
                    "adjustment": target_weight - current_weight
                }
        
        if rebalance_actions:
            logger.info(f"组合再平衡: {len(rebalance_actions)}个资产需要调整")
        
        return rebalance_actions
    
    def update_model(self, 
                    model_id: str,
                    model_type: ModelType,
                    validation_score: float,
                    update_reason: str = "定期更新") -> ModelUpdate:
        """更新模型记录"""
        model_update = ModelUpdate(
            model_id=model_id,
            model_type=model_type,
            validation_score=validation_score,
            update_reason=update_reason,
            timestamp=datetime.now()
        )
        
        self.model_update_history.append(model_update)
        logger.info(f"模型 {model_id} 更新记录已保存，分数: {validation_score:.4f}")
        
        return model_update
    
    def evolve_strategy(self, 
                       strategy_id: str,
                       parent_strategy_id: Optional[str] = None,
                       performance_improvement: float = 0.0) -> StrategyEvolution:
        """进化策略记录"""
        evolution_type = "mutation" if performance_improvement > 0 else "selection"
        
        strategy_evolution = StrategyEvolution(
            strategy_id=f"{strategy_id}_evolved_{datetime.now().strftime('%Y%m%d')}",
            parent_strategy_id=parent_strategy_id,
            evolution_type=evolution_type,
            performance_improvement=performance_improvement,
            timestamp=datetime.now()
        )
        
        self.strategy_evolution_history.append(strategy_evolution)
        logger.info(f"策略 {strategy_id} 进化记录已保存，提升: {performance_improvement:.4f}")
        
        return strategy_evolution
    
    def get_summary(self) -> Dict[str, Any]:
        """获取优化摘要"""
        summary = {
            "optimization": {
                "total": len(self.optimization_history),
                "best_score": max([h.best_score for h in self.optimization_history]) if self.optimization_history else 0,
                "latest_method": self.optimization_history[-1].method.value if self.optimization_history else "none"
            },
            "model_updates": {
                "total": len(self.model_update_history),
                "best_score": max([m.validation_score for m in self.model_update_history]) if self.model_update_history else 0,
                "latest_reason": self.model_update_history[-1].update_reason if self.model_update_history else "none"
            },
            "strategy_evolutions": {
                "total": len(self.strategy_evolution_history),
                "with_improvement": len([s for s in self.strategy_evolution_history if s.performance_improvement > 0]),
                "latest_type": self.strategy_evolution_history[-1].evolution_type if self.strategy_evolution_history else "none"
            },
            "market_states": {
                "total_detections": len(self.market_state_history),
                "latest_state": self.market_state_history[-1]["state"] if self.market_state_history else "unknown"
            }
        }
        
        return summary
    
    def save_state(self, filepath: str):
        """保存状态到文件"""
        state = {
            "optimization_history": [
                {
                    "best_params": h.best_params,
                    "best_score": h.best_score,
                    "optimization_time": h.optimization_time,
                    "method": h.method.value,
                    "timestamp": h.timestamp.isoformat()
                }
                for h in self.optimization_history
            ],
            "model_update_history": [
                {
                    "model_id": m.model_id,
                    "model_type": m.model_type.value,
                    "validation_score": m.validation_score,
                    "update_reason": m.update_reason,
                    "timestamp": m.timestamp.isoformat()
                }
                for m in self.model_update_history
            ],
            "strategy_evolution_history": [
                {
                    "strategy_id": s.strategy_id,
                    "parent_strategy_id": s.parent_strategy_id,
                    "evolution_type": s.evolution_type,
                    "performance_improvement": s.performance_improvement,
                    "timestamp": s.timestamp.isoformat()
                }
                for s in self.strategy_evolution_history
            ],
            "market_state_history": self.market_state_history,
            "config": self.config
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(state, f)
        
        logger.info(f"状态已保存到 {filepath}")
    
    def load_state(self, filepath: str):
        """从文件加载状态"""
        try:
            with open(filepath, 'rb') as f:
                state = pickle.load(f)
            
            # 恢复优化历史
            self.optimization_history = []
            for h in state.get("optimization_history", []):
                self.optimization_history.append(OptimizationResult(
                    best_params=h["best_params"],
                    best_score=h["best_score"],
                    optimization_time=h["optimization_time"],
                    method=OptimizationMethod(h["method"]),
                    timestamp=datetime.fromisoformat(h["timestamp"])
                ))
            
            # 恢复模型更新历史
            self.model_update_history = []
            for m in state.get("model_update_history", []):
                self.model_update_history.append(ModelUpdate(
                    model_id=m["model_id"],
                    model_type=ModelType(m["model_type"]),
                    validation_score=m["validation_score"],
                    update_reason=m["update_reason"],
                    timestamp=datetime.fromisoformat(m["timestamp"])
                ))
            
            # 恢复策略进化历史
            self.strategy_evolution_history = []
            for s in state.get("strategy_evolution_history", []):
                self.strategy_evolution_history.append(StrategyEvolution(
                    strategy_id=s["strategy_id"],
                    parent_strategy_id=s["parent_strategy_id"],
                    evolution_type=s["evolution_type"],
                    performance_improvement=s["performance_improvement"],
                    timestamp=datetime.fromisoformat(s["timestamp"])
                ))
            
            # 恢复市场状态历史
            self.market_state_history = state.get("market_state_history", [])
            
            logger.info(f"状态已从 {filepath} 加载")
            
        except Exception as e:
            logger.error(f"加载状态失败: {e}")


# ==================== 测试函数 ====================

def test_enhanced_auto_optimizer():
    """测试增强版自动优化器"""
    print("测试增强版自动优化器...")
    
    # 创建配置
    config = {
        "optimization": {
            "default_method": "bayesian",
            "max_iterations": 50
        },
        "model_update": {
            "performance_threshold": 0.05
        },
        "strategy_evolution": {
            "mutation_rate": 0.1,
            "population_size": 20
        },
        "market_adjustment": {
            "volatility_threshold": 0.02,
            "trend_threshold": 0.1
        }
    }
    
    # 创建优化器
    optimizer = EnhancedAutoOptimizer(config)
    
    # 测试1: 参数优化
    def objective_function(params):
        # 简单的目标函数：最大化 -(x-0.5)^2 - (y-0.5)^2
        x = params.get("x", 0)
        y = params.get("y", 0)
        return -(x-0.5)**2 - (y-0.5)**2
    
    param_space = {
        "x": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
        "y": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
    }
    
    result = optimizer.optimize_parameters(param_space, objective_function, method="random_search")
    print(f"优化结果: 最佳参数={result.best_params}, 最佳分数={result.best_score:.4f}")
    
    # 测试2: 市场状态检测
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
    market_data = pd.DataFrame({
        'open': np.random.randn(100).cumsum() + 100,
        'high': np.random.randn(100).cumsum() + 102,
        'low': np.random.randn(100).cumsum() + 98,
        'close': np.random.randn(100).cumsum() + 100,
        'volume': np.random.randint(1000, 10000, 100)
    }, index=dates)
    
    market_state = optimizer.detect_market_state(market_data)
    print(f"检测到的市场状态: {market_state.value}")
    
    # 测试3: 策略自动调整
    strategy = {
        "position_size_multiplier": 1.0,
        "stop_loss_width": 0.10,
        "take_profit_width": 0.20,
        "leverage": 1.0,
        "hedge_ratio": 0.0
    }
    
    adjusted_strategy = optimizer.auto_adjust_strategy(strategy, market_state)
    print(f"调整后的策略: {adjusted_strategy}")
    
    # 测试4: 因子轮动
    factor_pool = [
        Factor(name="momentum_5d", expression="close/close.shift(5)-1"),
        Factor(name="volatility_20d", expression="close.rolling(20).std()"),
        Factor(name="rsi_14", expression="100 - 100/(1+RSI)"),
        Factor(name="macd", expression="EMA(12)-EMA(26)"),
        Factor(name="bollinger_width", expression="(upper_band-lower_band)/middle_band")
    ]
    
    recent_performance = {
        "momentum_5d": 0.85,
        "volatility_20d": 0.72,
        "rsi_14": 0.68,
        "macd": 0.91,
        "bollinger_width": 0.55
    }
    
    selected_factors = optimizer.factor_rotation(factor_pool, recent_performance, top_n=3)
    print(f"选择的因子: {[f.name for f in selected_factors]}")
    print(f"因子权重: {[f.weight for f in selected_factors]}")
    
    # 测试5: 组合再平衡
    portfolio = {"stock_A": 0.35, "stock_B": 0.40, "stock_C": 0.25}
    target_weights = {"stock_A": 0.30, "stock_B": 0.35, "stock_C": 0.35}
    
    rebalance_actions = optimizer.portfolio_rebalance(portfolio, target_weights, 0.03)
    print(f"再平衡操作: {rebalance_actions}")
    
    # 测试6: 模型更新和策略进化
    model_update = optimizer.update_model(
        model_id="xgboost_model_001",
        model_type=ModelType.XGBOOST,
        validation_score=0.92,
        update_reason="性能提升"
    )
    print(f"模型更新: {model_update.model_id}, 分数={model_update.validation_score:.4f}")
    
    strategy_evolution = optimizer.evolve_strategy(
        strategy_id="momentum_strategy_v1",
        parent_strategy_id="momentum_strategy_v0",
        performance_improvement=0.15
    )
    print(f"策略进化: {strategy_evolution.strategy_id}, 提升={strategy_evolution.performance_improvement:.4f}")
    
    # 获取摘要
    summary = optimizer.get_summary()
    print(f"优化摘要: {summary}")
    
    # 保存状态
    optimizer.save_state("test_enhanced_optimizer_state.pkl")
    
    print("增强版自动优化器测试完成！")


if __name__ == "__main__":
    test_enhanced_auto_optimizer()