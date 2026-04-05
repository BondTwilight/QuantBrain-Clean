#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QuantBrain 自主进化量化系统
核心系统框架 - 整合所有现有资产，实现持续学习进化
"""

import os
import sys
import json
import pickle
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import pandas as pd
import numpy as np

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('quantbrain_evolution.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ExperienceDatabase:
    """经验数据库 - 记录所有决策和结果"""
    
    def __init__(self, db_path: str = "experience_db.pkl"):
        self.db_path = db_path
        self.experiences = self._load_experiences()
        
    def _load_experiences(self) -> List[Dict]:
        """加载经验数据"""
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                logger.error(f"加载经验数据库失败: {e}")
                return []
        return []
    
    def _save_experiences(self):
        """保存经验数据"""
        try:
            with open(self.db_path, 'wb') as f:
                pickle.dump(self.experiences, f)
        except Exception as e:
            logger.error(f"保存经验数据库失败: {e}")
    
    def record_decision(self, stock_code: str, decision: str, 
                       rationale: str, confidence: float) -> str:
        """记录决策"""
        experience_id = f"exp_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{stock_code}"
        
        experience = {
            'id': experience_id,
            'timestamp': datetime.now().isoformat(),
            'stock_code': stock_code,
            'decision': decision,  # BUY/SELL/HOLD
            'rationale': rationale,
            'confidence': confidence,
            'result': None,  # 后续更新
            'profit_loss': None,
            'lessons_learned': None
        }
        
        self.experiences.append(experience)
        self._save_experiences()
        logger.info(f"记录决策: {experience_id} - {stock_code} - {decision}")
        return experience_id
    
    def update_result(self, experience_id: str, result: str, 
                     profit_loss: float, lessons_learned: str):
        """更新决策结果"""
        for exp in self.experiences:
            if exp['id'] == experience_id:
                exp['result'] = result
                exp['profit_loss'] = profit_loss
                exp['lessons_learned'] = lessons_learned
                exp['updated_at'] = datetime.now().isoformat()
                self._save_experiences()
                logger.info(f"更新结果: {experience_id} - 盈亏: {profit_loss}")
                return True
        return False
    
    def calculate_success_rate(self, days: int = 30) -> Dict:
        """计算成功率"""
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_exps = [
            exp for exp in self.experiences
            if exp.get('result') and datetime.fromisoformat(exp['timestamp']) > cutoff_date
        ]
        
        if not recent_exps:
            return {'total': 0, 'successful': 0, 'rate': 0.0}
        
        successful = sum(1 for exp in recent_exps if exp['result'] == 'SUCCESS')
        total = len(recent_exps)
        
        return {
            'total': total,
            'successful': successful,
            'rate': successful / total if total > 0 else 0.0
        }
    
    def find_success_patterns(self) -> List[Dict]:
        """发现成功模式"""
        successful_exps = [exp for exp in self.experiences if exp.get('result') == 'SUCCESS']
        
        patterns = []
        if successful_exps:
            # 按股票代码分组
            stock_patterns = {}
            for exp in successful_exps:
                stock = exp['stock_code']
                if stock not in stock_patterns:
                    stock_patterns[stock] = []
                stock_patterns[stock].append(exp)
            
            # 找出成功率高的股票
            for stock, exps in stock_patterns.items():
                if len(exps) >= 3:  # 至少有3次成功记录
                    avg_confidence = np.mean([exp['confidence'] for exp in exps])
                    patterns.append({
                        'stock': stock,
                        'success_count': len(exps),
                        'avg_confidence': avg_confidence,
                        'rationales': [exp['rationale'] for exp in exps[:3]]  # 取前3个理由
                    })
        
        return patterns


class StrategyEvolution:
    """策略进化器 - 基于经验进化策略"""
    
    def __init__(self, experience_db: ExperienceDatabase):
        self.experience_db = experience_db
        self.strategies = self._load_strategies()
        
    def _load_strategies(self) -> List[Dict]:
        """加载策略"""
        strategies_path = "evolved_strategies.json"
        if os.path.exists(strategies_path):
            try:
                with open(strategies_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载策略失败: {e}")
                return []
        return []
    
    def _save_strategies(self):
        """保存策略"""
        strategies_path = "evolved_strategies.json"
        try:
            with open(strategies_path, 'w', encoding='utf-8') as f:
                json.dump(self.strategies, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存策略失败: {e}")
    
    def evolve_based_on_experience(self):
        """基于经验进化策略"""
        success_patterns = self.experience_db.find_success_patterns()
        success_rate = self.experience_db.calculate_success_rate()
        
        # 创建新策略或调整现有策略
        new_strategy = {
            'id': f"strategy_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'created_at': datetime.now().isoformat(),
            'based_on_experience_count': len(success_patterns),
            'success_rate': success_rate['rate'],
            'patterns_used': success_patterns,
            'parameters': self._generate_parameters(success_patterns),
            'performance_score': 0.0,  # 初始分数
            'test_results': []
        }
        
        self.strategies.append(new_strategy)
        self._save_strategies()
        logger.info(f"创建新策略: {new_strategy['id']}")
        
        return new_strategy
    
    def _generate_parameters(self, patterns: List[Dict]) -> Dict:
        """基于成功模式生成策略参数"""
        if not patterns:
            return {
                'factor_weights': {'value': 0.25, 'momentum': 0.20, 'volatility': 0.20, 
                                 'volume_price': 0.20, 'size_quality': 0.15},
                'rebalance_frequency': 'weekly',
                'position_limit': 0.05,
                'stop_loss': -0.08
            }
        
        # 基于成功模式调整参数
        avg_confidence = np.mean([p['avg_confidence'] for p in patterns])
        
        # 根据平均置信度调整权重
        if avg_confidence > 0.7:
            # 高置信度：增加动量因子权重
            factor_weights = {'value': 0.20, 'momentum': 0.30, 'volatility': 0.20, 
                            'volume_price': 0.15, 'size_quality': 0.15}
        elif avg_confidence > 0.5:
            # 中等置信度：平衡权重
            factor_weights = {'value': 0.25, 'momentum': 0.20, 'volatility': 0.20, 
                            'volume_price': 0.20, 'size_quality': 0.15}
        else:
            # 低置信度：保守权重
            factor_weights = {'value': 0.30, 'momentum': 0.15, 'volatility': 0.25, 
                            'volume_price': 0.15, 'size_quality': 0.15}
        
        return {
            'factor_weights': factor_weights,
            'rebalance_frequency': 'weekly',
            'position_limit': 0.05,
            'stop_loss': -0.08 if avg_confidence > 0.6 else -0.05  # 低置信度时更严格止损
        }
    
    def select_best_strategy(self) -> Optional[Dict]:
        """选择最佳策略"""
        if not self.strategies:
            return None
        
        # 按性能分数排序
        scored_strategies = []
        for strategy in self.strategies:
            score = self._calculate_strategy_score(strategy)
            scored_strategies.append((score, strategy))
        
        scored_strategies.sort(reverse=True, key=lambda x: x[0])
        
        if scored_strategies:
            best_score, best_strategy = scored_strategies[0]
            logger.info(f"选择最佳策略: {best_strategy['id']} - 分数: {best_score}")
            return best_strategy
        
        return None
    
    def _calculate_strategy_score(self, strategy: Dict) -> float:
        """计算策略分数"""
        base_score = strategy.get('success_rate', 0.0) * 100
        
        # 考虑经验数量
        experience_count = strategy.get('based_on_experience_count', 0)
        experience_bonus = min(experience_count * 0.5, 20)  # 最多加20分
        
        # 考虑测试结果
        test_results = strategy.get('test_results', [])
        if test_results:
            avg_test_score = np.mean([r.get('score', 0) for r in test_results])
            test_bonus = avg_test_score * 10
        else:
            test_bonus = 0
        
        return base_score + experience_bonus + test_bonus


class SkillOrchestrator:
    """技能协调器 - 管理所有技能调用"""
    
    def __init__(self):
        self.skills = {
            'trading-analysis': self._mock_trading_analysis,
            'finance-data': self._mock_finance_data,
            'data-analysis': self._mock_data_analysis,
            'web-search': self._mock_web_search
        }
        self.skill_history = []
    
    def route_request(self, user_query: str) -> Dict:
        """路由用户请求到合适的技能"""
        query_lower = user_query.lower()
        
        # 技能路由逻辑
        if any(keyword in query_lower for keyword in ['该不该买', '投资分析', '买卖决策', '加仓减仓', '仓位建议']):
            primary_skill = 'trading-analysis'
            supporting_skills = ['finance-data', 'web-search']
        elif any(keyword in query_lower for keyword in ['查股价', '看行情', '财报数据', '财务数据']):
            primary_skill = 'finance-data'
            supporting_skills = []
        elif any(keyword in query_lower for keyword in ['数据分析', '因子分析', '可视化']):
            primary_skill = 'data-analysis'
            supporting_skills = ['finance-data']
        else:
            primary_skill = 'web-search'
            supporting_skills = []
        
        route_info = {
            'query': user_query,
            'primary_skill': primary_skill,
            'supporting_skills': supporting_skills,
            'timestamp': datetime.now().isoformat()
        }
        
        self.skill_history.append(route_info)
        logger.info(f"路由请求: {user_query} -> {primary_skill}")
        
        return route_info
    
    def execute_skills(self, route_info: Dict) -> Dict:
        """执行技能"""
        primary_result = self._execute_skill(route_info['primary_skill'], route_info['query'])
        
        supporting_results = {}
        for skill_name in route_info['supporting_skills']:
            supporting_results[skill_name] = self._execute_skill(skill_name, route_info['query'])
        
        return {
            'primary': primary_result,
            'supporting': supporting_results,
            'integrated': self._integrate_results(primary_result, supporting_results)
        }
    
    def _execute_skill(self, skill_name: str, query: str) -> Dict:
        """执行单个技能（模拟）"""
        if skill_name in self.skills:
            return self.skills[skill_name](query)
        return {'error': f'技能未找到: {skill_name}'}
    
    def _integrate_results(self, primary: Dict, supporting: Dict) -> Dict:
        """整合结果"""
        integrated = {
            'summary': primary.get('summary', ''),
            'confidence': primary.get('confidence', 0.5),
            'data_sources': [],
            'recommendations': primary.get('recommendations', [])
        }
        
        # 添加数据源信息
        if primary.get('data_source'):
            integrated['data_sources'].append(primary['data_source'])
        
        for skill_name, result in supporting.items():
            if result.get('data_source'):
                integrated['data_sources'].append(f"{skill_name}: {result['data_source']}")
        
        return integrated
    
    # 模拟技能函数
    def _mock_trading_analysis(self, query: str) -> Dict:
        return {
            'skill': 'trading-analysis',
            'summary': '基于多角色辩论的投资分析',
            'decision': 'BUY',  # 或 SELL/HOLD
            'confidence': 0.75,
            'rationale': '技术面显示上涨趋势，基本面稳健，市场情绪积极',
            'data_source': '多源数据整合分析',
            'recommendations': ['建议分批建仓', '设置止损位-8%', '关注下周财报']
        }
    
    def _mock_finance_data(self, query: str) -> Dict:
        return {
            'skill': 'finance-data',
            'summary': '金融数据检索结果',
            'data': '模拟数据',
            'data_source': 'Tushare Pro API',
            'timestamp': datetime.now().isoformat()
        }
    
    def _mock_data_analysis(self, query: str) -> Dict:
        return {
            'skill': 'data-analysis',
            'summary': '数据分析结果',
            'insights': ['因子有效性分析完成', '相关性矩阵生成'],
            'visualizations': ['factor_heatmap.html', 'performance_chart.html'],
            'data_source': '本地数据分析'
        }
    
    def _mock_web_search(self, query: str) -> Dict:
        return {
            'skill': 'web-search',
            'summary': '网络搜索信息',
            'news': ['相关新闻1', '相关新闻2'],
            'sentiment': 'positive',
            'data_source': '网络搜索聚合'
        }


class QuantBrainEvolutionSystem:
    """QuantBrain 自主进化量化系统 - 主类"""
    
    def __init__(self):
        logger.info("初始化 QuantBrain 自主进化量化系统")
        
        # 核心组件
        self.experience_db = ExperienceDatabase()
        self.strategy_evolver = StrategyEvolution(self.experience_db)
        self.skill_orchestrator = SkillOrchestrator()
        
        # 系统状态
        self.system_status = {
            'initialized_at': datetime.now().isoformat(),
            'total_decisions': 0,
            'success_rate': 0.0,
            'active_strategy': None,
            'last_evolution': None
        }
        
        # 加载现有策略
        self._load_existing_assets()
        
        logger.info("系统初始化完成")
    
    def _load_existing_assets(self):
        """加载现有资产"""
        # 这里可以加载之前开发的所有有用代码
        logger.info("加载现有资产...")
        
        # 示例：加载现有策略文件
        strategy_file = "quantbrain_full_strategy.json"
        if os.path.exists(strategy_file):
            try:
                with open(strategy_file, 'r', encoding='utf-8') as f:
                    existing_strategy = json.load(f)
                    logger.info(f"加载现有策略: {existing_strategy.get('name', '未知')}")
            except Exception as e:
                logger.error(f"加载现有策略失败: {e}")
    
    def analyze_and_decide(self, stock_code: str, user_context: str = "") -> Dict:
        """分析并做出决策"""
        logger.info(f"分析股票: {stock_code}")
        
        # 1. 路由请求到合适技能
        query = f"分析{stock_code}股票，{user_context}" if user_context else f"分析{stock_code}股票"
        route_info = self.skill_orchestrator.route_request(query)
        
        # 2. 执行技能分析
        skill_results = self.skill_orchestrator.execute_skills(route_info)
        
        # 3. 获取最佳策略
        best_strategy = self.strategy_evolver.select_best_strategy()
        
        # 4. 生成决策
        decision = self._generate_decision(stock_code, skill_results, best_strategy)
        
        # 5. 记录决策
        exp_id = self.experience_db.record_decision(
            stock_code=stock_code,
            decision=decision['action'],
            rationale=decision['rationale'],
            confidence=decision['confidence']
        )
        
        # 6. 更新系统状态
        self.system_status['total_decisions'] += 1
        success_rate = self.experience_db.calculate_success_rate()
        self.system_status['success_rate'] = success_rate['rate']
        
        # 7. 返回结果
        result = {
            'stock': stock_code,
            'decision': decision,
            'analysis': skill_results['integrated'],
            'strategy_used': best_strategy['id'] if best_strategy else None,
            'experience_id': exp_id,
            'system_status': {
                'total_decisions': self.system_status['total_decisions'],
                'success_rate': self.system_status['success_rate']
            }
        }
        
        logger.info(f"决策完成: {stock_code} -> {decision['action']}")
        return result
    
    def _generate_decision(self, stock_code: str, skill_results: Dict, strategy: Optional[Dict]) -> Dict:
        """生成决策"""
        integrated = skill_results['integrated']
        
        # 基于技能结果生成决策
        if integrated.get('confidence', 0) > 0.7:
            action = 'BUY'
        elif integrated.get('confidence', 0) > 0.4:
            action = 'HOLD'
        else:
            action = 'SELL'
        
        # 如果有策略，调整决策
        if strategy:
            strategy_params = strategy.get('parameters', {})
            # 这里可以根据策略参数进一步调整决策
        
        return {
            'action': action,
            'confidence': integrated.get('confidence', 0.5),
            'rationale': integrated.get('summary', '基于综合分析'),
            'timestamp': datetime.now().isoformat()
        }
    
    def learn_from_feedback(self, experience_id: str, actual_result: str, 
                           profit_loss: float, user_feedback: str = ""):
        """从反馈中学习"""
        logger.info(f"学习反馈: {experience_id} - 结果: {actual_result}")
        
        # 更新经验数据库
        success = actual_result.upper() in ['SUCCESS', 'WIN', 'PROFIT']
        result_label = 'SUCCESS' if success else 'FAILURE'
        
        lessons = f"实际结果: {actual_result}, 盈亏: {profit_loss}"
        if user_feedback:
            lessons += f", 用户反馈: {user_feedback}"
        
        updated = self.experience_db.update_result(
            experience_id, result_label, profit_loss, lessons
        )
        
        if updated:
            # 触发策略进化
            self._trigger_strategy_evolution()
            
            # 更新系统状态
            self.system_status['last_evolution'] = datetime.now().isoformat()
            
            logger.info(f"学习完成，触发策略进化")
            return True
        
        return False
    
    def _trigger_strategy_evolution(self):
        """触发策略进化"""
        logger.info("触发策略进化")
        
        # 检查是否需要进化
        success_rate = self.experience_db.calculate_success_rate(days=7)
        
        if success_rate['total'] >= 5:  # 至少有5次近期决策
            if success_rate['rate'] < 0.6:  # 成功率低于60%
                logger.info("成功率较低，触发策略进化")
                new_strategy = self.strategy_evolver.evolve_based_on_experience()
                self.system_status['active_strategy'] = new_strategy['id']
    
    def get_system_status(self) -> Dict:
        """获取系统状态"""
        success_rate = self.experience_db.calculate_success_rate()
        patterns = self.experience_db.find_success_patterns()
        
        return {
            **self.system_status,
            'current_success_rate': success_rate,
            'success_patterns_count': len(patterns),
            'total_experiences': len(self.experience_db.experiences),
            'total_strategies': len(self.strategy_evolver.strategies)
        }
    
    def generate_report(self) -> Dict:
        """生成系统报告"""
        status = self.get_system_status()
        patterns = self.experience_db.find_success_patterns()
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'system_status': status,
            'success_patterns': patterns[:5],  # 前5个成功模式
            'recent_decisions': self.experience_db.experiences[-10:],  # 最近10个决策
            'top_strategies': sorted(
                self.strategy_evolver.strategies,
                key=lambda s: self.strategy_evolver._calculate_strategy_score(s),
                reverse=True
            )[:3],  # 前3个策略
            'recommendations': self._generate_recommendations(status, patterns)
        }
        
        return report
    
    def _generate_recommendations(self, status: Dict, patterns: List[Dict]) -> List[str]:
        """生成推荐"""
        recommendations = []
        
        # 基于成功率推荐
        success_rate = status['current_success_rate']['rate']
        if success_rate < 0.5:
            recommendations.append("当前成功率较低，建议减少交易频率，专注成功率高的模式")
        elif success_rate > 0.7:
            recommendations.append("当前成功率较高，可以适当增加交易规模")
        
        # 基于成功模式推荐
        if patterns:
            top_stocks = [p['stock'] for p in patterns[:3]]
            recommendations.append(f"重点关注股票: {', '.join(top_stocks)}")
        
        # 基于决策数量推荐
        total_decisions = status['total_decisions']
        if total_decisions < 10:
            recommendations.append("决策样本较少，建议积累更多经验数据")
        
        return recommendations


# 使用示例
if __name__ == "__main__":
    # 创建系统实例
    system = QuantBrainEvolutionSystem()
    
    # 获取系统状态
    status = system.get_system_status()
    print("系统状态:", json.dumps(status, ensure_ascii=False, indent=2))
    
    # 示例：分析股票
    result = system.analyze_and_decide("000001.SZ", "该不该买入？")
    print("\n分析结果:", json.dumps(result, ensure_ascii=False, indent=2))
    
    # 示例：学习反馈
    # system.learn_from_feedback(result['experience_id'], "SUCCESS", 0.05, "决策正确")
    
    # 生成报告
    report = system.generate_report()
    print("\n系统报告已生成")
    
    # 保存报告
    with open('system_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print("系统初始化完成，准备为您提升A股赚钱概率！")