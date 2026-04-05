#!/usr/bin/env python3
"""
QuantBrain系统迁移脚本
将当前系统所有文件打包，便于迁移到另一个WorkBuddy账号
"""

import os
import shutil
import json
from pathlib import Path
import zipfile
import datetime

def create_migration_package():
    """创建迁移包"""
    # 源目录
    source_dir = Path.cwd()
    
    # 目标目录（迁移包）
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    package_dir = source_dir / f"quantbrain_migration_{timestamp}"
    package_dir.mkdir(exist_ok=True)
    
    # 关键文件列表
    critical_files = [
        # 核心代码
        "quantbrain_evolution_system.py",
        "system_config.json",
        "test_system.py",
        
        # 文档
        "quantbrain_evolution_system.md",
        "系统使用指南.md",
        "进化学习计划.md",
        
        # 启动脚本
        "start_system.bat",
        "start_system.sh",
        
        # 配置文件
        "migrate_quantbrain.py",  # 这个脚本本身
    ]
    
    # 复制文件
    copied_files = []
    for file_name in critical_files:
        source_file = source_dir / file_name
        if source_file.exists():
            dest_file = package_dir / file_name
            shutil.copy2(source_file, dest_file)
            copied_files.append(file_name)
            print(f"✓ 复制: {file_name}")
        else:
            print(f"⚠️ 文件不存在: {file_name}")
    
    # 复制记忆文件
    memory_dir = source_dir / ".workbuddy" / "memory"
    if memory_dir.exists():
        dest_memory_dir = package_dir / "memory"
        shutil.copytree(memory_dir, dest_memory_dir, dirs_exist_ok=True)
        print("✓ 复制: 记忆文件 (.workbuddy/memory/)")
        copied_files.append("memory/")
    
    # 创建README
    readme_content = f"""# QuantBrain自主进化量化系统迁移包

## 迁移说明
创建时间: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
源目录: {source_dir}

## 包含的文件
{chr(10).join(f"- {f}" for f in copied_files)}

## 在新账号中的使用方法

### 步骤1：上传文件
1. 登录另一个WorkBuddy账号
2. 创建新对话
3. 上传本包中的所有文件到新Workspace

### 步骤2：告诉新Agent
对新Agent说以下内容：

```
请继续QuantBrain自主进化量化系统的开发。

这是之前创建的自主进化量化系统，包含：
1. 系统主框架 (quantbrain_evolution_system.py)
2. 配置文件 (system_config.json)
3. 完整文档和指南
4. 记忆文件

系统核心功能：
- 经验数据库：记录所有决策和结果
- 策略进化器：基于历史经验自动优化策略
- 技能协调器：管理trading-analysis、finance-data-retrieval等技能
- 进化学习循环：分析→决策→反馈→学习→优化的完整闭环

请基于这些文件继续开发，目标是不断提升A股赚钱概率。
```

### 步骤3：验证系统
运行测试确保系统正常：
```bash
python test_system.py
```

## 系统状态
- 系统版本: v1.0 (基础框架完成)
- 测试状态: 基本功能测试通过
- 进化阶段: 基础学习阶段
- 目标: 通过持续学习提升A股赚钱概率

## 联系信息
如有问题，请参考原对话记录。
"""
    
    readme_file = package_dir / "README_迁移说明.md"
    readme_file.write_text(readme_content, encoding="utf-8")
    print(f"✓ 创建: README_迁移说明.md")
    
    # 创建压缩包
    zip_path = source_dir / f"quantbrain_migration_{timestamp}.zip"
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(package_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, package_dir)
                zipf.write(file_path, arcname)
    
    print(f"\n🎉 迁移包创建完成！")
    print(f"📦 压缩包: {zip_path}")
    print(f"📁 解压目录: {package_dir}")
    print(f"\n📋 下一步：")
    print(f"1. 下载 {zip_path}")
    print(f"2. 登录另一个WorkBuddy账号")
    print(f"3. 上传压缩包并解压")
    print(f"4. 按照 README_迁移说明.md 操作")
    
    return zip_path, package_dir

if __name__ == "__main__":
    print("🚀 开始创建QuantBrain系统迁移包...")
    zip_path, package_dir = create_migration_package()
    print("\n✅ 迁移准备完成！")