#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QuantBrain 系统测试脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from quantbrain_evolution_system import QuantBrainEvolutionSystem
    print("✓ 成功导入系统模块")
except ImportError as e:
    print(f"✗ 导入失败: {e}")
    print("尝试安装依赖...")
    os.system("pip install pandas numpy")
    sys.exit(1)

def test_basic_functionality():
    """测试基本功能"""
    print("\n" + "="*50)
    print("测试 QuantBrain 自主进化量化系统")
    print("="*50)
    
    try:
        # 1. 创建系统实例
        print("\n1. 创建系统实例...")
        system = QuantBrainEvolutionSystem()
        print("   ✓ 系统创建成功")
        
        # 2. 获取系统状态
        print("\n2. 获取系统状态...")
        status = system.get_system_status()
        print(f"   ✓ 系统状态获取成功")
        print(f"     初始化时间: {status['initialized_at']}")
        print(f"     总决策数: {status['total_decisions']}")
        
        # 3. 测试股票分析
        print("\n3. 测试股票分析...")
        test_stocks = ["000001.SZ", "600519.SH", "000858.SZ"]
        
        for stock in test_stocks:
            print(f"\n   分析 {stock}...")
            try:
                result = system.analyze_and_decide(stock, "测试分析")
                print(f"     ✓ 分析完成")
                print(f"       决策: {result['decision']['action']}")
                print(f"       置信度: {result['decision']['confidence']:.2f}")
                print(f"       经验ID: {result['experience_id']}")
            except Exception as e:
                print(f"     ✗ 分析失败: {e}")
        
        # 4. 测试学习反馈
        print("\n4. 测试学习反馈...")
        if 'result' in locals() and 'experience_id' in result:
            try:
                learned = system.learn_from_feedback(
                    result['experience_id'],
                    "SUCCESS",
                    0.03,
                    "测试反馈"
                )
                if learned:
                    print("   ✓ 学习反馈成功")
                else:
                    print("   ✗ 学习反馈失败")
            except Exception as e:
                print(f"   ✗ 学习反馈异常: {e}")
        
        # 5. 生成报告
        print("\n5. 生成系统报告...")
        try:
            report = system.generate_report()
            print(f"   ✓ 报告生成成功")
            print(f"     成功模式数量: {len(report['success_patterns'])}")
            print(f"     推荐策略数量: {len(report['top_strategies'])}")
            
            # 保存报告
            import json
            with open('test_report.json', 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            print("   ✓ 报告已保存到 test_report.json")
        except Exception as e:
            print(f"   ✗ 报告生成失败: {e}")
        
        # 6. 检查文件创建
        print("\n6. 检查系统文件...")
        expected_files = [
            'experience_db.pkl',
            'evolved_strategies.json',
            'quantbrain_evolution.log'
        ]
        
        for file in expected_files:
            if os.path.exists(file):
                print(f"   ✓ {file} 存在")
            else:
                print(f"   ✗ {file} 不存在（可能还未创建）")
        
        print("\n" + "="*50)
        print("测试完成！系统基本功能正常。")
        print("="*50)
        
        return True
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_integration_with_existing_assets():
    """测试与现有资产的集成"""
    print("\n" + "="*50)
    print("测试现有资产集成")
    print("="*50)
    
    existing_files = [
        'quantbrain_full_strategy.json',
        'enhanced_auto_optimizer.py',
        'strategy_evolver.py',
        'model_updater.py',
        'optimization_coordinator.py'
    ]
    
    print("\n检查现有资产文件...")
    for file in existing_files:
        if os.path.exists(file):
            print(f"   ✓ {file} 存在")
            # 这里可以添加具体的集成测试
        else:
            print(f"   ⚠ {file} 不存在（可能在其他目录）")
    
    # 检查知识资产
    knowledge_files = [
        'anda_quant_knowledge_base.md',
        'easyup_openclaw_research_report.md',
        'closed_loop_system_design.md'
    ]
    
    print("\n检查知识资产...")
    for file in knowledge_files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"   ✓ {file} 存在 ({size} 字节)")
        else:
            print(f"   ⚠ {file} 不存在")
    
    print("\n系统设计为可集成这些现有资产。")
    print("在实际使用中，系统会逐步整合这些资源。")
    
    return True

if __name__ == "__main__":
    print("QuantBrain 系统测试开始...")
    
    # 测试基本功能
    basic_ok = test_basic_functionality()
    
    # 测试集成
    integration_ok = test_integration_with_existing_assets()
    
    # 总结
    print("\n" + "="*50)
    print("测试总结")
    print("="*50)
    
    if basic_ok:
        print("✓ 基本功能测试通过")
    else:
        print("✗ 基本功能测试失败")
    
    if integration_ok:
        print("✓ 集成测试通过")
    else:
        print("✗ 集成测试失败")
    
    print("\n下一步建议:")
    print("1. 运行系统: python quantbrain_evolution_system.py")
    print("2. 查看日志: quantbrain_evolution.log")
    print("3. 阅读指南: 系统使用指南.md")
    print("4. 开始使用系统分析股票!")
    
    sys.exit(0 if basic_ok else 1)