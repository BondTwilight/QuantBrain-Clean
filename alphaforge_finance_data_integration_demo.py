#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AlphaForge金融数据检索技能集成演示

演示如何将 finance-data-retrieval 技能集成到 AlphaForge 系统中，
增强因子挖掘和策略分析的数据支持能力。
"""

import os
import sys
import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union, Any
import json

# 添加当前目录到路径，以便导入本地模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 导入金融数据集成模块
try:
    from finance_data_integration import EnhancedAlphaForgeDataSource, FinanceDataSkillAdapter
    HAS_FINANCE_DATA_INTEGRATION = True
    logger.info("✅ 金融数据集成模块导入成功")
except ImportError as e:
    HAS_FINANCE_DATA_INTEGRATION = False
    logger.warning(f"⚠️ 金融数据集成模块导入失败: {e}")


class AlphaForgeFactorAnalyzer:
    """AlphaForge因子分析器（增强版）
    
    集成金融数据检索技能，提供更强大的因子分析能力
    """
    
    def __init__(self, use_enhanced_data_source: bool = True):
        self.use_enhanced_data_source = use_enhanced_data_source
        
        # 初始化数据源
        if use_enhanced_data_source and HAS_FINANCE_DATA_INTEGRATION:
            self.data_source = EnhancedAlphaForgeDataSource(use_finance_data_skill=True)
            logger.info("✅ 使用增强版数据源（集成金融数据检索技能）")
        else:
            # 模拟数据源
            self.data_source = None
            logger.info("⚠️ 使用模拟数据源")
        
        # 因子库
        self.factor_library = self._initialize_factor_library()
        
        logger.info(f"✅ AlphaForgeFactorAnalyzer 初始化完成")
    
    def _initialize_factor_library(self) -> Dict[str, Dict]:
        """初始化因子库"""
        return {
            # 价格动量因子
            "momentum_5d": {
                "name": "5日动量",
                "description": "过去5日的价格动量",
                "category": "momentum",
                "formula": "close / close.shift(5) - 1"
            },
            "momentum_20d": {
                "name": "20日动量",
                "description": "过去20日的价格动量",
                "category": "momentum",
                "formula": "close / close.shift(20) - 1"
            },
            
            # 波动率因子
            "volatility_20d": {
                "name": "20日波动率",
                "description": "过去20日的价格波动率",
                "category": "volatility",
                "formula": "close.pct_change().rolling(20).std()"
            },
            "atr_14d": {
                "name": "14日ATR",
                "description": "14日平均真实波幅",
                "category": "volatility",
                "formula": "max(high - low, abs(high - close.shift()), abs(low - close.shift())).rolling(14).mean()"
            },
            
            # 量价因子
            "volume_ratio_5d": {
                "name": "5日量比",
                "description": "当前成交量与5日平均成交量的比值",
                "category": "volume",
                "formula": "volume / volume.rolling(5).mean()"
            },
            "price_volume_corr_20d": {
                "name": "20日价量相关性",
                "description": "价格与成交量的20日滚动相关性",
                "category": "volume",
                "formula": "close.rolling(20).corr(volume)"
            },
            
            # 技术指标因子
            "rsi_14d": {
                "name": "14日RSI",
                "description": "14日相对强弱指数",
                "category": "technical",
                "formula": "100 - 100 / (1 + (up_changes.rolling(14).mean() / down_changes.rolling(14).mean()))"
            },
            "macd_signal": {
                "name": "MACD信号",
                "description": "MACD指标信号线",
                "category": "technical",
                "formula": "ema(close, 12) - ema(close, 26)"
            },
            
            # 财务因子（需要金融数据检索技能）
            "pe_ratio": {
                "name": "市盈率",
                "description": "股价与每股收益的比率",
                "category": "fundamental",
                "requires_finance_data": True,
                "formula": "close / eps"
            },
            "pb_ratio": {
                "name": "市净率",
                "description": "股价与每股净资产的比率",
                "category": "fundamental",
                "requires_finance_data": True,
                "formula": "close / book_value_per_share"
            },
            "roe": {
                "name": "净资产收益率",
                "description": "净利润与净资产的比率",
                "category": "fundamental",
                "requires_finance_data": True,
                "formula": "net_profit / total_equity"
            }
        }
    
    def get_stock_data_for_factor_analysis(self, stock_code: str, 
                                          days: int = 365) -> Optional[pd.DataFrame]:
        """获取股票数据用于因子分析"""
        logger.info(f"🔍 获取 {stock_code} 数据用于因子分析")
        
        if self.data_source:
            try:
                # 获取日K数据
                daily_data = self.data_source.get_stock_data(
                    stock_code, "daily", days=days
                )
                
                if daily_data is None or daily_data.empty:
                    logger.warning(f"⚠️ 获取日K数据失败: {stock_code}")
                    return None
                
                # 获取财务数据（如果可用）
                financial_data = None
                if self.use_enhanced_data_source:
                    try:
                        financial_data = self.data_source.get_stock_data(
                            stock_code, "financial", statement_type="income"
                        )
                    except Exception as e:
                        logger.warning(f"⚠️ 获取财务数据失败: {stock_code}, 错误: {e}")
                
                # 合并数据
                return self._prepare_factor_analysis_data(daily_data, financial_data)
                
            except Exception as e:
                logger.error(f"❌ 获取股票数据失败: {stock_code}, 错误: {e}")
                return None
        else:
            # 生成模拟数据
            return self._generate_mock_factor_analysis_data(stock_code, days)
    
    def _prepare_factor_analysis_data(self, daily_data: pd.DataFrame,
                                     financial_data: Optional[pd.DataFrame]) -> pd.DataFrame:
        """准备因子分析数据"""
        # 复制数据
        data = daily_data.copy()
        
        # 添加基础特征
        data['returns'] = data['close'].pct_change()
        data['log_returns'] = np.log(data['close'] / data['close'].shift(1))
        
        # 计算涨跌幅
        data['up_changes'] = np.where(data['returns'] > 0, data['returns'], 0)
        data['down_changes'] = np.where(data['returns'] < 0, -data['returns'], 0)
        
        # 添加财务数据（如果可用）
        if financial_data is not None and not financial_data.empty:
            # 这里可以添加财务数据的处理逻辑
            # 例如：将财务数据与日K数据对齐
            pass
        
        return data
    
    def _generate_mock_factor_analysis_data(self, stock_code: str, days: int) -> pd.DataFrame:
        """生成模拟因子分析数据"""
        # 生成日期序列
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        dates = pd.date_range(start=start_date, end=end_date, freq='B')
        n_days = len(dates)
        
        # 基础价格序列
        np.random.seed(hash(stock_code) % 10000)
        base_price = 100.0 if "600519" in stock_code else 50.0
        returns = np.random.normal(0.0005, 0.02, n_days)
        price = base_price * np.exp(np.cumsum(returns))
        
        # 生成OHLCV数据
        data = pd.DataFrame({
            'date': dates,
            'open': price * (1 + np.random.normal(0, 0.01, n_days)),
            'high': price * (1 + np.abs(np.random.normal(0.01, 0.015, n_days))),
            'low': price * (1 - np.abs(np.random.normal(0.01, 0.015, n_days))),
            'close': price,
            'volume': np.random.randint(1000000, 10000000, n_days),
            'amount': price * np.random.randint(1000000, 10000000, n_days)
        })
        
        # 添加基础特征
        data['returns'] = data['close'].pct_change()
        data['log_returns'] = np.log(data['close'] / data['close'].shift(1))
        data['up_changes'] = np.where(data['returns'] > 0, data['returns'], 0)
        data['down_changes'] = np.where(data['returns'] < 0, -data['returns'], 0)
        
        return data
    
    def calculate_factor(self, data: pd.DataFrame, factor_name: str) -> Optional[pd.Series]:
        """计算因子值"""
        if factor_name not in self.factor_library:
            logger.warning(f"⚠️ 未知因子: {factor_name}")
            return None
        
        factor_info = self.factor_library[factor_name]
        
        # 检查是否需要金融数据
        if factor_info.get('requires_finance_data', False) and not self.use_enhanced_data_source:
            logger.warning(f"⚠️ 因子 {factor_name} 需要金融数据，但未使用增强数据源")
            return None
        
        try:
            # 根据因子公式计算因子值
            if factor_name == "momentum_5d":
                return data['close'] / data['close'].shift(5) - 1
            elif factor_name == "momentum_20d":
                return data['close'] / data['close'].shift(20) - 1
            elif factor_name == "volatility_20d":
                return data['returns'].rolling(20).std()
            elif factor_name == "atr_14d":
                high_low = data['high'] - data['low']
                high_close = abs(data['high'] - data['close'].shift())
                low_close = abs(data['low'] - data['close'].shift())
                true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
                return true_range.rolling(14).mean()
            elif factor_name == "volume_ratio_5d":
                return data['volume'] / data['volume'].rolling(5).mean()
            elif factor_name == "price_volume_corr_20d":
                return data['close'].rolling(20).corr(data['volume'])
            elif factor_name == "rsi_14d":
                avg_gain = data['up_changes'].rolling(14).mean()
                avg_loss = data['down_changes'].rolling(14).mean()
                rs = avg_gain / avg_loss
                return 100 - 100 / (1 + rs)
            elif factor_name == "macd_signal":
                ema12 = data['close'].ewm(span=12, adjust=False).mean()
                ema26 = data['close'].ewm(span=26, adjust=False).mean()
                return ema12 - ema26
            else:
                logger.warning(f"⚠️ 未实现的因子计算: {factor_name}")
                return None
                
        except Exception as e:
            logger.error(f"❌ 计算因子 {factor_name} 失败: {e}")
            return None
    
    def analyze_factor_performance(self, data: pd.DataFrame, 
                                  factor_values: pd.Series,
                                  forward_returns: pd.Series,
                                  factor_name: str) -> Dict[str, Any]:
        """分析因子表现"""
        if len(data) < 30:
            logger.warning("⚠️ 数据量不足，无法进行有效的因子分析")
            return {}
        
        try:
            # 对齐数据
            aligned_data = pd.DataFrame({
                'factor': factor_values,
                'forward_returns': forward_returns
            }).dropna()
            
            if len(aligned_data) < 20:
                return {}
            
            # 计算IC（信息系数）
            ic = aligned_data['factor'].corr(aligned_data['forward_returns'])
            
            # 计算IR（信息比率）
            ic_series = []
            window_size = min(20, len(aligned_data) // 4)
            for i in range(0, len(aligned_data) - window_size + 1, window_size):
                window = aligned_data.iloc[i:i+window_size]
                window_ic = window['factor'].corr(window['forward_returns'])
                if not np.isnan(window_ic):
                    ic_series.append(window_ic)
            
            if len(ic_series) > 1:
                ir = np.mean(ic_series) / np.std(ic_series) if np.std(ic_series) > 0 else 0
            else:
                ir = 0
            
            # 分层回测
            n_groups = 5
            aligned_data['factor_rank'] = pd.qcut(
                aligned_data['factor'], n_groups, labels=False, duplicates='drop'
            )
            
            group_returns = aligned_data.groupby('factor_rank')['forward_returns'].mean()
            top_minus_bottom = group_returns.iloc[-1] - group_returns.iloc[0] if len(group_returns) >= 2 else 0
            
            # 计算因子有效性指标
            analysis_result = {
                'factor_name': factor_name,
                'factor_info': self.factor_library.get(factor_name, {}),
                'data_points': len(aligned_data),
                'ic': round(ic, 4),
                'ir': round(ir, 4),
                'top_minus_bottom': round(top_minus_bottom, 4),
                'group_returns': {f"group_{i+1}": round(ret, 4) for i, ret in enumerate(group_returns)},
                'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            logger.info(f"✅ 因子 {factor_name} 分析完成: IC={ic:.4f}, IR={ir:.4f}")
            return analysis_result
            
        except Exception as e:
            logger.error(f"❌ 因子分析失败: {factor_name}, 错误: {e}")
            return {}
    
    def run_comprehensive_factor_analysis(self, stock_code: str = "600519.SH",
                                         days: int = 365,
                                         forward_days: int = 5) -> Dict[str, Any]:
        """运行全面的因子分析"""
        print("=" * 80)
        print(f"🧠 AlphaForge 因子分析（增强版） - {stock_code}")
        print("=" * 80)
        
        # 获取数据
        print(f"\n1. 📊 获取 {stock_code} 数据...")
        data = self.get_stock_data_for_factor_analysis(stock_code, days)
        
        if data is None or data.empty:
            print(f"❌ 获取数据失败: {stock_code}")
            return {}
        
        print(f"   获取到 {len(data)} 条数据")
        print(f"   日期范围: {data['date'].min()} 至 {data['date'].max()}")
        
        # 计算前向收益
        data['forward_returns'] = data['close'].pct_change(-forward_days).shift(-forward_days)
        
        # 分析各个因子
        print(f"\n2. 🔍 分析因子表现...")
        factor_results = {}
        
        # 选择要分析的因子
        factors_to_analyze = [
            "momentum_5d", "momentum_20d", 
            "volatility_20d", "atr_14d",
            "volume_ratio_5d", "price_volume_corr_20d",
            "rsi_14d", "macd_signal"
        ]
        
        for factor_name in factors_to_analyze:
            print(f"   分析因子: {self.factor_library[factor_name]['name']}...")
            
            # 计算因子值
            factor_values = self.calculate_factor(data, factor_name)
            
            if factor_values is not None and not factor_values.isna().all():
                # 分析因子表现
                result = self.analyze_factor_performance(
                    data, factor_values, data['forward_returns'], factor_name
                )
                
                if result:
                    factor_results[factor_name] = result
                    print(f"     ✅ IC={result['ic']:.4f}, IR={result['ir']:.4f}")
                else:
                    print(f"     ⚠️ 分析失败")
            else:
                print(f"     ⚠️ 计算失败")
        
        # 汇总分析结果
        print(f"\n3. 📈 因子分析汇总")
        print("   " + "-" * 60)
        
        if factor_results:
            # 按IC排序
            sorted_factors = sorted(
                factor_results.items(),
                key=lambda x: abs(x[1]['ic']),
                reverse=True
            )
            
            print("   排名 | 因子名称 | IC值 | IR值 | TMB | 数据点")
            print("   " + "-" * 60)
            
            for i, (factor_name, result) in enumerate(sorted_factors[:10], 1):
                factor_info = self.factor_library[factor_name]
                print(f"   {i:2d} | {factor_info['name']:10s} | {result['ic']:6.4f} | {result['ir']:6.4f} | {result['top_minus_bottom']:6.4f} | {result['data_points']:6d}")
            
            # 最佳因子
            best_factor = sorted_factors[0]
            best_factor_name = best_factor[0]
            best_factor_result = best_factor[1]
            
            print(f"\n   🏆 最佳因子: {self.factor_library[best_factor_name]['name']}")
            print(f"      IC值: {best_factor_result['ic']:.4f}")
            print(f"      IR值: {best_factor_result['ir']:.4f}")
            print(f"      多空收益: {best_factor_result['top_minus_bottom']:.4f}")
            
            # 数据源评估
            print(f"\n4. 🔄 数据源评估")
            print(f"   数据源类型: {'增强版（集成金融数据检索技能）' if self.use_enhanced_data_source else '模拟数据'}")
            print(f"   数据质量: {'专业金融数据' if self.use_enhanced_data_source else '模拟数据'}")
            print(f"   因子覆盖: {len(factor_results)}/{len(factors_to_analyze)} 个因子分析成功")
            
            # 投资建议
            print(f"\n5. 💡 投资建议")
            best_ic = best_factor_result['ic']
            if abs(best_ic) > 0.05:
                direction = "正向" if best_ic > 0 else "反向"
                strength = "强" if abs(best_ic) > 0.08 else "中等"
                print(f"   基于最佳因子 {self.factor_library[best_factor_name]['name']}:")
                print(f"   - 因子方向: {direction}预测")
                print(f"   - 预测强度: {strength} (IC={best_ic:.4f})")
                print(f"   - 建议: 考虑在策略中应用该因子")
            else:
                print(f"   所有因子预测能力较弱 (|IC| < 0.05)")
                print(f"   建议: 需要进一步研究或等待更好的市场机会")
            
            return {
                'stock_code': stock_code,
                'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'data_points': len(data),
                'factor_results': factor_results,
                'best_factor': {
                    'name': best_factor_name,
                    'display_name': self.factor_library[best_factor_name]['name'],
                    'ic': best_factor_result['ic'],
                    'ir': best_factor_result['ir'],
                    'tmb': best_factor_result['top_minus_bottom']
                },
                'data_source_type': 'enhanced' if self.use_enhanced_data_source else 'simulated'
            }
        else:
            print("❌ 没有成功的因子分析结果")
            return {}


def demonstrate_alphaforge_finance_data_integration():
    """演示AlphaForge金融数据检索技能集成"""
    print("=" * 80)
    print("🧠 AlphaForge金融数据检索技能集成演示")
    print("=" * 80)
    
    print("\n📋 演示内容:")
    print("1. 创建增强版AlphaForge因子分析器（集成金融数据检索技能）")
    print("2. 获取贵州茅台数据用于因子分析")
    print("3. 计算多个技术因子")
    print("4. 分析因子预测能力（IC/IR）")
    print("5. 生成投资建议")
    
    print("\n" + "=" * 80)
    print("🚀 开始演示...")
    print("=" * 80)
    
    # 创建增强版因子分析器
    print("\n1. 🔧 创建增强版AlphaForge因子分析器...")
    analyzer = AlphaForgeFactorAnalyzer(use_enhanced_data_source=True)
    
    # 运行全面的因子分析
    print("\n2. 📊 运行全面的因子分析...")
    analysis_result = analyzer.run_comprehensive_factor_analysis(
        stock_code="600519.SH",
        days=365,
        forward_days=5
    )
    
    print("\n" + "=" * 80)
    print("✅ AlphaForge金融数据检索技能集成演示完成")
    print("=" * 80)
    
    return analyzer, analysis_result


if __name__ == "__main__":
    # 运行演示
    analyzer, analysis_result = demonstrate_alphaforge_finance_data_integration()
    
    # 保存分析结果
    if analysis_result:
        output_file = "alphaforge_factor_analysis_result.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, ensure_ascii=False, indent=2)
        print(f"\n📁 分析结果已保存到: {output_file}")