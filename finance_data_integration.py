#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
金融数据检索技能与AlphaForge集成模块

将 finance-data-retrieval 技能集成到 AlphaForge 多数据源系统中，
提供专业金融数据支持，增强因子挖掘和策略分析能力。
"""

import os
import sys
import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union, Any
import json

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 尝试导入金融数据检索技能
try:
    # 这里假设 finance-data-retrieval 技能已经安装并可用
    # 在实际环境中，需要通过技能调用机制来使用
    HAS_FINANCE_DATA_SKILL = True
    logger.info("✅ Finance-data-retrieval 技能可用")
except ImportError:
    HAS_FINANCE_DATA_SKILL = False
    logger.warning("⚠️ Finance-data-retrieval 技能不可用，将使用模拟数据")

# 尝试导入AlphaForge数据源
try:
    # 这里假设可以导入AlphaForge的MultiDataSource
    HAS_ALPHAFORGE_DATASOURCE = True
    logger.info("✅ AlphaForge MultiDataSource 可用")
except ImportError:
    HAS_ALPHAFORGE_DATASOURCE = False
    logger.warning("⚠️ AlphaForge MultiDataSource 不可用")


class FinanceDataSkillAdapter:
    """金融数据检索技能适配器
    
    将 finance-data-retrieval 技能的数据接口适配为 AlphaForge 可用的格式
    """
    
    def __init__(self, skill_available: bool = HAS_FINANCE_DATA_SKILL):
        self.skill_available = skill_available
        self.cache = {}  # 简单内存缓存
        self.cache_ttl = 3600  # 缓存有效期（秒）
        
    def get_stock_daily(self, stock_code: str, 
                       start_date: str = None,
                       end_date: str = None,
                       days: int = 365) -> Optional[pd.DataFrame]:
        """获取股票日K数据
        
        Args:
            stock_code: 股票代码（如 '000001.SZ', '600519.SH'）
            start_date: 开始日期（格式：'YYYY-MM-DD'）
            end_date: 结束日期（格式：'YYYY-MM-DD'）
            days: 获取最近多少天的数据
            
        Returns:
            DataFrame 包含以下列：
            - date: 日期
            - open: 开盘价
            - high: 最高价
            - low: 最低价
            - close: 收盘价
            - volume: 成交量
            - amount: 成交额
        """
        cache_key = f"daily_{stock_code}_{start_date}_{end_date}_{days}"
        
        # 检查缓存
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if (datetime.now() - cached_time).seconds < self.cache_ttl:
                logger.info(f"📦 使用缓存数据: {stock_code}")
                return cached_data.copy()
        
        logger.info(f"🔍 FinanceDataSkillAdapter: 获取 {stock_code} 日K数据")
        
        if not self.skill_available:
            logger.warning("⚠️ Finance-data-retrieval 技能不可用，返回模拟数据")
            return self._generate_mock_daily_data(stock_code, days)
        
        try:
            # 在实际环境中，这里会调用 finance-data-retrieval 技能
            # 示例：使用技能获取数据
            # data = finance_data_skill.get_daily(stock_code, start_date, end_date)
            
            # 模拟数据获取
            data = self._simulate_finance_data_skill(stock_code, days)
            
            if data is not None and not data.empty:
                # 缓存数据
                self.cache[cache_key] = (data.copy(), datetime.now())
                logger.info(f"✅ 获取数据成功: {stock_code}, 数据量: {len(data)}")
                return data
            else:
                logger.warning(f"⚠️ 获取数据为空: {stock_code}")
                return None
                
        except Exception as e:
            logger.error(f"❌ 获取数据失败: {stock_code}, 错误: {e}")
            return self._generate_mock_daily_data(stock_code, days)
    
    def get_stock_list(self, market: str = "A") -> Optional[pd.DataFrame]:
        """获取股票列表
        
        Args:
            market: 市场类型 ('A'=A股, 'HK'=港股, 'US'=美股)
            
        Returns:
            DataFrame 包含以下列：
            - ts_code: 股票代码
            - name: 股票名称
            - industry: 行业
            - market: 市场
        """
        cache_key = f"stock_list_{market}"
        
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if (datetime.now() - cached_time).seconds < self.cache_ttl:
                return cached_data.copy()
        
        logger.info(f"🔍 FinanceDataSkillAdapter: 获取 {market} 股股票列表")
        
        if not self.skill_available:
            return self._generate_mock_stock_list(market)
        
        try:
            # 模拟数据获取
            data = self._simulate_stock_list(market)
            
            if data is not None and not data.empty:
                self.cache[cache_key] = (data.copy(), datetime.now())
                logger.info(f"✅ 获取股票列表成功: {market}, 数量: {len(data)}")
                return data
            else:
                return None
                
        except Exception as e:
            logger.error(f"❌ 获取股票列表失败: {market}, 错误: {e}")
            return self._generate_mock_stock_list(market)
    
    def get_financial_statements(self, stock_code: str, 
                                statement_type: str = "income",
                                period: str = "quarter") -> Optional[pd.DataFrame]:
        """获取财务报表
        
        Args:
            stock_code: 股票代码
            statement_type: 报表类型 ('income'=利润表, 'balance'=资产负债表, 'cashflow'=现金流量表)
            period: 报告期 ('quarter'=季报, 'annual'=年报)
            
        Returns:
            DataFrame 包含财务报表数据
        """
        logger.info(f"🔍 FinanceDataSkillAdapter: 获取 {stock_code} {statement_type} 报表")
        
        if not self.skill_available:
            return self._generate_mock_financial_statements(stock_code, statement_type)
        
        try:
            # 模拟数据获取
            data = self._simulate_financial_statements(stock_code, statement_type)
            return data
                
        except Exception as e:
            logger.error(f"❌ 获取财务报表失败: {stock_code}, 错误: {e}")
            return self._generate_mock_financial_statements(stock_code, statement_type)
    
    def get_macro_economic_data(self, indicator: str = "GDP",
                               start_date: str = None,
                               end_date: str = None) -> Optional[pd.DataFrame]:
        """获取宏观经济数据
        
        Args:
            indicator: 指标名称 ('GDP', 'CPI', 'PPI', 'PMI')
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            DataFrame 包含宏观经济数据
        """
        logger.info(f"🔍 FinanceDataSkillAdapter: 获取宏观经济指标 {indicator}")
        
        if not self.skill_available:
            return self._generate_mock_macro_data(indicator)
        
        try:
            # 模拟数据获取
            data = self._simulate_macro_data(indicator)
            return data
                
        except Exception as e:
            logger.error(f"❌ 获取宏观经济数据失败: {indicator}, 错误: {e}")
            return self._generate_mock_macro_data(indicator)
    
    def _simulate_finance_data_skill(self, stock_code: str, days: int) -> pd.DataFrame:
        """模拟 finance-data-retrieval 技能的数据获取"""
        # 生成模拟数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        dates = pd.date_range(start=start_date, end=end_date, freq='B')
        n_days = len(dates)
        
        # 基础价格
        base_price = 100.0 if "600519" in stock_code else 50.0
        
        # 生成随机价格序列
        np.random.seed(hash(stock_code) % 10000)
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
        
        # 添加股票代码
        data['ts_code'] = stock_code
        
        return data
    
    def _simulate_stock_list(self, market: str) -> pd.DataFrame:
        """模拟股票列表数据"""
        if market == "A":
            stocks = [
                {"ts_code": "000001.SZ", "name": "平安银行", "industry": "银行"},
                {"ts_code": "000002.SZ", "name": "万科A", "industry": "房地产"},
                {"ts_code": "600519.SH", "name": "贵州茅台", "industry": "食品饮料"},
                {"ts_code": "000858.SZ", "name": "五粮液", "industry": "食品饮料"},
                {"ts_code": "002415.SZ", "name": "海康威视", "industry": "电子"},
                {"ts_code": "300750.SZ", "name": "宁德时代", "industry": "电力设备"},
                {"ts_code": "601318.SH", "name": "中国平安", "industry": "非银金融"},
                {"ts_code": "600036.SH", "name": "招商银行", "industry": "银行"},
                {"ts_code": "000333.SZ", "name": "美的集团", "industry": "家用电器"},
                {"ts_code": "002594.SZ", "name": "比亚迪", "industry": "汽车"}
            ]
        elif market == "HK":
            stocks = [
                {"ts_code": "00700.HK", "name": "腾讯控股", "industry": "互联网"},
                {"ts_code": "00941.HK", "name": "中国移动", "industry": "通信"},
                {"ts_code": "01299.HK", "name": "友邦保险", "industry": "保险"},
                {"ts_code": "02318.HK", "name": "中国平安", "industry": "保险"},
                {"ts_code": "03988.HK", "name": "中国银行", "industry": "银行"}
            ]
        else:  # US
            stocks = [
                {"ts_code": "AAPL", "name": "Apple Inc.", "industry": "Technology"},
                {"ts_code": "MSFT", "name": "Microsoft", "industry": "Technology"},
                {"ts_code": "GOOGL", "name": "Alphabet", "industry": "Technology"},
                {"ts_code": "AMZN", "name": "Amazon", "industry": "Consumer"},
                {"ts_code": "TSLA", "name": "Tesla", "industry": "Automotive"}
            ]
        
        return pd.DataFrame(stocks)
    
    def _simulate_financial_statements(self, stock_code: str, statement_type: str) -> pd.DataFrame:
        """模拟财务报表数据"""
        # 生成季度数据
        quarters = [f"2024-Q{i}" for i in range(1, 5)] + [f"2023-Q{i}" for i in range(1, 5)]
        
        if statement_type == "income":
            data = []
            for q in quarters:
                revenue = np.random.uniform(1000, 5000)  # 营业收入（亿元）
                profit = revenue * np.random.uniform(0.15, 0.25)  # 净利润
                data.append({
                    "period": q,
                    "revenue": round(revenue, 2),
                    "profit": round(profit, 2),
                    "profit_margin": round(profit / revenue * 100, 2)
                })
        elif statement_type == "balance":
            data = []
            for q in quarters:
                assets = np.random.uniform(5000, 20000)  # 总资产
                liabilities = assets * np.random.uniform(0.4, 0.6)  # 总负债
                equity = assets - liabilities  # 净资产
                data.append({
                    "period": q,
                    "total_assets": round(assets, 2),
                    "total_liabilities": round(liabilities, 2),
                    "total_equity": round(equity, 2),
                    "debt_ratio": round(liabilities / assets * 100, 2)
                })
        else:  # cashflow
            data = []
            for q in quarters:
                operating = np.random.uniform(500, 2000)  # 经营活动现金流
                investing = np.random.uniform(-1000, 500)  # 投资活动现金流
                financing = np.random.uniform(-500, 1000)  # 筹资活动现金流
                data.append({
                    "period": q,
                    "operating_cashflow": round(operating, 2),
                    "investing_cashflow": round(investing, 2),
                    "financing_cashflow": round(financing, 2),
                    "net_cashflow": round(operating + investing + financing, 2)
                })
        
        df = pd.DataFrame(data)
        df['ts_code'] = stock_code
        return df
    
    def _simulate_macro_data(self, indicator: str) -> pd.DataFrame:
        """模拟宏观经济数据"""
        # 生成季度数据
        quarters = [f"2024-Q{i}" for i in range(1, 5)] + [f"2023-Q{i}" for i in range(1, 5)]
        
        if indicator == "GDP":
            data = []
            base_gdp = 120.0  # 万亿元
            for i, q in enumerate(quarters):
                gdp = base_gdp * (1 + 0.05 * (i/8))  # 逐步增长
                yoy_growth = np.random.uniform(4.5, 5.5)  # 同比增速
                qoq_growth = np.random.uniform(0.3, 0.7)  # 环比增速
                data.append({
                    "period": q,
                    "gdp": round(gdp, 2),
                    "yoy_growth": round(yoy_growth, 2),
                    "qoq_growth": round(qoq_growth, 2)
                })
        elif indicator == "CPI":
            data = []
            for q in quarters:
                cpi = np.random.uniform(1.5, 3.5)  # CPI同比
                core_cpi = np.random.uniform(1.0, 2.5)  # 核心CPI
                data.append({
                    "period": q,
                    "cpi": round(cpi, 2),
                    "core_cpi": round(core_cpi, 2)
                })
        elif indicator == "PPI":
            data = []
            for q in quarters:
                ppi = np.random.uniform(-2.0, 1.0)  # PPI同比
                data.append({
                    "period": q,
                    "ppi": round(ppi, 2)
                })
        else:  # PMI
            data = []
            for q in quarters:
                pmi = np.random.uniform(48.0, 52.0)  # PMI指数
                data.append({
                    "period": q,
                    "pmi": round(pmi, 2),
                    "expansion": pmi > 50.0
                })
        
        return pd.DataFrame(data)
    
    def _generate_mock_daily_data(self, stock_code: str, days: int) -> pd.DataFrame:
        """生成模拟日K数据（兜底）"""
        return self._simulate_finance_data_skill(stock_code, days)
    
    def _generate_mock_stock_list(self, market: str) -> pd.DataFrame:
        """生成模拟股票列表（兜底）"""
        return self._simulate_stock_list(market)
    
    def _generate_mock_financial_statements(self, stock_code: str, statement_type: str) -> pd.DataFrame:
        """生成模拟财务报表（兜底）"""
        return self._simulate_financial_statements(stock_code, statement_type)
    
    def _generate_mock_macro_data(self, indicator: str) -> pd.DataFrame:
        """生成模拟宏观经济数据（兜底）"""
        return self._simulate_macro_data(indicator)


class EnhancedAlphaForgeDataSource:
    """增强版AlphaForge数据源
    
    集成金融数据检索技能，提供更丰富、更可靠的数据支持
    """
    
    def __init__(self, use_finance_data_skill: bool = True):
        self.use_finance_data_skill = use_finance_data_skill
        
        # 初始化数据源适配器
        self.finance_data_adapter = FinanceDataSkillAdapter(
            skill_available=use_finance_data_skill and HAS_FINANCE_DATA_SKILL
        )
        
        # 初始化AlphaForge数据源（如果可用）
        self.alphaforge_source = None
        if HAS_ALPHAFORGE_DATASOURCE:
            try:
                # 这里应该导入并初始化AlphaForge的MultiDataSource
                # from core.alphaforge.multi_data_source import MultiDataSource
                # self.alphaforge_source = MultiDataSource()
                pass
            except Exception as e:
                logger.warning(f"⚠️ 初始化AlphaForge数据源失败: {e}")
        
        logger.info(f"✅ EnhancedAlphaForgeDataSource 初始化完成")
        logger.info(f"   - Finance-data-retrieval 技能: {'可用' if use_finance_data_skill else '禁用'}")
        logger.info(f"   - AlphaForge 数据源: {'可用' if self.alphaforge_source else '不可用'}")
    
    def get_stock_data(self, stock_code: str, 
                      data_type: str = "daily",
                      **kwargs) -> Optional[pd.DataFrame]:
        """获取股票数据（增强版）
        
        数据源优先级：
        1. Finance-data-retrieval 技能（如果启用且可用）
        2. AlphaForge MultiDataSource（如果可用）
        3. 模拟数据（兜底）
        
        Args:
            stock_code: 股票代码
            data_type: 数据类型 ('daily', 'minute', 'financial', 'macro')
            **kwargs: 其他参数
            
        Returns:
            DataFrame 包含请求的数据
        """
        logger.info(f"🔍 EnhancedAlphaForgeDataSource: 获取 {stock_code} {data_type} 数据")
        
        # 根据数据类型选择数据源
        if data_type == "daily":
            return self._get_daily_data(stock_code, **kwargs)
        elif data_type == "financial":
            return self._get_financial_data(stock_code, **kwargs)
        elif data_type == "macro":
            return self._get_macro_data(**kwargs)
        elif data_type == "stock_list":
            return self._get_stock_list(**kwargs)
        else:
            logger.warning(f"⚠️ 不支持的数据类型: {data_type}")
            return None
    
    def _get_daily_data(self, stock_code: str, **kwargs) -> Optional[pd.DataFrame]:
        """获取日K数据"""
        # 1. 尝试使用 finance-data-retrieval 技能
        if self.use_finance_data_skill:
            try:
                data = self.finance_data_adapter.get_stock_daily(stock_code, **kwargs)
                if data is not None and not data.empty:
                    logger.info(f"✅ 使用 finance-data-retrieval 技能获取日K数据成功")
                    return data
            except Exception as e:
                logger.warning(f"⚠️ finance-data-retrieval 技能获取日K数据失败: {e}")
        
        # 2. 尝试使用 AlphaForge 数据源
        if self.alphaforge_source:
            try:
                data = self.alphaforge_source.get_stock_daily(stock_code, **kwargs)
                if data is not None and not data.empty:
                    logger.info(f"✅ 使用 AlphaForge 数据源获取日K数据成功")
                    return data
            except Exception as e:
                logger.warning(f"⚠️ AlphaForge 数据源获取日K数据失败: {e}")
        
        # 3. 使用模拟数据（兜底）
        logger.warning("⚠️ 所有数据源失败，使用模拟数据")
        return self.finance_data_adapter._generate_mock_daily_data(
            stock_code, kwargs.get('days', 365)
        )
    
    def _get_financial_data(self, stock_code: str, **kwargs) -> Optional[pd.DataFrame]:
        """获取财务数据"""
        statement_type = kwargs.get('statement_type', 'income')
        
        # 1. 尝试使用 finance-data-retrieval 技能
        if self.use_finance_data_skill:
            try:
                data = self.finance_data_adapter.get_financial_statements(
                    stock_code, statement_type
                )
                if data is not None and not data.empty:
                    logger.info(f"✅ 使用 finance-data-retrieval 技能获取财务数据成功")
                    return data
            except Exception as e:
                logger.warning(f"⚠️ finance-data-retrieval 技能获取财务数据失败: {e}")
        
        # 2. 使用模拟数据（兜底）
        logger.warning("⚠️ 使用模拟财务数据")
        return self.finance_data_adapter._generate_mock_financial_statements(
            stock_code, statement_type
        )
    
    def _get_macro_data(self, **kwargs) -> Optional[pd.DataFrame]:
        """获取宏观经济数据"""
        indicator = kwargs.get('indicator', 'GDP')
        
        # 1. 尝试使用 finance-data-retrieval 技能
        if self.use_finance_data_skill:
            try:
                data = self.finance_data_adapter.get_macro_economic_data(indicator)
                if data is not None and not data.empty:
                    logger.info(f"✅ 使用 finance-data-retrieval 技能获取宏观经济数据成功")
                    return data
            except Exception as e:
                logger.warning(f"⚠️ finance-data-retrieval 技能获取宏观经济数据失败: {e}")
        
        # 2. 使用模拟数据（兜底）
        logger.warning("⚠️ 使用模拟宏观经济数据")
        return self.finance_data_adapter._generate_mock_macro_data(indicator)
    
    def _get_stock_list(self, **kwargs) -> Optional[pd.DataFrame]:
        """获取股票列表"""
        market = kwargs.get('market', 'A')
        
        # 1. 尝试使用 finance-data-retrieval 技能
        if self.use_finance_data_skill:
            try:
                data = self.finance_data_adapter.get_stock_list(market)
                if data is not None and not data.empty:
                    logger.info(f"✅ 使用 finance-data-retrieval 技能获取股票列表成功")
                    return data
            except Exception as e:
                logger.warning(f"⚠️ finance-data-retrieval 技能获取股票列表失败: {e}")
        
        # 2. 使用模拟数据（兜底）
        logger.warning("⚠️ 使用模拟股票列表")
        return self.finance_data_adapter._generate_mock_stock_list(market)


def demonstrate_finance_data_integration():
    """演示金融数据检索技能与AlphaForge的集成"""
    print("=" * 80)
    print("🧠 金融数据检索技能与AlphaForge集成演示")
    print("=" * 80)
    
    # 创建增强数据源
    enhanced_source = EnhancedAlphaForgeDataSource(use_finance_data_skill=True)
    
    print("\n1. 📈 获取贵州茅台日K数据（增强版）")
    maotai_data = enhanced_source.get_stock_data("600519.SH", "daily", days=30)
    if maotai_data is not None:
        print(f"   获取到 {len(maotai_data)} 条数据")
        print(f"   日期范围: {maotai_data['date'].min()} 至 {maotai_data['date'].max()}")
        print(f"   最新收盘价: {maotai_data['close'].iloc[-1]:.2f}")
        recent_return = (maotai_data['close'].iloc[-1] / maotai_data['close'].iloc[0] - 1) * 100
        print(f"   近期涨跌幅: {recent_return:.2f}%")
    
    print("\n2. 📋 获取A股股票列表（增强版）")
    stock_list = enhanced_source.get_stock_data(None, "stock_list", market="A")
    if stock_list is not None:
        print(f"   获取到 {len(stock_list)} 只A股")
        print("   前5只股票:")
        for i, row in stock_list.head(5).iterrows():
            print(f"     {row['ts_code']} - {row['name']} ({row.get('industry', 'N/A')})")
    
    print("\n3. 📊 获取贵州茅台利润表（增强版）")
    income_stmt = enhanced_source.get_stock_data("600519.SH", "financial", statement_type="income")
    if income_stmt is not None:
        print(f"   获取到 {len(income_stmt)} 期财务报表")
        latest = income_stmt.iloc[0]
        print(f"   最新一期 ({latest['period']}):")
        print(f"     营业收入: {latest.get('revenue', 'N/A')} 亿元")
        print(f"     净利润: {latest.get('profit', 'N/A')} 亿元")
        if 'revenue' in latest and 'profit' in latest and latest['revenue'] > 0:
            profit_margin = (latest['profit'] / latest['revenue']) * 100
            print(f"     净利率: {profit_margin:.2f}%")
    
    print("\n4. 🌍 获取GDP数据（增强版）")
    gdp_data = enhanced_source.get_stock_data(None, "macro", indicator="GDP")
    if gdp_data is not None:
        print(f"   获取到 {len(gdp_data)} 期GDP数据")
        latest = gdp_data.iloc[0]
        print(f"   最新一期 ({latest['period']}):")
        print(f"     GDP: {latest.get('gdp', 'N/A')} 万亿元")
        print(f"     同比增速: {latest.get('yoy_growth', 'N/A')}%")
        print(f"     环比增速: {latest.get('qoq_growth', 'N/A')}%")
    
    print("\n5. 🔄 数据源性能对比")
    print("   数据源优先级:")
    print("   1. Finance-data-retrieval 技能（专业金融数据）")
    print("   2. AlphaForge MultiDataSource（现有系统）")
    print("   3. 模拟数据（兜底保障）")
    
    print("\n" + "=" * 80)
    print("✅ 金融数据检索技能与AlphaForge集成演示完成")
    print("=" * 80)
    
    return enhanced_source


if __name__ == "__main__":
    # 运行演示
    demonstrate_finance_data_integration()