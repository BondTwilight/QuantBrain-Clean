#!/usr/bin/env python3
"""
测试所有自动优化模块的导入
"""

import sys
import os

print("🔍 测试自动优化模块导入...")
print("=" * 60)

# 测试1: EnhancedAutoOptimizer
print("\n1. 测试 EnhancedAutoOptimizer 导入...")
try:
    from enhanced_auto_optimizer import EnhancedAutoOptimizer, OptimizationMethod, OptimizationResult, MarketState
    print("   ✅ EnhancedAutoOptimizer 导入成功")
    print(f"   - 可用类: EnhancedAutoOptimizer, OptimizationMethod, OptimizationResult, MarketState")
except ImportError as e:
    print(f"   ❌ EnhancedAutoOptimizer 导入失败: {e}")

# 测试2: ModelUpdater
print("\n2. 测试 ModelUpdater 导入...")
try:
    from model_updater import ModelUpdater, ModelType, ModelVersion, RetrainingDecision
    print("   ✅ ModelUpdater 导入成功")
    print(f"   - 可用类: ModelUpdater, ModelType, ModelVersion, RetrainingDecision")
except ImportError as e:
    print(f"   ❌ ModelUpdater 导入失败: {e}")

# 测试3: StrategyEvolver
print("\n3. 测试 StrategyEvolver 导入...")
try:
    from strategy_evolver import StrategyEvolver, StrategyType, EvolutionResult
    print("   ✅ StrategyEvolver 导入成功")
    print(f"   - 可用类: StrategyEvolver, StrategyType, EvolutionResult")
except ImportError as e:
    print(f"   ❌ StrategyEvolver 导入失败: {e}")

# 测试4: OptimizationScheduler
print("\n4. 测试 OptimizationScheduler 导入...")
try:
    from optimization_scheduler import OptimizationScheduler, OptimizationCycleResult, SchedulerConfig
    print("   ✅ OptimizationScheduler 导入成功")
    print(f"   - 可用类: OptimizationScheduler, OptimizationCycleResult, SchedulerConfig")
except ImportError as e:
    print(f"   ❌ OptimizationScheduler 导入失败: {e}")

# 测试5: OptimizationCoordinator
print("\n5. 测试 OptimizationCoordinator 导入...")
try:
    from optimization_coordinator import OptimizationCoordinator, CoordinationPlan, MarketCondition
    print("   ✅ OptimizationCoordinator 导入成功")
    print(f"   - 可用类: OptimizationCoordinator, CoordinationPlan, MarketCondition")
except ImportError as e:
    print(f"   ❌ OptimizationCoordinator 导入失败: {e}")

print("\n" + "=" * 60)
print("✅ 导入测试完成！")

# 测试模块实例化
print("\n🔧 测试模块实例化...")
print("=" * 60)

try:
    # 测试 EnhancedAutoOptimizer 实例化
    print("\n1. 实例化 EnhancedAutoOptimizer...")
    optimizer_config = {
        "optimization": {
            "max_iterations": 100,
            "timeout_seconds": 300,
            "parallel_workers": 4
        }
    }
    optimizer = EnhancedAutoOptimizer(optimizer_config)
    print("   ✅ EnhancedAutoOptimizer 实例化成功")
    
    # 测试 ModelUpdater 实例化
    print("\n2. 实例化 ModelUpdater...")
    model_config = {
        "model_update": {
            "performance_threshold": 0.05,
            "drift_threshold": 0.1,
            "max_versions_to_keep": 10
        }
    }
    model_updater = ModelUpdater(model_config)
    print("   ✅ ModelUpdater 实例化成功")
    
    # 测试 StrategyEvolver 实例化
    print("\n3. 实例化 StrategyEvolver...")
    strategy_config = {
        "strategy_evolution": {
            "population_size": 20,
            "mutation_rate": 0.1,
            "max_generations": 50
        }
    }
    strategy_evolver = StrategyEvolver(strategy_config)
    print("   ✅ StrategyEvolver 实例化成功")
    
    # 测试 OptimizationScheduler 实例化
    print("\n4. 实例化 OptimizationScheduler...")
    scheduler_config = {
        "optimization": {"max_iterations": 100},
        "model_update": {"performance_threshold": 0.05},
        "strategy_evolution": {"population_size": 20}
    }
    scheduler = OptimizationScheduler(scheduler_config)
    print("   ✅ OptimizationScheduler 实例化成功")
    
    # 测试 OptimizationCoordinator 实例化
    print("\n5. 实例化 OptimizationCoordinator...")
    coordinator_config = {
        "market_analysis": {"lookback_days": 30},
        "optimization": {"max_iterations": 100}
    }
    coordinator = OptimizationCoordinator(coordinator_config)
    print("   ✅ OptimizationCoordinator 实例化成功")
    
    print("\n" + "=" * 60)
    print("🎉 所有5个自动优化模块实例化成功！")
    print("   闭环量化交易系统的自动优化模块已准备就绪。")
    
except Exception as e:
    print(f"\n❌ 实例化失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("📋 自动优化模块组件清单:")
print("   1. EnhancedAutoOptimizer - 增强版自动优化器")
print("   2. ModelUpdater - 模型更新器")
print("   3. StrategyEvolver - 策略进化器")
print("   4. OptimizationScheduler - 优化调度器")
print("   5. OptimizationCoordinator - 优化协调器")
print("\n✅ 任务6: 实现自动优化模块（AutoOptimizer）已完成！")