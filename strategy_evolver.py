"""
策略进化器 (StrategyEvolver)
负责交易策略的自动进化和优化
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import pickle
import random
from enum import Enum
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EvolutionType(Enum):
    MUTATION = "mutation"  # 突变
    CROSSOVER = "crossover"  # 交叉
    SELECTION = "selection"  # 选择
    HYBRID = "hybrid"  # 混合


class StrategyType(Enum):
    MOMENTUM = "momentum"  # 动量策略
    MEAN_REVERSION = "mean_reversion"  # 均值回归
    BREAKOUT = "breakout"  # 突破策略
    PAIRS_TRADING = "pairs_trading"  # 配对交易
    ARBITRAGE = "arbitrage"  # 套利策略
    MACHINE_LEARNING = "machine_learning"  # 机器学习策略


@dataclass
class StrategyGene:
    """策略基因（参数）"""
    name: str
    value: Any
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    step: Optional[Any] = None
    data_type: str = "float"  # float, int, bool, categorical
    
    def mutate(self, mutation_rate: float = 0.1) -> 'StrategyGene':
        """基因突变"""
        if random.random() > mutation_rate:
            return self
        
        mutated_gene = StrategyGene(
            name=self.name,
            value=self.value,
            min_value=self.min_value,
            max_value=self.max_value,
            step=self.step,
            data_type=self.data_type
        )
        
        if self.data_type == "float":
            # 添加随机扰动
            if self.min_value is not None and self.max_value is not None:
                range_size = self.max_value - self.min_value
                perturbation = random.uniform(-range_size * 0.1, range_size * 0.1)
                new_value = self.value + perturbation
                new_value = max(self.min_value, min(self.max_value, new_value))
                mutated_gene.value = round(new_value, 4)
        
        elif self.data_type == "int":
            if self.min_value is not None and self.max_value is not None:
                step = self.step or 1
                perturbation = random.randint(-2, 2) * step
                new_value = self.value + perturbation
                new_value = max(self.min_value, min(self.max_value, new_value))
                mutated_gene.value = new_value
        
        elif self.data_type == "bool":
            mutated_gene.value = not self.value
        
        elif self.data_type == "categorical":
            # 随机选择其他类别
            if isinstance(self.value, list):
                mutated_gene.value = random.choice(self.value)
        
        return mutated_gene


@dataclass
class StrategyChromosome:
    """策略染色体（一组基因）"""
    strategy_id: str
    genes: Dict[str, StrategyGene]
    strategy_type: StrategyType
    fitness: float = 0.0
    created_at: datetime = None
    parent_ids: List[str] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.parent_ids is None:
            self.parent_ids = []
    
    def get_params(self) -> Dict[str, Any]:
        """获取策略参数"""
        return {name: gene.value for name, gene in self.genes.items()}
    
    def mutate(self, mutation_rate: float = 0.1) -> 'StrategyChromosome':
        """染色体突变"""
        mutated_genes = {}
        for name, gene in self.genes.items():
            mutated_genes[name] = gene.mutate(mutation_rate)
        
        return StrategyChromosome(
            strategy_id=f"{self.strategy_id}_mutated_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            genes=mutated_genes,
            strategy_type=self.strategy_type,
            parent_ids=[self.strategy_id]
        )
    
    def crossover(self, other: 'StrategyChromosome', crossover_rate: float = 0.7) -> 'StrategyChromosome':
        """染色体交叉"""
        if self.strategy_type != other.strategy_type:
            raise ValueError("策略类型必须相同才能交叉")
        
        child_genes = {}
        for name in self.genes.keys():
            if name in other.genes:
                if random.random() < crossover_rate:
                    # 从另一个父代继承
                    child_genes[name] = StrategyGene(
                        name=name,
                        value=other.genes[name].value,
                        min_value=other.genes[name].min_value,
                        max_value=other.genes[name].max_value,
                        step=other.genes[name].step,
                        data_type=other.genes[name].data_type
                    )
                else:
                    # 从当前父代继承
                    child_genes[name] = StrategyGene(
                        name=name,
                        value=self.genes[name].value,
                        min_value=self.genes[name].min_value,
                        max_value=self.genes[name].max_value,
                        step=self.genes[name].step,
                        data_type=self.genes[name].data_type
                    )
        
        return StrategyChromosome(
            strategy_id=f"child_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            genes=child_genes,
            strategy_type=self.strategy_type,
            parent_ids=[self.strategy_id, other.strategy_id]
        )
    
    def calculate_hash(self) -> str:
        """计算染色体哈希值（用于去重）"""
        params_str = json.dumps(self.get_params(), sort_keys=True, default=str)
        hash_input = f"{self.strategy_type.value}_{params_str}"
        return hashlib.md5(hash_input.encode()).hexdigest()[:8]


@dataclass
class StrategyPerformance:
    """策略性能指标"""
    strategy_id: str
    sharpe_ratio: float
    total_return: float
    max_drawdown: float
    win_rate: float
    profit_factor: float
    trades_count: int
    avg_trade_return: float
    volatility: float
    calmar_ratio: float
    sortino_ratio: float
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def get_composite_score(self, weights: Optional[Dict[str, float]] = None) -> float:
        """获取综合评分"""
        if weights is None:
            weights = {
                "sharpe_ratio": 0.25,
                "total_return": 0.20,
                "max_drawdown": -0.15,  # 负权重，因为回撤越小越好
                "win_rate": 0.15,
                "profit_factor": 0.15,
                "calmar_ratio": 0.10
            }
        
        score = 0.0
        for metric, weight in weights.items():
            value = getattr(self, metric, 0)
            score += value * weight
        
        return score


@dataclass
class EvolutionResult:
    """进化结果"""
    best_strategy: StrategyChromosome
    best_fitness: float
    avg_fitness: float
    generations_completed: int
    total_strategies_evaluated: int
    evolution_history: List[Dict]
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class StrategyEvolver:
    """策略进化器"""
    
    def __init__(self, config: Dict):
        self.config = config
        
        # 配置
        self.evolution_config = config.get("strategy_evolution", {
            "population_size": 20,
            "mutation_rate": 0.1,
            "crossover_rate": 0.7,
            "elitism_count": 2,  # 精英保留数量
            "max_generations": 50,
            "fitness_weights": {
                "sharpe_ratio": 0.25,
                "total_return": 0.20,
                "max_drawdown": -0.15,
                "win_rate": 0.15,
                "profit_factor": 0.15,
                "calmar_ratio": 0.10
            },
            "diversity_threshold": 0.3,  # 多样性阈值
            "novelty_bonus": 0.1  # 新颖性奖励
        })
        
        # 策略存储
        self.strategy_population: Dict[str, StrategyChromosome] = {}  # strategy_id -> chromosome
        self.strategy_performance: Dict[str, List[StrategyPerformance]] = {}  # strategy_id -> performance history
        self.evolution_history: List[Dict] = []  # 进化历史
        
        # 基因库（用于初始化）
        self.gene_templates = self._initialize_gene_templates()
        
        logger.info("StrategyEvolver初始化完成")
    
    def _initialize_gene_templates(self) -> Dict[StrategyType, Dict[str, StrategyGene]]:
        """初始化基因模板"""
        templates = {}
        
        # 动量策略基因模板
        templates[StrategyType.MOMENTUM] = {
            "lookback_period": StrategyGene(
                name="lookback_period",
                value=20,
                min_value=5,
                max_value=60,
                step=5,
                data_type="int"
            ),
            "momentum_threshold": StrategyGene(
                name="momentum_threshold",
                value=0.05,
                min_value=0.01,
                max_value=0.20,
                step=0.01,
                data_type="float"
            ),
            "position_size": StrategyGene(
                name="position_size",
                value=0.1,
                min_value=0.01,
                max_value=0.5,
                step=0.01,
                data_type="float"
            ),
            "stop_loss": StrategyGene(
                name="stop_loss",
                value=0.10,
                min_value=0.01,
                max_value=0.30,
                step=0.01,
                data_type="float"
            ),
            "take_profit": StrategyGene(
                name="take_profit",
                value=0.20,
                min_value=0.05,
                max_value=0.50,
                step=0.01,
                data_type="float"
            )
        }
        
        # 均值回归策略基因模板
        templates[StrategyType.MEAN_REVERSION] = {
            "lookback_period": StrategyGene(
                name="lookback_period",
                value=20,
                min_value=5,
                max_value=60,
                step=5,
                data_type="int"
            ),
            "std_dev_multiplier": StrategyGene(
                name="std_dev_multiplier",
                value=2.0,
                min_value=1.0,
                max_value=3.0,
                step=0.1,
                data_type="float"
            ),
            "reversion_threshold": StrategyGene(
                name="reversion_threshold",
                value=0.5,
                min_value=0.1,
                max_value=1.0,
                step=0.1,
                data_type="float"
            ),
            "position_size": StrategyGene(
                name="position_size",
                value=0.1,
                min_value=0.01,
                max_value=0.5,
                step=0.01,
                data_type="float"
            )
        }
        
        # 突破策略基因模板
        templates[StrategyType.BREAKOUT] = {
            "resistance_lookback": StrategyGene(
                name="resistance_lookback",
                value=20,
                min_value=5,
                max_value=60,
                step=5,
                data_type="int"
            ),
            "support_lookback": StrategyGene(
                name="support_lookback",
                value=20,
                min_value=5,
                max_value=60,
                step=5,
                data_type="int"
            ),
            "breakout_confirmation": StrategyGene(
                name="breakout_confirmation",
                value=0.03,
                min_value=0.01,
                max_value=0.10,
                step=0.01,
                data_type="float"
            ),
            "position_size": StrategyGene(
                name="position_size",
                value=0.1,
                min_value=0.01,
                max_value=0.5,
                step=0.01,
                data_type="float"
            )
        }
        
        return templates
    
    def initialize_population(self, strategy_type: StrategyType, size: Optional[int] = None) -> List[StrategyChromosome]:
        """初始化策略种群"""
        if size is None:
            size = self.evolution_config["population_size"]
        
        if strategy_type not in self.gene_templates:
            raise ValueError(f"不支持的策略类型: {strategy_type}")
        
        population = []
        gene_template = self.gene_templates[strategy_type]
        
        for i in range(size):
            # 随机初始化基因
            genes = {}
            for name, template_gene in gene_template.items():
                if template_gene.data_type == "float":
                    if template_gene.min_value is not None and template_gene.max_value is not None:
                        value = random.uniform(template_gene.min_value, template_gene.max_value)
                        if template_gene.step:
                            # 对齐到步长
                            steps = int((value - template_gene.min_value) / template_gene.step)
                            value = template_gene.min_value + steps * template_gene.step
                        value = round(value, 4)
                
                elif template_gene.data_type == "int":
                    if template_gene.min_value is not None and template_gene.max_value is not None:
                        step = template_gene.step or 1
                        possible_values = list(range(
                            template_gene.min_value, 
                            template_gene.max_value + 1, 
                            step
                        ))
                        value = random.choice(possible_values)
                
                elif template_gene.data_type == "bool":
                    value = random.choice([True, False])
                
                elif template_gene.data_type == "categorical":
                    value = random.choice(template_gene.value) if isinstance(template_gene.value, list) else template_gene.value
                
                else:
                    value = template_gene.value
                
                genes[name] = StrategyGene(
                    name=name,
                    value=value,
                    min_value=template_gene.min_value,
                    max_value=template_gene.max_value,
                    step=template_gene.step,
                    data_type=template_gene.data_type
                )
            
            strategy_id = f"{strategy_type.value}_init_{i+1:03d}"
            chromosome = StrategyChromosome(
                strategy_id=strategy_id,
                genes=genes,
                strategy_type=strategy_type
            )
            
            population.append(chromosome)
            self.strategy_population[strategy_id] = chromosome
        
        logger.info(f"初始化策略种群: {strategy_type.value}, 大小: {size}")
        return population
    
    def evaluate_strategy(self, 
                         strategy_chromosome: StrategyChromosome,
                         market_data: pd.DataFrame,
                         evaluation_function: Callable[[Dict[str, Any], pd.DataFrame], StrategyPerformance]) -> StrategyPerformance:
        """评估策略性能"""
        try:
            # 获取策略参数
            params = strategy_chromosome.get_params()
            
            # 使用评估函数计算性能
            performance = evaluation_function(params, market_data)
            
            # 计算适应度
            fitness_weights = self.evolution_config["fitness_weights"]
            strategy_chromosome.fitness = performance.get_composite_score(fitness_weights)
            
            # 记录性能
            if strategy_chromosome.strategy_id not in self.strategy_performance:
                self.strategy_performance[strategy_chromosome.strategy_id] = []
            
            self.strategy_performance[strategy_chromosome.strategy_id].append(performance)
            
            logger.debug(f"策略评估: {strategy_chromosome.strategy_id}, 适应度: {strategy_chromosome.fitness:.4f}")
            
            return performance
            
        except Exception as e:
            logger.error(f"策略评估失败: {e}")
            # 返回一个低性能指标
            return StrategyPerformance(
                strategy_id=strategy_chromosome.strategy_id,
                sharpe_ratio=-1.0,
                total_return=-0.5,
                max_drawdown=0.5,
                win_rate=0.3,
                profit_factor=0.8,
                trades_count=0,
                avg_trade_return=-0.01,
                volatility=0.2,
                calmar_ratio=-1.0,
                sortino_ratio=-1.0
            )
    
    def select_parents(self, population: List[StrategyChromosome], selection_method: str = "tournament") -> List[StrategyChromosome]:
        """选择父代"""
        if not population:
            return []
        
        if selection_method == "tournament":
            # 锦标赛选择
            tournament_size = min(3, len(population))
            selected = []
            
            while len(selected) < len(population):
                # 随机选择 tournament_size 个个体
                tournament = random.sample(population, tournament_size)
                # 选择适应度最高的
                winner = max(tournament, key=lambda x: x.fitness)
                selected.append(winner)
            
            return selected
        
        elif selection_method == "roulette":
            # 轮盘赌选择
            fitnesses = [chromosome.fitness for chromosome in population]
            min_fitness = min(fitnesses)
            
            # 确保所有适应度为非负
            adjusted_fitnesses = [f - min_fitness + 0.001 for f in fitnesses]
            total_fitness = sum(adjusted_fitnesses)
            
            if total_fitness == 0:
                return random.sample(population, len(population))
            
            probabilities = [f / total_fitness for f in adjusted_fitnesses]
            selected_indices = np.random.choice(
                range(len(population)),
                size=len(population),
                p=probabilities,
                replace=True
            )
            
            return [population[i] for i in selected_indices]
        
        else:
            raise ValueError(f"不支持的选择方法: {selection_method}")
    
    def evolve_generation(self, 
                         population: List[StrategyChromosome],
                         market_data: pd.DataFrame,
                         evaluation_function: Callable[[Dict[str, Any], pd.DataFrame], StrategyPerformance]) -> List[StrategyChromosome]:
        """进化一代"""
        if not population:
            return []
        
        # 评估当前种群
        for chromosome in population:
            self.evaluate_strategy(chromosome, market_data, evaluation_function)
        
        # 按适应度排序
        population.sort(key=lambda x: x.fitness, reverse=True)
        
        # 精英保留
        elitism_count = self.evolution_config["elitism_count"]
        new_population = population[:elitism_count].copy()
        
        # 选择父代
        parents = self.select_parents(population, "tournament")
        
        # 交叉和突变产生新个体
        mutation_rate = self.evolution_config["mutation_rate"]
        crossover_rate = self.evolution_config["crossover_rate"]
        
        while len(new_population) < len(population):
            # 选择两个父代
            parent1 = random.choice(parents)
            parent2 = random.choice(parents)
            
            if parent1.strategy_id == parent2.strategy_id:
                # 如果父代相同，只进行突变
                child = parent1.mutate(mutation_rate)
            else:
                # 尝试交叉
                if random.random() < crossover_rate:
                    try:
                        child = parent1.crossover(parent2, crossover_rate)
                        # 对交叉后的子代进行突变
                        child = child.mutate(mutation_rate)
                    except Exception as e:
                        logger.warning(f"交叉失败: {e}")
                        child = parent1.mutate(mutation_rate)
                else:
                    # 只进行突变
                    child = parent1.mutate(mutation_rate)
            
            # 检查多样性（避免重复）
            child_hash = child.calculate_hash()
            existing_hashes = {c.calculate_hash() for c in new_population}
            
            if child_hash in existing_hashes:
                # 给予新颖性奖励
                child.fitness += self.evolution_config["novelty_bonus"]
            
            new_population.append(child)
        
        # 更新策略种群存储
        for chromosome in new_population:
            self.strategy_population[chromosome.strategy_id] = chromosome
        
        # 记录进化历史
        best_fitness = max(chromosome.fitness for chromosome in new_population)
        avg_fitness = np.mean([chromosome.fitness for chromosome in new_population])
        
        self.evolution_history.append({
            "generation": len(self.evolution_history) + 1,
            "best_fitness": best_fitness,
            "avg_fitness": avg_fitness,
            "population_size": len(new_population),
            "timestamp": datetime.now().isoformat()
        })
        
        logger.info(f"第{len(self.evolution_history)}代进化完成, 最佳适应度: {best_fitness:.4f}, 平均适应度: {avg_fitness:.4f}")
        
        return new_population
    
    def run_evolution(self,
                     strategy_type: StrategyType,
                     market_data: pd.DataFrame,
                     evaluation_function: Callable[[Dict[str, Any], pd.DataFrame], StrategyPerformance],
                     generations: Optional[int] = None) -> EvolutionResult:
        """运行进化过程"""
        if generations is None:
            generations = self.evolution_config["max_generations"]
        
        # 初始化种群
        population = self.initialize_population(strategy_type)
        
        # 进化循环
        for gen in range(generations):
            logger.info(f"开始第{gen+1}/{generations}代进化")
            
            # 进化一代
            population = self.evolve_generation(population, market_data, evaluation_function)
            
            # 检查收敛条件
            if gen > 10:
                recent_best = [h["best_fitness"] for h in self.evolution_history[-10:]]
                if max(recent_best) - min(recent_best) < 0.01:
                    logger.info(f"进化在第{gen+1}代收敛")
                    break
        
        # 计算统计信息
        population.sort(key=lambda x: x.fitness, reverse=True)
        best_strategy = population[0]
        best_fitness = best_strategy.fitness
        avg_fitness = np.mean([chromosome.fitness for chromosome in population])
        
        # 计算总评估策略数
        total_strategies_evaluated = sum(len(perf) for perf in self.strategy_performance.values())
        
        logger.info(f"进化完成，最佳策略: {best_strategy.strategy_id}, 适应度: {best_fitness:.4f}")
        
        # 返回EvolutionResult对象
        return EvolutionResult(
            best_strategy=best_strategy,
            best_fitness=best_fitness,
            avg_fitness=avg_fitness,
            generations_completed=min(gen + 1, generations),
            total_strategies_evaluated=total_strategies_evaluated,
            evolution_history=self.evolution_history.copy()
        )
    
    def get_best_strategies(self, top_n: int = 5) -> List[StrategyChromosome]:
        """获取最佳策略"""
        if not self.strategy_population:
            return []
        
        # 获取所有有适应度的策略
        strategies_with_fitness = [
            chromosome for chromosome in self.strategy_population.values()
            if chromosome.fitness > 0
        ]
        
        # 按适应度排序
        strategies_with_fitness.sort(key=lambda x: x.fitness, reverse=True)
        
        return strategies_with_fitness[:top_n]
    
    def get_strategy_performance_history(self, strategy_id: str) -> List[StrategyPerformance]:
        """获取策略性能历史"""
        return self.strategy_performance.get(strategy_id, [])
    
    def get_evolution_progress(self) -> Dict[str, Any]:
        """获取进化进度"""
        if not self.evolution_history:
            return {"status": "not_started"}
        
        latest_gen = self.evolution_history[-1]
        
        return {
            "status": "completed" if len(self.evolution_history) >= self.evolution_config["max_generations"] else "in_progress",
            "current_generation": latest_gen["generation"],
            "best_fitness": latest_gen["best_fitness"],
            "avg_fitness": latest_gen["avg_fitness"],
            "total_strategies": len(self.strategy_population),
            "strategies_evaluated": sum(len(perf) for perf in self.strategy_performance.values())
        }
    
    def save_state(self, filepath: str):
        """保存状态到文件"""
        state = {
            "strategy_population": {
                strategy_id: {
                    "strategy_id": chromosome.strategy_id,
                    "genes": {
                        name: {
                            "name": gene.name,
                            "value": gene.value,
                            "min_value": gene.min_value,
                            "max_value": gene.max_value,
                            "step": gene.step,
                            "data_type": gene.data_type
                        }
                        for name, gene in chromosome.genes.items()
                    },
                    "strategy_type": chromosome.strategy_type.value,
                    "fitness": chromosome.fitness,
                    "created_at": chromosome.created_at.isoformat(),
                    "parent_ids": chromosome.parent_ids
                }
                for strategy_id, chromosome in self.strategy_population.items()
            },
            "strategy_performance": {
                strategy_id: [
                    {
                        "strategy_id": p.strategy_id,
                        "sharpe_ratio": p.sharpe_ratio,
                        "total_return": p.total_return,
                        "max_drawdown": p.max_drawdown,
                        "win_rate": p.win_rate,
                        "profit_factor": p.profit_factor,
                        "trades_count": p.trades_count,
                        "avg_trade_return": p.avg_trade_return,
                        "volatility": p.volatility,
                        "calmar_ratio": p.calmar_ratio,
                        "sortino_ratio": p.sortino_ratio,
                        "timestamp": p.timestamp.isoformat()
                    }
                    for p in performance_list
                ]
                for strategy_id, performance_list in self.strategy_performance.items()
            },
            "evolution_history": self.evolution_history,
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
            
            # 恢复策略种群
            self.strategy_population = {}
            for strategy_id, chromosome_data in state.get("strategy_population", {}).items():
                genes = {}
                for name, gene_data in chromosome_data["genes"].items():
                    genes[name] = StrategyGene(
                        name=gene_data["name"],
                        value=gene_data["value"],
                        min_value=gene_data["min_value"],
                        max_value=gene_data["max_value"],
                        step=gene_data["step"],
                        data_type=gene_data["data_type"]
                    )
                
                chromosome = StrategyChromosome(
                    strategy_id=chromosome_data["strategy_id"],
                    genes=genes,
                    strategy_type=StrategyType(chromosome_data["strategy_type"]),
                    fitness=chromosome_data["fitness"],
                    created_at=datetime.fromisoformat(chromosome_data["created_at"]),
                    parent_ids=chromosome_data["parent_ids"]
                )
                self.strategy_population[strategy_id] = chromosome
            
            # 恢复策略性能
            self.strategy_performance = {}
            for strategy_id, performance_data in state.get("strategy_performance", {}).items():
                self.strategy_performance[strategy_id] = []
                for p_data in performance_data:
                    performance = StrategyPerformance(
                        strategy_id=p_data["strategy_id"],
                        sharpe_ratio=p_data["sharpe_ratio"],
                        total_return=p_data["total_return"],
                        max_drawdown=p_data["max_drawdown"],
                        win_rate=p_data["win_rate"],
                        profit_factor=p_data["profit_factor"],
                        trades_count=p_data["trades_count"],
                        avg_trade_return=p_data["avg_trade_return"],
                        volatility=p_data["volatility"],
                        calmar_ratio=p_data["calmar_ratio"],
                        sortino_ratio=p_data["sortino_ratio"],
                        timestamp=datetime.fromisoformat(p_data["timestamp"])
                    )
                    self.strategy_performance[strategy_id].append(performance)
            
            # 恢复进化历史
            self.evolution_history = state.get("evolution_history", [])
            
            logger.info(f"状态已从 {filepath} 加载")
            
        except Exception as e:
            logger.error(f"加载状态失败: {e}")


def test_strategy_evolver():
    """测试策略进化器"""
    print("测试策略进化器...")
    
    # 创建配置
    config = {
        "strategy_evolution": {
            "population_size": 10,
            "mutation_rate": 0.1,
            "crossover_rate": 0.7,
            "elitism_count": 2,
            "max_generations": 5,
            "fitness_weights": {
                "sharpe_ratio": 0.25,
                "total_return": 0.20,
                "max_drawdown": -0.15,
                "win_rate": 0.15,
                "profit_factor": 0.15,
                "calmar_ratio": 0.10
            }
        }
    }
    
    # 创建策略进化器
    evolver = StrategyEvolver(config)
    
    # 创建测试市场数据
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
    market_data = pd.DataFrame({
        'open': np.random.randn(100).cumsum() + 100,
        'high': np.random.randn(100).cumsum() + 102,
        'low': np.random.randn(100).cumsum() + 98,
        'close': np.random.randn(100).cumsum() + 100,
        'volume': np.random.randint(1000, 10000, 100)
    }, index=dates)
    
    # 简单的评估函数
    def evaluation_function(params: Dict[str, Any], data: pd.DataFrame) -> StrategyPerformance:
        """简单的策略评估函数"""
        # 这里只是一个示例，实际应用中应该实现真实的策略回测
        lookback = params.get("lookback_period", 20)
        threshold = params.get("momentum_threshold", 0.05)
        
        # 模拟一些性能指标
        sharpe_ratio = random.uniform(-1.0, 2.0)
        total_return = random.uniform(-0.2, 0.5)
        max_drawdown = random.uniform(0.05, 0.3)
        win_rate = random.uniform(0.4, 0.7)
        
        return StrategyPerformance(
            strategy_id="test",
            sharpe_ratio=sharpe_ratio,
            total_return=total_return,
            max_drawdown=max_drawdown,
            win_rate=win_rate,
            profit_factor=random.uniform(0.8, 1.5),
            trades_count=random.randint(10, 50),
            avg_trade_return=random.uniform(-0.01, 0.03),
            volatility=random.uniform(0.1, 0.3),
            calmar_ratio=total_return / max_drawdown if max_drawdown > 0 else 0,
            sortino_ratio=sharpe_ratio * 1.2  # 简单估计
        )
    
    # 测试1: 初始化种群
    population = evolver.initialize_population(StrategyType.MOMENTUM, size=5)
    print(f"初始化种群大小: {len(population)}")
    
    # 测试2: 评估策略
    for i, chromosome in enumerate(population[:2]):
        performance = evolver.evaluate_strategy(chromosome, market_data, evaluation_function)
        print(f"策略{i+1}评估: 适应度={chromosome.fitness:.4f}, Sharpe={performance.sharpe_ratio:.4f}")
    
    # 测试3: 进化一代
    new_population = evolver.evolve_generation(population, market_data, evaluation_function)
    print(f"进化后种群大小: {len(new_population)}")
    
    # 测试4: 获取最佳策略
    best_strategies = evolver.get_best_strategies(top_n=3)
    print(f"最佳策略: {[s.strategy_id for s in best_strategies]}")
    print(f"最佳适应度: {[s.fitness for s in best_strategies]}")
    
    # 测试5: 获取进化进度
    progress = evolver.get_evolution_progress()
    print(f"进化进度: {progress}")
    
    # 测试6: 运行完整进化
    print("\n运行完整进化过程...")
    best_strategy = evolver.run_evolution(
        strategy_type=StrategyType.MOMENTUM,
        market_data=market_data,
        evaluation_function=evaluation_function,
        generations=3
    )
    print(f"进化完成，最佳策略: {best_strategy.strategy_id}, 适应度: {best_strategy.fitness:.4f}")
    
    # 测试7: 获取策略参数
    params = best_strategy.get_params()
    print(f"最佳策略参数: {params}")
    
    # 测试8: 保存状态
    evolver.save_state("test_strategy_evolver_state.pkl")
    
    print("策略进化器测试完成！")


if __name__ == "__main__":
    test_strategy_evolver()