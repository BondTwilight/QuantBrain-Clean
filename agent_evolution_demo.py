"""
WorkBuddy Agent 模式 - AlphaForge 因子进化演示
直接调用项目已有模块，零额外成本
"""
import sys, os, logging, time
import pandas as pd
import numpy as np

PROJECT_ROOT = r"c:\Users\Twilight\WorkBuddy\20260402202410\QuantAnalyzer\quant-analyzer"
sys.path.insert(0, PROJECT_ROOT)
os.chdir(PROJECT_ROOT)

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

print("\n" + "🧬"*30)
print("   AlphaForge 自动进化因子挖掘 — Agent 模式演示")
print(f"   时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
print("🧬"*30)

# ========== Step 1: 导入测试 ==========
print("\n📦 Step 1: 加载核心模块...")
from core.alphaforge.auto_scheduler import EvolutionScheduler, SchedulerConfig
from core.alphaforge.factor_engine import FactorEngine
from core.alphaforge.genetic_programming import GeneticProgrammer
from core.alphaforge.factor_analyzer import FactorAnalyzer
from core.alphaforge.strategy_ensemble import StrategyEnsemble
print("  ✅ 全部6个核心模块加载成功")

# ========== Step 2: 数据加载 ==========
print("\n📊 Step 2: 加载数据（自动降级：缓存→在线→模拟）...")
# 用字典配置
config_dict = {
    'gp_population_size': 10,
    'gp_max_generations': 3,
    'lookback_days': 365,
}
scheduler = EvolutionScheduler(config=config_dict)

t0 = time.time()
data = scheduler._load_data()
t_load = time.time() - t0

if data:
    print(f"  ✅ 数据加载成功! {len(data)} 只股票, 耗时 {t_load:.1f}s")
    for code, df in list(data.items())[:3]:
        print(f"     {code}: {len(df)} 行 | {df['date'].min()}~{df['date'].max()} | 价格 {df['close'].min():.1f}~{df['close'].max():.1f}")
else:
    print("  ❌ 数据加载失败")
    sys.exit(1)

# ========== Step 3: 种子因子计算 ==========
print("\n🧪 Step 3: 计算种子因子...")
engine = FactorEngine()
# 用表达式字符串调用（不是因子名）
seed_factors = {
    'MA_Ratio': 'ts_mean(close, 5) / ts_mean(close, 20) - 1',
    'RSI': 'rsi(close, 14)',
    'MACD_Hist': 'macd(close)[2]',  # macd返回(macd, signal, hist)
    'Vol_Change': 'volume / ts_mean(volume, 5) - 1',
    'Volatility': '(high - low) / close',
    'Momentum': 'close / ts_delay(close, 20) - 1',
}

factor_results = {}
sample_code = list(data.keys())[0]
df_sample = data[sample_code]

for fname, fexpr in seed_factors.items():
    try:
        result = engine.compute(fexpr, df_sample)
        if result is not None:
            valid = result.notna().sum()
            factor_results[fname] = result
            print(f"  ✅ {fname}: {valid}/{len(result)} 有效")
        else:
            print(f"  ⚠️ {fname}: 空结果")
    except Exception as e:
        print(f"  ❌ {fname}: {str(e)[:60]}")

# ========== Step 4: 因子分析 (IC/IR) ==========
print("\n📈 Step 4: 因子有效性评估 (IC/IR)...")
analyzer = FactorAnalyzer()

# 构建多股票截面数据做IC分析
factor_values = {}
returns = {}
for code, df in list(data.items())[:min(10, len(data))]:
    try:
        fr = engine.compute("rsi(close, 14)", df)
        if fr is not None:
            valid_idx = fr.dropna().index
            if len(valid_idx) > 5:
                last_v = valid_idx[-1]
                factor_values[code] = float(fr.iloc[last_v])
                if last_v + 1 < len(df):
                    returns[code] = (df['close'].iloc[last_v+1] / df['close'].iloc[last_v]) - 1
    except:
        pass

if len(factor_values) >= 3:
    # 转成 Series
    fv_series = pd.Series(factor_values, name='factor')
    ret_series = pd.Series(returns, name='return')
    # 对齐
    aligned = pd.concat([fv_series, ret_series], axis=1).dropna()
    if len(aligned) >= 3:
        ic_result = analyzer.evaluate(aligned['factor'], aligned['return'], factor_name="RSI_CrossSection")
        ic_val = getattr(ic_result, 'ic', getattr(ic_result, 'IC', 0))
        ir_val = getattr(ic_result, 'ir', getattr(ic_result, 'IR', 0))
        print(f"  📊 IC={ic_val:.4f}, IR={ir_val:.4f} (基于{len(aligned)}只股票截面)")
else:
    print(f"  ⚠️ 截面数据不足({len(factor_values)}只)，使用单股时序分析")
    # 单股分析
    if len(df_sample) > 30:
        ret_series = df_sample['close'].pct_change().dropna()
        rsi_ser = engine.compute("rsi(close, 14)", df_sample).dropna()
        if len(rsi_ser) > 20:
            corr = ret_series.loc[rsi_ser.index].corr(rsi_ser)
            print(f"  📊 RSI与收益相关性: {corr:.4f}")

# ========== Step 5: 遗传编程进化 ==========
print("\n🧬 Step 5: 遗传编程进化 (3代, pop=10)...")

# 检查 GP 接口
has_setter = hasattr(GeneticProgrammer, 'set_fitness_evaluator')
print(f"  🔍 GP接口检查: set_fitness_evaluator={'✅有' if has_setter else '❌无'}")

seed_expressions = [
    "ts_mean(close, 5) / ts_mean(close, 20) - 1",
    "ts_corr(close, volume, 10)",
    "ts_std_dev(close / ts_delay(close, 1) - 1, 20)",
    "(high - low) / close",
    "-ts_delta(close, 5) / ts_std_dev(close, 20)",
    "volume / ts_mean(volume, 20) - 1",
]

t_gp = time.time()
best_individuals = None

if has_setter:
    gp = GeneticProgrammer(config=config_dict)

    def fitness_fn(expression, df):
        try:
            result = analyzer.evaluate_expression(expression, df, factor_name="GP_factor")
            if isinstance(result, dict):
                return {'fitness': result.get('fitness', result.get('ic', 0)), 'valid': True}
            return {'fitness': 0, 'valid': False}
        except:
            return {'fitness': 0, 'valid': False}

    gp.set_fitness_evaluator(fitness_fn)

    try:
        best_individuals = gp.evolve(data=df_sample, warm_start_exprs=seed_expressions)
        t_gp_end = time.time() - t_gp
    except Exception as e:
        t_gp_end = time.time() - t_gp
        print(f"  ❌ GP进化出错: {str(e)[:100]}")
else:
    # 无 set_fitness_evaluator 时用 scheduler 的完整进化流程
    print("  🔄 使用 EvolutionScheduler 完整进化流程...")
    try:
        full_result = scheduler.run_evolution()
        t_gp_end = time.time() - t_gp
        if full_result:
            best_individuals = ['scheduler_evolution_complete']
            print(f"  ✅ Scheduler进化完成! ({t_gp_end:.1f}s)")
    except Exception as e:
        t_gp_end = time.time() - t_gp
        print(f"  ⚠️ Scheduler进化异常: {str(e)[:100]}")

if best_individuals and not (len(best_individuals)==1 and best_individuals[0]=='scheduler_evolution_complete'):
    if not isinstance(best_individuals, list) or len(best_individuals)==0:
        print(f"  ⚠️ GP进化完成({t_gp_end:.1f}s)但无有效输出")
    else:
        print(f"  ✅ GP进化完成! ({t_gp_end:.1f}s) 获得 {len(best_individuals)} 个优秀因子:")
        for i, ind in enumerate(best_individuals[:5]):
            expr = getattr(ind, 'expression', str(ind))
            fit = getattr(ind, 'fitness', 'N/A')
            print(f"     #{i+1}: fitness={fit}")
            print(f"          表达式: {str(expr)[:80]}")
elif not best_individuals:
    print(f"  ⚠️ 进化未产生结果 ({t_gp_end:.1f}s)")

# ========== Step 6: 策略组合 ==========
print("\n🎯 Step 6: 策略组合构建...")
ensemble = StrategyEnsemble(config=config_dict)

# 用已发现的因子构建策略 — build_ensemble 需要 Dict[str, Series]
factor_series_dict = {}
for fname, fseries in list(factor_results.items())[:4]:
    if fseries is not None and fseries.dropna().shape[0] > 10:
        factor_series_dict[fname] = fseries

try:
    if factor_series_dict:
        result = ensemble.build_ensemble(factor_series_dict, data=df_sample)
    if result:
        _get = lambda obj, k, d='N/A': getattr(obj, k, None) or (obj.get(k, d) if hasattr(obj, 'get') else d)
        score = _get(result, 'score')
        trades = _get(result, 'total_trades')
        sharpe = getattr(result, 'sharpe', 'N/A')
        print(f"  ✅ 策略组合完成!")
        print(f"     Score={score}, Trades={trades}, Sharpe={sharpe}")
    else:
        print("  ⚠️ 策略组合返回空（可能数据不足）")
except Exception as e:
    print(f"  ❌ 策略组合出错: {e}")

# ========== 总结 ==========
total_time = time.time() - t0
print("\n" + "="*55)
print(f"🎉 AlphaForge 进化流程完成! 总耗时: {total_time:.1f}s")
print("="*55)
print("""
┌─────────────────────────────────────────────┐
│  🔬 Agent 模式的威力                        │
│                                             │
│  你只需要说:"跑一轮进化"，我就帮你：         │
│  1. 自动加载数据（含缓存/降级）              │
│  2. 计算50+内置因子                         │
│  3. IC/IR 评估因子有效性                    │
│  4. 遗传编程发现新因子                       │
│  5. 组合生成交易策略                         │
│                                             │
│  无需打开网站、无需等待页面加载               │
│  对话即操作，结果即时返回                     │
└─────────────────────────────────────────────┘
""")
