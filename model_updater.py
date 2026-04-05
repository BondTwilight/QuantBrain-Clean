"""
模型更新器 (ModelUpdater)
负责机器学习模型的自动更新和版本管理
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import pickle
import os
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelType(Enum):
    LINEAR_REGRESSION = "linear_regression"
    RANDOM_FOREST = "random_forest"
    XGBOOST = "xgboost"
    LIGHTGBM = "lightgbm"
    NEURAL_NETWORK = "neural_network"
    SVM = "svm"


class UpdateTrigger(Enum):
    SCHEDULED = "scheduled"  # 定期更新
    PERFORMANCE_DROP = "performance_drop"  # 性能下降
    DATA_DRIFT = "data_drift"  # 数据漂移
    MANUAL = "manual"  # 手动触发


@dataclass
class ModelVersion:
    """模型版本信息"""
    model_id: str
    version: str
    model_type: ModelType
    training_data_range: Tuple[datetime, datetime]
    validation_score: float
    features: List[str]
    hyperparameters: Dict[str, Any]
    created_at: datetime
    deployed: bool = False
    deployment_time: Optional[datetime] = None


@dataclass
class ModelPerformance:
    """模型性能指标"""
    model_id: str
    version: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    sharpe_ratio: Optional[float] = None  # 对于交易策略模型
    max_drawdown: Optional[float] = None
    win_rate: Optional[float] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


@dataclass
class DataDriftMetrics:
    """数据漂移指标"""
    feature_name: str
    drift_score: float
    p_value: float
    drift_detected: bool
    timestamp: datetime


@dataclass
class RetrainingDecision:
    """重训练决策结果"""
    decision: str  # "retrain", "no_retrain", "monitor"
    confidence: float
    reasons: List[str]
    recommended_action: Optional[str] = None
    expected_improvement: Optional[float] = None


class ModelUpdater:
    """模型更新器"""
    
    def __init__(self, config: Dict):
        self.config = config
        
        # 配置
        self.update_config = config.get("model_update", {
            "performance_threshold": 0.05,  # 性能下降阈值
            "drift_threshold": 0.1,  # 数据漂移阈值
            "max_versions_to_keep": 10,  # 保留的最大版本数
            "retrain_frequency": "weekly",  # 重训练频率
            "validation_split": 0.2,  # 验证集比例
            "early_stopping_rounds": 10  # 早停轮数
        })
        
        # 模型存储
        self.model_versions: Dict[str, List[ModelVersion]] = {}  # model_id -> versions
        self.model_performance: Dict[str, List[ModelPerformance]] = {}  # model_id -> performance history
        self.data_drift_history: List[DataDriftMetrics] = []
        
        # 模型存储目录
        self.model_dir = config.get("model_dir", "models")
        os.makedirs(self.model_dir, exist_ok=True)
        
        logger.info("ModelUpdater初始化完成")
    
    def check_performance_drop(self, model_id: str, current_performance: float) -> bool:
        """检查模型性能是否下降"""
        if model_id not in self.model_performance:
            return False
        
        performance_history = self.model_performance[model_id]
        if not performance_history:
            return False
        
        # 获取历史最佳性能
        best_performance = max([p.accuracy for p in performance_history])
        
        # 检查性能下降是否超过阈值
        performance_drop = best_performance - current_performance
        threshold = self.update_config["performance_threshold"]
        
        if performance_drop > threshold:
            logger.warning(f"模型 {model_id} 性能下降: {performance_drop:.4f} > {threshold}")
            return True
        
        return False
    
    def detect_data_drift(self, 
                         training_data: pd.DataFrame,
                         current_data: pd.DataFrame,
                         features: List[str]) -> List[DataDriftMetrics]:
        """检测数据漂移"""
        drift_metrics = []
        
        for feature in features:
            if feature not in training_data.columns or feature not in current_data.columns:
                continue
            
            # 使用Kolmogorov-Smirnov检验检测分布变化
            from scipy import stats
            
            train_feature = training_data[feature].dropna()
            current_feature = current_data[feature].dropna()
            
            if len(train_feature) < 10 or len(current_feature) < 10:
                continue
            
            # KS检验
            ks_statistic, p_value = stats.ks_2samp(train_feature, current_feature)
            
            drift_detected = p_value < 0.05  # 显著性水平5%
            drift_score = ks_statistic
            
            metric = DataDriftMetrics(
                feature_name=feature,
                drift_score=drift_score,
                p_value=p_value,
                drift_detected=drift_detected,
                timestamp=datetime.now()
            )
            
            drift_metrics.append(metric)
            
            if drift_detected:
                logger.warning(f"特征 {feature} 检测到数据漂移: KS={drift_score:.4f}, p={p_value:.4f}")
        
        # 保存漂移历史
        self.data_drift_history.extend(drift_metrics)
        
        return drift_metrics
    
    def should_retrain(self, 
                      model_id: str,
                      current_performance: float,
                      training_data: pd.DataFrame,
                      current_data: pd.DataFrame,
                      features: List[str]) -> Tuple[bool, UpdateTrigger, str]:
        """判断是否需要重训练模型"""
        reasons = []
        trigger = None
        
        # 1. 检查性能下降
        if self.check_performance_drop(model_id, current_performance):
            reasons.append(f"性能下降: {current_performance:.4f}")
            trigger = UpdateTrigger.PERFORMANCE_DROP
        
        # 2. 检查数据漂移
        drift_metrics = self.detect_data_drift(training_data, current_data, features)
        significant_drifts = [m for m in drift_metrics if m.drift_detected]
        
        if significant_drifts:
            drift_features = [m.feature_name for m in significant_drifts]
            reasons.append(f"数据漂移: {', '.join(drift_features)}")
            if trigger is None:
                trigger = UpdateTrigger.DATA_DRIFT
        
        # 3. 检查定期更新
        if model_id in self.model_versions:
            latest_version = self.model_versions[model_id][-1]
            days_since_update = (datetime.now() - latest_version.created_at).days
            
            retrain_frequency = self.update_config["retrain_frequency"]
            if retrain_frequency == "daily" and days_since_update >= 1:
                reasons.append("每日定期更新")
                if trigger is None:
                    trigger = UpdateTrigger.SCHEDULED
            elif retrain_frequency == "weekly" and days_since_update >= 7:
                reasons.append("每周定期更新")
                if trigger is None:
                    trigger = UpdateTrigger.SCHEDULED
            elif retrain_frequency == "monthly" and days_since_update >= 30:
                reasons.append("每月定期更新")
                if trigger is None:
                    trigger = UpdateTrigger.SCHEDULED
        
        if reasons:
            reason_str = "; ".join(reasons)
            logger.info(f"模型 {model_id} 需要重训练: {reason_str}")
            return True, trigger, reason_str
        
        return False, None, ""
    
    def create_new_version(self,
                          model_id: str,
                          model_type: ModelType,
                          training_data: pd.DataFrame,
                          validation_score: float,
                          features: List[str],
                          hyperparameters: Dict[str, Any]) -> ModelVersion:
        """创建新模型版本"""
        # 生成版本号
        if model_id not in self.model_versions:
            version = "v1.0.0"
        else:
            latest_version = self.model_versions[model_id][-1]
            # 简单版本递增
            major, minor, patch = map(int, latest_version.version[1:].split('.'))
            patch += 1
            if patch >= 10:
                patch = 0
                minor += 1
            if minor >= 10:
                minor = 0
                major += 1
            version = f"v{major}.{minor}.{patch}"
        
        # 创建模型版本
        model_version = ModelVersion(
            model_id=model_id,
            version=version,
            model_type=model_type,
            training_data_range=(
                training_data.index.min().to_pydatetime(),
                training_data.index.max().to_pydatetime()
            ),
            validation_score=validation_score,
            features=features,
            hyperparameters=hyperparameters,
            created_at=datetime.now()
        )
        
        # 保存到历史
        if model_id not in self.model_versions:
            self.model_versions[model_id] = []
        self.model_versions[model_id].append(model_version)
        
        # 限制版本数量
        max_versions = self.update_config["max_versions_to_keep"]
        if len(self.model_versions[model_id]) > max_versions:
            self.model_versions[model_id] = self.model_versions[model_id][-max_versions:]
        
        logger.info(f"创建模型版本: {model_id} {version}, 验证分数: {validation_score:.4f}")
        
        return model_version
    
    def deploy_model(self, model_id: str, version: str) -> bool:
        """部署模型版本"""
        if model_id not in self.model_versions:
            logger.error(f"模型 {model_id} 不存在")
            return False
        
        # 查找指定版本
        target_version = None
        for v in self.model_versions[model_id]:
            if v.version == version:
                target_version = v
                break
        
        if target_version is None:
            logger.error(f"模型版本 {model_id} {version} 不存在")
            return False
        
        # 取消当前部署的模型
        for v in self.model_versions[model_id]:
            if v.deployed:
                v.deployed = False
                logger.info(f"取消部署: {model_id} {v.version}")
        
        # 部署新版本
        target_version.deployed = True
        target_version.deployment_time = datetime.now()
        
        logger.info(f"部署模型: {model_id} {version}")
        return True
    
    def record_performance(self, model_performance: ModelPerformance):
        """记录模型性能"""
        model_id = model_performance.model_id
        
        if model_id not in self.model_performance:
            self.model_performance[model_id] = []
        
        self.model_performance[model_id].append(model_performance)
        
        # 限制性能记录数量
        max_records = 100
        if len(self.model_performance[model_id]) > max_records:
            self.model_performance[model_id] = self.model_performance[model_id][-max_records:]
    
    def get_best_model(self, model_id: str) -> Optional[ModelVersion]:
        """获取最佳模型版本"""
        if model_id not in self.model_versions:
            return None
        
        versions = self.model_versions[model_id]
        if not versions:
            return None
        
        # 按验证分数排序
        return max(versions, key=lambda v: v.validation_score)
    
    def get_deployed_model(self, model_id: str) -> Optional[ModelVersion]:
        """获取当前部署的模型"""
        if model_id not in self.model_versions:
            return None
        
        for version in self.model_versions[model_id]:
            if version.deployed:
                return version
        
        return None
    
    def save_model(self, model_version: ModelVersion, model_object: Any):
        """保存模型对象到文件"""
        filename = f"{model_version.model_id}_{model_version.version}.pkl"
        filepath = os.path.join(self.model_dir, filename)
        
        with open(filepath, 'wb') as f:
            pickle.dump({
                "model": model_object,
                "version_info": model_version
            }, f)
        
        logger.info(f"模型保存到: {filepath}")
        return filepath
    
    def load_model(self, model_id: str, version: str) -> Optional[Any]:
        """从文件加载模型对象"""
        filename = f"{model_id}_{version}.pkl"
        filepath = os.path.join(self.model_dir, filename)
        
        if not os.path.exists(filepath):
            logger.error(f"模型文件不存在: {filepath}")
            return None
        
        try:
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
            
            logger.info(f"模型加载成功: {filepath}")
            return data["model"]
        
        except Exception as e:
            logger.error(f"加载模型失败: {e}")
            return None
    
    def get_summary(self) -> Dict[str, Any]:
        """获取模型更新摘要"""
        summary = {
            "total_models": len(self.model_versions),
            "total_versions": sum(len(v) for v in self.model_versions.values()),
            "deployed_models": sum(1 for v_list in self.model_versions.values() 
                                 for v in v_list if v.deployed),
            "data_drift_detections": len(self.data_drift_history),
            "recent_drifts": len([d for d in self.data_drift_history 
                                if (datetime.now() - d.timestamp).days < 7]),
            "model_performance": {}
        }
        
        # 添加每个模型的性能信息
        for model_id, versions in self.model_versions.items():
            if versions:
                best_version = self.get_best_model(model_id)
                deployed_version = self.get_deployed_model(model_id)
                
                summary["model_performance"][model_id] = {
                    "total_versions": len(versions),
                    "best_score": best_version.validation_score if best_version else 0,
                    "best_version": best_version.version if best_version else "none",
                    "deployed_version": deployed_version.version if deployed_version else "none",
                    "deployed_score": deployed_version.validation_score if deployed_version else 0
                }
        
        return summary
    
    def save_state(self, filepath: str):
        """保存状态到文件"""
        state = {
            "model_versions": {
                model_id: [
                    {
                        "model_id": v.model_id,
                        "version": v.version,
                        "model_type": v.model_type.value,
                        "training_data_range": [
                            v.training_data_range[0].isoformat(),
                            v.training_data_range[1].isoformat()
                        ],
                        "validation_score": v.validation_score,
                        "features": v.features,
                        "hyperparameters": v.hyperparameters,
                        "created_at": v.created_at.isoformat(),
                        "deployed": v.deployed,
                        "deployment_time": v.deployment_time.isoformat() if v.deployment_time else None
                    }
                    for v in versions
                ]
                for model_id, versions in self.model_versions.items()
            },
            "model_performance": {
                model_id: [
                    {
                        "model_id": p.model_id,
                        "version": p.version,
                        "accuracy": p.accuracy,
                        "precision": p.precision,
                        "recall": p.recall,
                        "f1_score": p.f1_score,
                        "roc_auc": p.roc_auc,
                        "sharpe_ratio": p.sharpe_ratio,
                        "max_drawdown": p.max_drawdown,
                        "win_rate": p.win_rate,
                        "timestamp": p.timestamp.isoformat()
                    }
                    for p in performance_list
                ]
                for model_id, performance_list in self.model_performance.items()
            },
            "data_drift_history": [
                {
                    "feature_name": d.feature_name,
                    "drift_score": d.drift_score,
                    "p_value": d.p_value,
                    "drift_detected": d.drift_detected,
                    "timestamp": d.timestamp.isoformat()
                }
                for d in self.data_drift_history
            ],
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
            
            # 恢复模型版本
            self.model_versions = {}
            for model_id, versions_data in state.get("model_versions", {}).items():
                self.model_versions[model_id] = []
                for v_data in versions_data:
                    version = ModelVersion(
                        model_id=v_data["model_id"],
                        version=v_data["version"],
                        model_type=ModelType(v_data["model_type"]),
                        training_data_range=(
                            datetime.fromisoformat(v_data["training_data_range"][0]),
                            datetime.fromisoformat(v_data["training_data_range"][1])
                        ),
                        validation_score=v_data["validation_score"],
                        features=v_data["features"],
                        hyperparameters=v_data["hyperparameters"],
                        created_at=datetime.fromisoformat(v_data["created_at"]),
                        deployed=v_data["deployed"],
                        deployment_time=datetime.fromisoformat(v_data["deployment_time"]) 
                        if v_data["deployment_time"] else None
                    )
                    self.model_versions[model_id].append(version)
            
            # 恢复模型性能
            self.model_performance = {}
            for model_id, performance_data in state.get("model_performance", {}).items():
                self.model_performance[model_id] = []
                for p_data in performance_data:
                    performance = ModelPerformance(
                        model_id=p_data["model_id"],
                        version=p_data["version"],
                        accuracy=p_data["accuracy"],
                        precision=p_data["precision"],
                        recall=p_data["recall"],
                        f1_score=p_data["f1_score"],
                        roc_auc=p_data["roc_auc"],
                        sharpe_ratio=p_data.get("sharpe_ratio"),
                        max_drawdown=p_data.get("max_drawdown"),
                        win_rate=p_data.get("win_rate"),
                        timestamp=datetime.fromisoformat(p_data["timestamp"])
                    )
                    self.model_performance[model_id].append(performance)
            
            # 恢复数据漂移历史
            self.data_drift_history = []
            for d_data in state.get("data_drift_history", []):
                drift = DataDriftMetrics(
                    feature_name=d_data["feature_name"],
                    drift_score=d_data["drift_score"],
                    p_value=d_data["p_value"],
                    drift_detected=d_data["drift_detected"],
                    timestamp=datetime.fromisoformat(d_data["timestamp"])
                )
                self.data_drift_history.append(drift)
            
            logger.info(f"状态已从 {filepath} 加载")
            
        except Exception as e:
            logger.error(f"加载状态失败: {e}")


def test_model_updater():
    """测试模型更新器"""
    print("测试模型更新器...")
    
    # 创建配置
    config = {
        "model_update": {
            "performance_threshold": 0.05,
            "drift_threshold": 0.1,
            "max_versions_to_keep": 5,
            "retrain_frequency": "weekly",
            "validation_split": 0.2
        },
        "model_dir": "test_models"
    }
    
    # 创建模型更新器
    updater = ModelUpdater(config)
    
    # 创建测试数据
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
    training_data = pd.DataFrame({
        'feature1': np.random.randn(100),
        'feature2': np.random.randn(100),
        'feature3': np.random.randn(100),
        'target': np.random.randint(0, 2, 100)
    }, index=dates[:80])
    
    current_data = pd.DataFrame({
        'feature1': np.random.randn(100) * 1.5,  # 故意制造漂移
        'feature2': np.random.randn(100),
        'feature3': np.random.randn(100),
        'target': np.random.randint(0, 2, 100)
    }, index=dates[20:])
    
    features = ['feature1', 'feature2', 'feature3']
    
    # 测试1: 创建模型版本
    model_version = updater.create_new_version(
        model_id="xgboost_classifier",
        model_type=ModelType.XGBOOST,
        training_data=training_data,
        validation_score=0.85,
        features=features,
        hyperparameters={"n_estimators": 100, "max_depth": 6}
    )
    print(f"创建模型版本: {model_version.model_id} {model_version.version}")
    
    # 测试2: 部署模型
    success = updater.deploy_model("xgboost_classifier", model_version.version)
    print(f"部署模型: {'成功' if success else '失败'}")
    
    # 测试3: 记录性能
    performance = ModelPerformance(
        model_id="xgboost_classifier",
        version=model_version.version,
        accuracy=0.82,
        precision=0.81,
        recall=0.83,
        f1_score=0.82,
        roc_auc=0.88
    )
    updater.record_performance(performance)
    print(f"记录性能: 准确率={performance.accuracy:.4f}")
    
    # 测试4: 检查是否需要重训练
    should_retrain, trigger, reason = updater.should_retrain(
        model_id="xgboost_classifier",
        current_performance=0.78,  # 性能下降
        training_data=training_data,
        current_data=current_data,
        features=features
    )
    print(f"是否需要重训练: {should_retrain}, 触发原因: {trigger.value if trigger else '无'}, 原因: {reason}")
    
    # 测试5: 创建更多版本
    for i in range(3):
        new_version = updater.create_new_version(
            model_id="xgboost_classifier",
            model_type=ModelType.XGBOOST,
            training_data=training_data,
            validation_score=0.80 + i*0.02,
            features=features,
            hyperparameters={"n_estimators": 100 + i*20, "max_depth": 6}
        )
        print(f"创建版本 {i+2}: {new_version.version}, 分数={new_version.validation_score:.4f}")
    
    # 测试6: 获取最佳模型
    best_model = updater.get_best_model("xgboost_classifier")
    print(f"最佳模型: {best_model.version if best_model else '无'}")
    
    # 测试7: 获取部署的模型
    deployed_model = updater.get_deployed_model("xgboost_classifier")
    print(f"部署的模型: {deployed_model.version if deployed_model else '无'}")
    
    # 测试8: 获取摘要
    summary = updater.get_summary()
    print(f"模型更新摘要: {summary}")
    
    # 测试9: 保存状态
    updater.save_state("test_model_updater_state.pkl")
    
    print("模型更新器测试完成！")


if __name__ == "__main__":
    test_model_updater()