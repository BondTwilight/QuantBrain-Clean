#!/usr/bin/env python3
"""
QuantBrain 对话式工作流集成测试
验证核心功能是否可通过对话模式正常执行
"""

import sys
import json
import traceback
from datetime import datetime

def test_imports():
    """测试核心模块导入"""
    print("=" * 60)
    print("🔬 QuantBrain 对话式工作流集成测试")
    print("=" * 60)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    results = {}
    
    # 1. 测试基础依赖
    print("📦 [1/5] 测试基础依赖...")
    try:
        import pandas as pd
        import numpy as np
        results['pandas'] = f"pandas {pd.__version__} ✅"
        results['numpy'] = f"numpy {np.__version__} ✅"
        print(f"  pandas {pd.__version__} ✅")
        print(f"  numpy {np.__version__} ✅")
    except ImportError as e:
        results['pandas'] = f"❌ {e}"
        print(f"  ❌ {e}")
    
    # 2. 测试可视化
    print("\n📊 [2/5] 测试可视化模块...")
    try:
        import plotly.graph_objects as go
        results['plotly'] = "plotly ✅"
        print(f"  plotly ✅")
    except ImportError as e:
        results['plotly'] = f"❌ {e}"
        print(f"  ❌ {e}")
    
    try:
        import matplotlib
        matplotlib.use('Agg')  # 无头模式
        results['matplotlib'] = "matplotlib ✅"
        print(f"  matplotlib ✅")
    except ImportError as e:
        results['matplotlib'] = f"❌ {e}"
        print(f"  ❌ {e}")
    
    # 3. 测试数据源
    print("\n📡 [3/5] 测试数据源模块...")
    try:
        import akshare as ak
        results['akshare'] = f"akshare ✅"
        print(f"  akshare ✅")
    except ImportError as e:
        results['akshare'] = f"❌ {e}"
        print(f"  ❌ {e}")
    
    try:
        import baostock as bs
        results['baostock'] = "baostock ✅"
        print(f"  baostock ✅")
    except ImportError as e:
        results['baostock'] = f"❌ {e}"
        print(f"  ❌ {e}")
    
    # 4. 测试 AlphaForge 核心模块
    print("\n🧬 [4/5] 测试 AlphaForge 核心模块...")
    quant_project = r"c:\Users\Twilight\WorkBuddy\20260402202410\QuantAnalyzer\quant-analyzer"
    
    core_modules = [
        ("FactorEngine", "core.alphaforge.factor_engine"),
        ("GeneticProgrammer", "core.alphaforge.genetic_programming"),
        ("FactorAnalyzer", "core.alphaforge.factor_analyzer"),
        ("StrategyEnsemble", "core.alphaforge.strategy_ensemble"),
        ("EvolutionScheduler", "core.alphaforge.auto_scheduler"),
    ]
    
    for name, module_path in core_modules:
        try:
            sys.path.insert(0, quant_project)
            mod = __import__(module_path, fromlist=[name])
            cls = getattr(mod, name)
            results[name] = f"{name} ✅"
            print(f"  {name} ✅")
        except Exception as e:
            results[name] = f"❌ {e}"
            print(f"  {name} ❌ ({type(e).__name__}: {str(e)[:60]})")
    
    # 5. 测试 Skill 配置
    print("\n⚙️ [5/5] 测试 Skill 配置...")
    skill_path = r"c:\Users\Twilight\WorkBuddy\20260404233303\.workbuddy\skills\SKILL.md"
    try:
        with open(skill_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查关键指令
        required_sections = [
            "因子进化", "投资分析", "行情数据查询",
            "每日量化计划", "市场扫描", "策略回测评估"
        ]
        
        found = [s for s in required_sections if s in content]
        missing = [s for s in required_sections if s not in content]
        
        if missing:
            results['skill'] = f"⚠️ 缺少 {len(missing)} 个指令: {', '.join(missing)}"
            print(f"  ⚠️ 缺少 {len(missing)} 个指令: {', '.join(missing)}")
        else:
            results['skill'] = f"✅ 全部 {len(found)} 个指令就绪"
            print(f"  ✅ 全部 {len(found)} 个指令就绪")
    except Exception as e:
        results['skill'] = f"❌ {e}"
        print(f"  ❌ {e}")
    
    # 汇总
    print("\n" + "=" * 60)
    print("📋 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if '✅' in v)
    failed = sum(1 for v in results.values() if '❌' in v)
    warned = sum(1 for v in results.values() if '⚠️' in v)
    
    for k, v in results.items():
        icon = "✅" if "✅" in v else ("⚠️" if "⚠️" in v else "❌")
        print(f"  {icon} {k}: {v}")
    
    print(f"\n总计: {passed} 通过, {failed} 失败, {warned} 警告")
    
    # 保存结果
    report = {
        "timestamp": datetime.now().isoformat(),
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "warned": warned,
        "details": results
    }
    
    report_path = r"c:\Users\Twilight\WorkBuddy\20260404233303\workflow_test_report.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 报告已保存: workflow_test_report.json")
    
    return failed == 0

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
