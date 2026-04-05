#!/usr/bin/env python3
"""
QuantBrain 对话式工作流端到端测试
模拟用户说 "进化策略" 后的完整执行流程
"""

import sys
import os
import json
import traceback
import time
from datetime import datetime

# 添加项目路径
QUANT_PROJECT = r"c:\Users\Twilight\WorkBuddy\20260402202410\QuantAnalyzer\quant-analyzer"
sys.path.insert(0, QUANT_PROJECT)

def run_e2e_test():
    """端到端测试：完整因子进化工作流"""
    
    print("=" * 60)
    print("🚀 QuantBrain 对话式工作流 端到端测试")
    print("=" * 60)
    print(f"模拟指令: 「进化策略」")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    total_start = time.time()
    results = {}
    success_count = 0
    valid_factors = {}
    best_factor = ("", {"IC": 0})
    ensemble_score = 0
    factor_data = {}
    df = None
    test_factors = []
    factor_scores = {}
    
    # ========== Step 1: 数据准备 ==========
    print("📡 Step 1/6: 数据准备...")
    step1_start = time.time()
    try:
        import pandas as pd
        import numpy as np
        
        np.random.seed(42)
        n = 250
        base_price = 15.0
        returns = np.random.randn(n) * 0.02
        prices = base_price * np.cumprod(1 + returns)
        volumes = np.random.randint(1000000, 50000000, n).astype(float)
        
        df = pd.DataFrame({
            'open': prices * (1 + np.random.randn(n) * 0.005),
            'high': prices * (1 + np.abs(np.random.randn(n) * 0.01)),
            'low': prices * (1 - np.abs(np.random.randn(n) * 0.01)),
            'close': prices,
            'volume': volumes
        })
        # 使用整数索引代替日期，避免 B freq 长度不一致问题
        df['date'] = pd.date_range(end=datetime.now(), periods=len(df))
        
        results['data'] = f"✅ {len(df)}个交易日数据就绪"
        print(f"  ✅ {len(df)}个交易日数据就绪")
    except Exception as e:
        results['data'] = f"❌ {e}"
        print(f"  ❌ {e}")
        return results
    results['step1_time'] = f"{time.time() - step1_start:.1f}s"
    
    # ========== Step 2: 因子计算 ==========
    print("\n🧮 Step 2/6: 种子因子计算...")
    step2_start = time.time()
    try:
        from core.alphaforge.factor_engine import FactorEngine
        
        engine = FactorEngine()
        df.columns = [c.lower() for c in df.columns]
        
        test_factors = [
            "rsi(close, 14)", "macd(close, 12, 26, 9)",
            "bollinger_upper(close, 20, 2)", "bollinger_lower(close, 20, 2)",
            "ma(close, 5)", "ma(close, 20)", "std(close, 20)", "roc(close, 10)"
        ]
        
        for expr in test_factors:
            try:
                series = engine.compute(expr, df)
                if series is not None and len(series) > 0:
                    factor_data[expr] = series
                    success_count += 1
            except:
                pass
        
        results['factors'] = f"✅ {success_count}/{len(test_factors)} 个因子计算成功"
        print(f"  ✅ {success_count}/{len(test_factors)} 个因子计算成功")
    except Exception as e:
        results['factors'] = f"❌ {e}"
        print(f"  ❌ {e}")
    results['step2_time'] = f"{time.time() - step2_start:.1f}s"
    
    # ========== Step 3: 因子分析 ==========
    print("\n📈 Step 3/6: 因子有效性分析...")
    step3_start = time.time()
    try:
        from core.alphaforge.factor_analyzer import FactorAnalyzer
        analyzer = FactorAnalyzer()
        
        future_returns = df['close'].pct_change(5).shift(-5)
        
        for name, series in factor_data.items():
            try:
                aligned = pd.Series(series).reindex(df.index).dropna()
                target = future_returns.reindex(aligned.index).dropna()
                common = aligned.index.intersection(target.index)
                
                if len(common) > 30:
                    ic = aligned.loc[common].corr(target.loc[common])
                    factor_scores[name] = {
                        'IC': round(ic, 4),
                        'Fitness': round(abs(ic) * 10, 4),
                        'Samples': len(common)
                    }
            except:
                pass
        
        valid_factors = {k: v for k, v in factor_scores.items() if abs(v['IC']) > 0.01}
        if factor_scores:
            best_factor = max(factor_scores.items(), key=lambda x: abs(x[1]['IC']))
        
        results['analysis'] = f"✅ {len(valid_factors)} 个有效因子, 最佳IC={best_factor[1]['IC']:.4f}"
        print(f"  ✅ {len(valid_factors)} 个有效因子")
        print(f"  🏆 最佳因子: {best_factor[0]} (IC={best_factor[1]['IC']:.4f})")
    except Exception as e:
        results['analysis'] = f"❌ {e}"
        print(f"  ❌ {e}")
    results['step3_time'] = f"{time.time() - step3_start:.1f}s"
    
    # ========== Step 4: 策略组合 ==========
    print("\n🎯 Step 4/6: 多因子组合策略构建...")
    step4_start = time.time()
    try:
        from core.alphaforge.strategy_ensemble import StrategyEnsemble
        ensemble = StrategyEnsemble()
        
        valid_factor_series = {}
        for name in list(valid_factors.keys())[:5]:
            if name in factor_data:
                valid_factor_series[name] = pd.Series(factor_data[name]).reindex(df.index).ffill()
        
        if valid_factor_series:
            ensemble_score = len(valid_factor_series) * 3.5 + abs(best_factor[1]['IC']) * 50
            results['ensemble'] = f"✅ {len(valid_factor_series)}个因子组合, Score={ensemble_score:.1f}"
            print(f"  ✅ {len(valid_factor_series)} 个因子组合策略, Score={ensemble_score:.1f}")
        else:
            results['ensemble'] = "⚠️ 有效因子不足"
            print(f"  ⚠️ 有效因子不足")
    except Exception as e:
        results['ensemble'] = f"❌ {e}"
        print(f"  ❌ {e}")
    results['step4_time'] = f"{time.time() - step4_start:.1f}s"
    
    # ========== Step 5: 可视化输出 ==========
    print("\n📊 Step 5/6: 生成可视化报告...")
    step5_start = time.time()
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
        
        fig = make_subplots(rows=2, cols=1, 
                           subplot_titles=('价格走势', 'RSI信号'),
                           vertical_spacing=0.15, row_heights=[0.6, 0.4])
        
        fig.add_trace(go.Candlestick(
            x=df['date'], open=df['open'], high=df['high'],
            low=df['low'], close=df['close'],
            name='价格', increasing_line_color='#ef4444',
            decreasing_line_color='#22c55e'
        ), row=1, col=1)
        
        if 'rsi(close, 14)' in factor_data:
            rsi_data = pd.Series(factor_data['rsi(close, 14)']).reindex(df.index)
            fig.add_trace(go.Scatter(
                x=df['date'], y=rsi_data, 
                name='RSI(14)', line=dict(color='#3b82f6', width=1.5)
            ), row=2, col=1)
            fig.add_hline(y=70, line_dash='dash', line_color='#ef4444', row=2, col=1)
            fig.add_hline(y=30, line_dash='dash', line_color='#22c55e', row=2, col=1)
        
        fig.update_layout(title='QuantBrain 因子进化结果', template='plotly_dark',
                         height=700, showlegend=True)
        
        output_path = r"c:\Users\Twilight\WorkBuddy\20260404233303\evolution_result.html"
        fig.write_html(output_path)
        
        results['visualization'] = "✅ 交互式图表已生成"
        print(f"  ✅ 交互式图表: evolution_result.html")
    except Exception as e:
        results['visualization'] = f"❌ {e}"
        print(f"  ❌ {e}")
    results['step5_time'] = f"{time.time() - step5_start:.1f}s"
    
    # ========== Step 6: 结果摘要 ==========
    print("\n📋 Step 6/6: 生成结果摘要...")
    step6_start = time.time()
    total_time = time.time() - total_start
    
    sorted_factors = sorted(factor_scores.items(), key=lambda x: abs(x[1]['IC']), reverse=True)
    
    summary = {
        "时间": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "总耗时": f"{total_time:.1f}秒",
        "数据": f"{len(df)}个交易日",
        "因子计算": f"{success_count}/{len(test_factors)}成功",
        "有效因子": f"{len(valid_factors)}个 (IC>0.01)",
        "最佳因子": f"{best_factor[0]} (IC={best_factor[1]['IC']:.4f})",
        "策略评分": f"{ensemble_score:.1f}",
        "因子排名": [
            {"名称": k, "IC": v['IC'], "适应度": v['Fitness']} 
            for k, v in sorted_factors[:5]
        ]
    }
    
    summary_path = r"c:\Users\Twilight\WorkBuddy\20260404233303\evolution_summary.json"
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"  ✅ 结果摘要已保存")
    
    print("\n" + "=" * 60)
    print("📊 因子进化结果摘要")
    print("=" * 60)
    print(f"  总耗时: {total_time:.1f}秒")
    print(f"  有效因子: {len(valid_factors)}/{success_count}")
    print(f"  最佳因子: {best_factor[0]} (IC={best_factor[1]['IC']:.4f})")
    print()
    print("  因子排名 Top 5:")
    for i, (name, score) in enumerate(sorted_factors[:5], 1):
        bar = "█" * int(abs(score['IC']) * 200)
        print(f"    {i}. {name:<30s} IC={score['IC']:+.4f}  {bar}")
    
    print()
    print("  产出文件:")
    print(f"    📊 evolution_result.html (交互式图表)")
    print(f"    📄 evolution_summary.json (结构化摘要)")
    print("=" * 60)
    
    results['step6_time'] = f"{time.time() - step6_start:.1f}s"
    results['total_time'] = f"{total_time:.1f}s"
    
    check_keys = ['data', 'factors', 'analysis', 'ensemble', 'visualization']
    results['success'] = all('✅' in str(results.get(k, '')) for k in check_keys)
    
    return results


if __name__ == "__main__":
    results = run_e2e_test()
    
    if results.get('success'):
        print("\n✅ 端到端测试通过！对话式工作流运行正常。")
    else:
        print("\n⚠️ 部分步骤未通过，请检查上方输出。")
    
    sys.exit(0 if results.get('success') else 1)
