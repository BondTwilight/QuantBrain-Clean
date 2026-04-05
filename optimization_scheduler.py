"""
优化调度器 (OptimizationScheduler)
负责协调自动优化模块、模型更新器和策略进化器的运行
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
import schedule
import asyncio


@dataclass
class SchedulerConfig:
    """调度器配置"""
    optimization_interval_hours: int = 24
    model_update_interval_hours: int = 168  # 每周
    strategy_evolution_interval_hours: int = 336  # 每两周
    max_concurrent_tasks: int = 3
    enable_adaptive_scheduling: bool = True
    performance_threshold: float = 0.05  # 5%性能提升阈值
    max_cycle_duration_hours: int = 6  # 最大周期持续时间
    enable_auto_recovery: bool = True
    log_level: str = "INFO"
    data_retention_days: int = 30


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 导入其他模块
try:
    from enhanced_auto_optimizer import EnhancedAutoOptimizer, OptimizationResult, MarketState, Factor
    from model_updater import ModelUpdater, ModelVersion, ModelPerformance, UpdateTrigger
    from strategy_evolver import StrategyEvolver, StrategyChromosome, StrategyType, StrategyPerformance
except ImportError:
    logger.warning("部分模块导入失败，使用简化版本")
    
    # 简化版本定义
    class OptimizationResult:
        def __init__(self, best_params, best_score, optimization_time, method, timestamp):
            self.best_params = best_params
            self.best_score = best_score
            self.optimization_time = optimization_time
            self.method = method
            self.timestamp = timestamp
    
    class MarketState(Enum):
        BULL = "bull"
        BEAR = "bear"
        VOLATILE = "volatile"
        SIDEWAYS = "sideways"
        TRENDING = "trending"
    
    class Factor:
        def __init__(self, name, expression, weight=1.0, performance=None):
            self.name = name
            self.expression = expression
            self.weight = weight
            self.performance = performance
    
    class ModelVersion:
        def __init__(self, model_id, version, model_type, training_data_range, validation_score, features, hyperparameters, created_at):
            self.model_id = model_id
            self.version = version
            self.model_type = model_type
            self.training_data_range = training_data_range
            self.validation_score = validation_score
            self.features = features
            self.hyperparameters = hyperparameters
            self.created_at = created_at
    
    class StrategyChromosome:
        def __init__(self, strategy_id, genes, strategy_type, fitness=0.0):
            self.strategy_id = strategy_id
            self.genes = genes
            self.strategy_type = strategy_type
            self.fitness = fitness
    
    class StrategyType(Enum):
        MOMENTUM = "momentum"
        MEAN_REVERSION = "mean_reversion"
        BREAKOUT = "breakout"
        PAIRS_TRADING = "pairs_trading"
        ARBITRAGE = "arbitrage"
        MACHINE_LEARNING = "machine_learning"


class OptimizationTaskType(Enum):
    """优化任务类型"""
    PARAMETER_OPTIMIZATION = "parameter_optimization"  # 参数优化
    MODEL_UPDATE = "model_update"  # 模型更新
    STRATEGY_EVOLUTION = "strategy_evolution"  # 策略进化
    FACTOR_ROTATION = "factor_rotation"  # 因子轮动
    PORTFOLIO_REBALANCE = "portfolio_rebalance"  # 组合再平衡


class OptimizationPriority(Enum):
    """优化优先级"""
    CRITICAL = "critical"  # 关键：立即执行
    HIGH = "high"  # 高：尽快执行
    NORMAL = "normal"  # 正常：按计划执行
    LOW = "low"  # 低：空闲时执行


@dataclass
class OptimizationTask:
    """优化任务"""
    task_id: str
    task_type: OptimizationTaskType
    priority: OptimizationPriority
    target_id: str  # 策略ID、模型ID等
    parameters: Dict[str, Any]
    scheduled_time: datetime
    max_duration: int = 3600  # 最大执行时间（秒）
    created_at: datetime = None
    status: str = "pending"  # pending, running, completed, failed, cancelled
    result: Optional[Any] = None
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


@dataclass
class OptimizationSchedule:
    """优化调度计划"""
    schedule_id: str
    task_type: OptimizationTaskType
    cron_expression: str  # cron表达式，如 "0 2 * * *" 表示每天凌晨2点
    target_ids: List[str]
    parameters: Dict[str, Any]
    enabled: bool = True
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None


@dataclass
class OptimizationCycleResult:
    """优化周期结果"""
    cycle_id: str
    start_time: datetime
    end_time: datetime
    tasks_executed: List[OptimizationTask]
    performance_improvements: Dict[str, float]  # 策略ID -> 性能提升
    new_models_created: List[str]
    new_strategies_created: List[str]
    errors: List[str]
    summary: str


class OptimizationScheduler:
    """优化调度器"""
    
    def __init__(self, config: Dict):
        self.config = config
        
        # 初始化组件
        self.auto_optimizer = EnhancedAutoOptimizer(config.get("optimization", {}))
        self.model_updater = ModelUpdater(config.get("model_update", {}))
        self.strategy_evolver = StrategyEvolver(config.get("strategy_evolution", {}))
        
        # 任务队列
        self.task_queue: List[OptimizationTask] = []
        self.completed_tasks: List[OptimizationTask] = []
        self.failed_tasks: List[OptimizationTask] = []
        
        # 调度计划
        self.schedules: Dict[str, OptimizationSchedule] = {}
        
        # 状态
        self.is_running = False
        self.current_cycle_id = None
        self.cycle_results: List[OptimizationCycleResult] = []
        
        # 线程控制
        self.scheduler_thread = None
        self.stop_event = threading.Event()
        
        # 加载默认调度计划
        self._load_default_schedules()
        
        logger.info("优化调度器初始化完成")
    
    def _load_default_schedules(self):
        """加载默认调度计划"""
        default_schedules = [
            OptimizationSchedule(
                schedule_id="daily_param_optimization",
                task_type=OptimizationTaskType.PARAMETER_OPTIMIZATION,
                cron_expression="0 2 * * *",  # 每天凌晨2点
                target_ids=["all_active_strategies"],
                parameters={"method": "bayesian", "max_iterations": 50},
                enabled=True
            ),
            OptimizationSchedule(
                schedule_id="weekly_model_update",
                task_type=OptimizationTaskType.MODEL_UPDATE,
                cron_expression="0 3 * * 0",  # 每周日凌晨3点
                target_ids=["all_active_models"],
                parameters={"trigger": "scheduled", "force_retrain": False},
                enabled=True
            ),
            OptimizationSchedule(
                schedule_id="monthly_strategy_evolution",
                task_type=OptimizationTaskType.STRATEGY_EVOLUTION,
                cron_expression="0 4 1 * *",  # 每月1日凌晨4点
                target_ids=["all_strategies"],
                parameters={"generations": 20, "population_size": 50},
                enabled=True
            ),
            OptimizationSchedule(
                schedule_id="weekly_factor_rotation",
                task_type=OptimizationTaskType.FACTOR_ROTATION,
                cron_expression="0 5 * * 0",  # 每周日凌晨5点
                target_ids=["factor_pool"],
                parameters={"top_n": 10, "lookback_period": 20},
                enabled=True
            )
        ]
        
        for schedule in default_schedules:
            self.schedules[schedule.schedule_id] = schedule
        
        logger.info(f"加载了 {len(default_schedules)} 个默认调度计划")
    
    def add_task(self, task: OptimizationTask) -> str:
        """添加优化任务到队列"""
        self.task_queue.append(task)
        self.task_queue.sort(key=lambda t: (
            t.priority.value if isinstance(t.priority, OptimizationPriority) else t.priority,
            t.scheduled_time
        ))
        
        logger.info(f"添加任务: {task.task_id} ({task.task_type.value}), 优先级: {task.priority.value}")
        return task.task_id
    
    def create_parameter_optimization_task(self, strategy_id: str, param_space: Dict, 
                                         priority: OptimizationPriority = OptimizationPriority.NORMAL,
                                         scheduled_time: Optional[datetime] = None) -> str:
        """创建参数优化任务"""
        if scheduled_time is None:
            scheduled_time = datetime.now() + timedelta(minutes=5)
        
        task_id = f"param_opt_{strategy_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        task = OptimizationTask(
            task_id=task_id,
            task_type=OptimizationTaskType.PARAMETER_OPTIMIZATION,
            priority=priority,
            target_id=strategy_id,
            parameters={
                "param_space": param_space,
                "method": "bayesian",
                "max_iterations": 100,
                "objective": "sharpe_ratio"
            },
            scheduled_time=scheduled_time,
            max_duration=1800  # 30分钟
        )
        
        return self.add_task(task)
    
    def create_model_update_task(self, model_id: str, trigger: str = "scheduled",
                               priority: OptimizationPriority = OptimizationPriority.NORMAL,
                               scheduled_time: Optional[datetime] = None) -> str:
        """创建模型更新任务"""
        if scheduled_time is None:
            scheduled_time = datetime.now() + timedelta(minutes=10)
        
        task_id = f"model_update_{model_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        task = OptimizationTask(
            task_id=task_id,
            task_type=OptimizationTaskType.MODEL_UPDATE,
            priority=priority,
            target_id=model_id,
            parameters={
                "trigger": trigger,
                "force_retrain": False,
                "validation_split": 0.2
            },
            scheduled_time=scheduled_time,
            max_duration=3600  # 1小时
        )
        
        return self.add_task(task)
    
    def create_strategy_evolution_task(self, strategy_type: StrategyType, market_data: pd.DataFrame,
                                     priority: OptimizationPriority = OptimizationPriority.NORMAL,
                                     scheduled_time: Optional[datetime] = None) -> str:
        """创建策略进化任务"""
        if scheduled_time is None:
            scheduled_time = datetime.now() + timedelta(minutes=15)
        
        task_id = f"strategy_evo_{strategy_type.value}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        task = OptimizationTask(
            task_id=task_id,
            task_type=OptimizationTaskType.STRATEGY_EVOLUTION,
            priority=priority,
            target_id=strategy_type.value,
            parameters={
                "strategy_type": strategy_type,
                "market_data_path": None,  # 实际使用时需要传入数据路径
                "generations": 30,
                "population_size": 100
            },
            scheduled_time=scheduled_time,
            max_duration=7200  # 2小时
        )
        
        return self.add_task(task)
    
    def _execute_parameter_optimization(self, task: OptimizationTask) -> OptimizationResult:
        """执行参数优化任务"""
        logger.info(f"开始执行参数优化任务: {task.task_id}")
        
        try:
            # 这里需要实际的策略对象和数据
            # 简化版本：模拟优化过程
            time.sleep(2)  # 模拟优化时间
            
            result = OptimizationResult(
                best_params={"param1": 0.5, "param2": 20, "param3": True},
                best_score=0.85,
                optimization_time=120.5,
                method="bayesian_optimization",
                timestamp=datetime.now()
            )
            
            logger.info(f"参数优化完成: 最佳分数={result.best_score:.4f}")
            return result
            
        except Exception as e:
            logger.error(f"参数优化失败: {str(e)}")
            raise
    
    def _execute_model_update(self, task: OptimizationTask) -> ModelVersion:
        """执行模型更新任务"""
        logger.info(f"开始执行模型更新任务: {task.task_id}")
        
        try:
            # 这里需要实际的模型和数据
            # 简化版本：模拟更新过程
            time.sleep(3)  # 模拟更新时间
            
            result = ModelVersion(
                model_id=task.target_id,
                version=f"v{datetime.now().strftime('%Y%m%d_%H%M')}",
                model_type="xgboost",
                training_data_range=(datetime.now() - timedelta(days=30), datetime.now()),
                validation_score=0.78,
                features=["feature1", "feature2", "feature3"],
                hyperparameters={"n_estimators": 100, "max_depth": 5},
                created_at=datetime.now()
            )
            
            logger.info(f"模型更新完成: 验证分数={result.validation_score:.4f}")
            return result
            
        except Exception as e:
            logger.error(f"模型更新失败: {str(e)}")
            raise
    
    def _execute_strategy_evolution(self, task: OptimizationTask) -> StrategyChromosome:
        """执行策略进化任务"""
        logger.info(f"开始执行策略进化任务: {task.task_id}")
        
        try:
            # 这里需要实际的市场数据和进化器
            # 简化版本：模拟进化过程
            time.sleep(5)  # 模拟进化时间
            
            result = StrategyChromosome(
                strategy_id=f"strategy_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                genes={"param1": 0.6, "param2": 25, "param3": False},
                strategy_type=StrategyType.MOMENTUM,
                fitness=0.92
            )
            
            logger.info(f"策略进化完成: 适应度={result.fitness:.4f}")
            return result
            
        except Exception as e:
            logger.error(f"策略进化失败: {str(e)}")
            raise
    
    def _execute_task(self, task: OptimizationTask) -> Any:
        """执行单个任务"""
        task.status = "running"
        start_time = datetime.now()
        
        try:
            if task.task_type == OptimizationTaskType.PARAMETER_OPTIMIZATION:
                result = self._execute_parameter_optimization(task)
            elif task.task_type == OptimizationTaskType.MODEL_UPDATE:
                result = self._execute_model_update(task)
            elif task.task_type == OptimizationTaskType.STRATEGY_EVOLUTION:
                result = self._execute_strategy_evolution(task)
            elif task.task_type == OptimizationTaskType.FACTOR_ROTATION:
                # 因子轮动任务
                result = self.auto_optimizer.factor_rotation([], {})
            elif task.task_type == OptimizationTaskType.PORTFOLIO_REBALANCE:
                # 组合再平衡任务
                result = {"rebalanced": True, "timestamp": datetime.now()}
            else:
                raise ValueError(f"未知的任务类型: {task.task_type}")
            
            task.status = "completed"
            task.result = result
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"任务 {task.task_id} 执行完成，耗时: {execution_time:.2f}秒")
            
            return result
            
        except Exception as e:
            task.status = "failed"
            task.error_message = str(e)
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"任务 {task.task_id} 执行失败，耗时: {execution_time:.2f}秒，错误: {str(e)}")
            
            # 将失败任务移到失败队列
            self.failed_tasks.append(task)
            raise
    
    def run_optimization_cycle(self) -> OptimizationCycleResult:
        """运行一个优化周期"""
        cycle_id = f"cycle_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.current_cycle_id = cycle_id
        
        start_time = datetime.now()
        logger.info(f"开始优化周期: {cycle_id}")
        
        tasks_executed = []
        performance_improvements = {}
        new_models_created = []
        new_strategies_created = []
        errors = []
        
        # 执行所有计划任务
        for schedule_id, schedule in self.schedules.items():
            if not schedule.enabled:
                continue
            
            # 检查是否应该执行
            if schedule.last_run and schedule.next_run:
                if datetime.now() < schedule.next_run:
                    continue
            
            # 为每个目标创建任务
            for target_id in schedule.target_ids:
                task = OptimizationTask(
                    task_id=f"{schedule_id}_{target_id}_{datetime.now().strftime('%H%M%S')}",
                    task_type=schedule.task_type,
                    priority=OptimizationPriority.NORMAL,
                    target_id=target_id,
                    parameters=schedule.parameters,
                    scheduled_time=datetime.now(),
                    max_duration=1800
                )
                
                try:
                    result = self._execute_task(task)
                    tasks_executed.append(task)
                    
                    # 记录结果
                    if schedule.task_type == OptimizationTaskType.MODEL_UPDATE:
                        new_models_created.append(target_id)
                    elif schedule.task_type == OptimizationTaskType.STRATEGY_EVOLUTION:
                        new_strategies_created.append(target_id)
                    
                except Exception as e:
                    errors.append(f"任务 {task.task_id} 失败: {str(e)}")
        
        # 执行高优先级任务
        high_priority_tasks = [t for t in self.task_queue 
                              if t.priority in [OptimizationPriority.CRITICAL, OptimizationPriority.HIGH]
                              and t.status == "pending"]
        
        for task in high_priority_tasks[:5]:  # 每次最多执行5个高优先级任务
            try:
                result = self._execute_task(task)
                tasks_executed.append(task)
                self.task_queue.remove(task)
                self.completed_tasks.append(task)
                
            except Exception as e:
                errors.append(f"高优先级任务 {task.task_id} 失败: {str(e)}")
        
        end_time = datetime.now()
        cycle_duration = (end_time - start_time).total_seconds()
        
        # 创建周期结果
        cycle_result = OptimizationCycleResult(
            cycle_id=cycle_id,
            start_time=start_time,
            end_time=end_time,
            tasks_executed=tasks_executed,
            performance_improvements=performance_improvements,
            new_models_created=new_models_created,
            new_strategies_created=new_strategies_created,
            errors=errors,
            summary=f"优化周期完成，执行了 {len(tasks_executed)} 个任务，耗时 {cycle_duration:.2f} 秒"
        )
        
        self.cycle_results.append(cycle_result)
        logger.info(f"优化周期 {cycle_id} 完成: {cycle_result.summary}")
        
        return cycle_result
    
    def start_scheduler(self, interval_minutes: int = 60):
        """启动调度器"""
        if self.is_running:
            logger.warning("调度器已经在运行")
            return
        
        self.is_running = True
        self.stop_event.clear()
        
        def scheduler_loop():
            logger.info(f"调度器启动，检查间隔: {interval_minutes}分钟")
            
            while not self.stop_event.is_set():
                try:
                    # 运行优化周期
                    cycle_result = self.run_optimization_cycle()
                    
                    # 等待下一个周期
                    self.stop_event.wait(interval_minutes * 60)
                    
                except Exception as e:
                    logger.error(f"调度器循环错误: {str(e)}")
                    time.sleep(60)  # 出错后等待1分钟
        
        self.scheduler_thread = threading.Thread(target=scheduler_loop, daemon=True)
        self.scheduler_thread.start()
        
        logger.info("调度器已启动")
    
    def stop_scheduler(self):
        """停止调度器"""
        if not self.is_running:
            logger.warning("调度器未运行")
            return
        
        self.stop_event.set()
        self.is_running = False
        
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=10)
        
        logger.info("调度器已停止")
    
    def get_status(self) -> Dict:
        """获取调度器状态"""
        return {
            "is_running": self.is_running,
            "current_cycle_id": self.current_cycle_id,
            "task_queue_size": len(self.task_queue),
            "completed_tasks": len(self.completed_tasks),
            "failed_tasks": len(self.failed_tasks),
            "active_schedules": len([s for s in self.schedules.values() if s.enabled]),
            "last_cycle_result": self.cycle_results[-1].summary if self.cycle_results else None
        }
    
    def save_state(self, filepath: str):
        """保存调度器状态"""
        state = {
            "task_queue": self.task_queue,
            "completed_tasks": self.completed_tasks,
            "failed_tasks": self.failed_tasks,
            "schedules": self.schedules,
            "cycle_results": self.cycle_results,
            "current_cycle_id": self.current_cycle_id
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(state, f)
        
        logger.info(f"调度器状态已保存到: {filepath}")
    
    def load_state(self, filepath: str):
        """加载调度器状态"""
        try:
            with open(filepath, 'rb') as f:
                state = pickle.load(f)
            
            self.task_queue = state.get("task_queue", [])
            self.completed_tasks = state.get("completed_tasks", [])
            self.failed_tasks = state.get("failed_tasks", [])
            self.schedules = state.get("schedules", {})
            self.cycle_results = state.get("cycle_results", [])
            self.current_cycle_id = state.get("current_cycle_id")
            
            logger.info(f"调度器状态已从 {filepath} 加载")
            
        except Exception as e:
            logger.error(f"加载调度器状态失败: {str(e)}")


def test_optimization_scheduler():
    """测试优化调度器"""
    print("=== 测试优化调度器 ===")
    
    # 创建配置
    config = {
        "optimization": {
            "default_method": "bayesian",
            "max_iterations": 100
        },
        "model_update": {
            "performance_threshold": 0.05,
            "retrain_frequency": "weekly"
        },
        "strategy_evolution": {
            "population_size": 50,
            "max_generations": 30
        }
    }
    
    # 创建调度器
    scheduler = OptimizationScheduler(config)
    
    # 添加一些测试任务
    task1_id = scheduler.create_parameter_optimization_task(
        strategy_id="momentum_strategy_001",
        param_space={"window": [5, 10, 20, 30], "threshold": [0.01, 0.02, 0.03]},
        priority=OptimizationPriority.HIGH
    )
    
    task2_id = scheduler.create_model_update_task(
        model_id="xgboost_model_001",
        trigger="scheduled",
        priority=OptimizationPriority.NORMAL
    )
    
    task3_id = scheduler.create_strategy_evolution_task(
        strategy_type=StrategyType.MOMENTUM,
        market_data=pd.DataFrame(),  # 空数据，仅测试
        priority=OptimizationPriority.LOW
    )
    
    print(f"创建了3个测试任务: {task1_id}, {task2_id}, {task3_id}")
    
    # 运行一个优化周期
    print("\n运行优化周期...")
    cycle_result = scheduler.run_optimization_cycle()
    
    print(f"周期结果: {cycle_result.summary}")
    print(f"执行了 {len(cycle_result.tasks_executed)} 个任务")
    print(f"创建了 {len(cycle_result.new_models_created)} 个新模型")
    print(f"创建了 {len(cycle_result.new_strategies_created)} 个新策略")
    
    if cycle_result.errors:
        print(f"错误: {cycle_result.errors}")
    
    # 获取状态
    status = scheduler.get_status()
    print(f"\n调度器状态:")
    print(f"  运行中: {status['is_running']}")
    print(f"  任务队列大小: {status['task_queue_size']}")
    print(f"  已完成任务: {status['completed_tasks']}")
    print(f"  失败任务: {status['failed_tasks']}")
    print(f"  活跃调度计划: {status['active_schedules']}")
    
    # 保存状态
    scheduler.save_state("test_scheduler_state.pkl")
    print("\n调度器状态已保存")
    
    return scheduler


if __name__ == "__main__":
    # 运行测试
    scheduler = test_optimization_scheduler()
    print("\n优化调度器测试完成！")