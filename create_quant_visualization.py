"""
创建专业量化分析可视化仪表板
使用Plotly生成交互式图表
"""

import plotly.graph_objects as go
import plotly.subplots as sp
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

def create_price_chart():
    """创建价格图表"""
    dates = pd.date_range(end=datetime.now(), periods=120, freq='D')
    np.random.seed(42)
    
    base_price = 1500
    returns = np.random.normal(0.001, 0.02, 120)
    cum_returns = np.cumprod(1 + returns)
    close_prices = base_price * cum_returns
    
    high_prices = close_prices * (1 + np.random.uniform(0.01, 0.03, 120))
    low_prices = close_prices * (1 - np.random.uniform(0.01, 0.03, 120))
    open_prices = close_prices * (1 + np.random.normal(0, 0.01, 120))
    
    fig = sp.make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.7, 0.3],
        subplot_titles=('贵州茅台 价格走势', '成交量')
    )
    
    fig.add_trace(
        go.Candlestick(
            x=dates,
            open=open_prices,
            high=high_prices,
            low=low_prices,
            close=close_prices,
            name='K线',
            increasing_line_color='red',
            decreasing_line_color='green'
        ),
        row=1, col=1
    )
    
    ma20 = pd.Series(close_prices).rolling(window=20).mean()
    ma60 = pd.Series(close_prices).rolling(window=60).mean()
    
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=ma20,
            mode='lines',
            name='MA20',
            line=dict(color='orange', width=2)
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=ma60,
            mode='lines',
            name='MA60',
            line=dict(color='blue', width=2)
        ),
        row=1, col=1
    )
    
    volumes = np.random.randint(1000000, 5000000, 120)
    colors = ['red' if close_prices[i] >= open_prices[i] else 'green' for i in range(len(close_prices))]
    
    fig.add_trace(
        go.Bar(
            x=dates,
            y=volumes,
            name='成交量',
            marker_color=colors,
            opacity=0.7
        ),
        row=2, col=1
    )
    
    fig.update_layout(
        title='贵州茅台 技术分析图表',
        yaxis_title='价格 (元)',
        yaxis2_title='成交量',
        xaxis_rangeslider_visible=False,
        height=800,
        template='plotly_white'
    )
    
    fig.update_xaxes(title_text="日期", row=2, col=1)
    
    return fig

def create_factor_analysis():
    """创建因子分析图表"""
    factors = ['动量因子', '价值因子', '质量因子', '成长因子', '波动率因子']
    
    ic_values = np.random.normal(0.05, 0.03, len(factors))
    ic_values = np.clip(ic_values, -0.1, 0.15)
    
    ir_values = np.abs(ic_values) / np.random.uniform(0.02, 0.05, len(factors))
    
    weights = np.random.dirichlet(np.ones(len(factors)) * 2)
    
    fig = sp.make_subplots(
        rows=2, cols=2,
        subplot_titles=('因子IC值排名', '因子IR值排名', '因子权重分布', '因子相关性'),
        specs=[[{'type': 'bar'}, {'type': 'bar'}],
               [{'type': 'pie'}, {'type': 'heatmap'}]]
    )
    
    sorted_idx = np.argsort(ic_values)[::-1]
    sorted_factors = [factors[i] for i in sorted_idx]
    sorted_ic = ic_values[sorted_idx]
    
    colors_ic = ['red' if val > 0 else 'green' for val in sorted_ic]
    
    fig.add_trace(
        go.Bar(
            x=sorted_factors,
            y=sorted_ic,
            name='IC值',
            marker_color=colors_ic,
            text=[f'{val:.3f}' for val in sorted_ic],
            textposition='auto'
        ),
        row=1, col=1
    )
    
    sorted_idx_ir = np.argsort(ir_values)[::-1]
    sorted_factors_ir = [factors[i] for i in sorted_idx_ir]
    sorted_ir = ir_values[sorted_idx_ir]
    
    fig.add_trace(
        go.Bar(
            x=sorted_factors_ir,
            y=sorted_ir,
            name='IR值',
            marker_color='blue',
            text=[f'{val:.2f}' for val in sorted_ir],
            textposition='auto'
        ),
        row=1, col=2
    )
    
    fig.add_trace(
        go.Pie(
            labels=factors,
            values=weights,
            name='权重',
            hole=0.4,
            textinfo='label+percent'
        ),
        row=2, col=1
    )
    
    n_factors = len(factors)
    corr_matrix = np.random.uniform(-0.5, 0.8, (n_factors, n_factors))
    np.fill_diagonal(corr_matrix, 1.0)
    corr_matrix = (corr_matrix + corr_matrix.T) / 2
    
    fig.add_trace(
        go.Heatmap(
            z=corr_matrix,
            x=factors,
            y=factors,
            colorscale='RdBu',
            zmid=0
        ),
        row=2, col=2
    )
    
    fig.update_layout(
        title='量化因子分析',
        height=800,
        template='plotly_white',
        showlegend=False
    )
    
    return fig

def create_dashboard():
    """创建完整仪表板"""
    print("开始创建量化分析可视化仪表板...")
    
    # 创建图表
    print("1. 创建价格图表...")
    price_fig = create_price_chart()
    
    print("2. 创建因子分析图表...")
    factor_fig = create_factor_analysis()
    
    # 保存单个图表
    os.makedirs("charts", exist_ok=True)
    
    price_chart_path = "charts/price_chart.html"
    factor_chart_path = "charts/factor_analysis.html"
    
    price_fig.write_html(price_chart_path)
    factor_fig.write_html(factor_chart_path)
    
    print("3. 创建完整仪表板HTML...")
    
    # 创建简单的仪表板HTML，使用iframe嵌入两个图表
    html_content = f"""
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>📊 QuantBrain 量化分析仪表板</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 20px;
                background-color: #f8f9fa;
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 20px;
                text-align: center;
            }}
            .chart-container {{
                background: white;
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 20px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            .chart-wrapper {{
                width: 100%;
                height: 600px;
                border: none;
            }}
            .dashboard-grid {{
                display: grid;
                grid-template-columns: 1fr;
                gap: 20px;
            }}
            @media (min-width: 1200px) {{
                .dashboard-grid {{
                    grid-template-columns: 1fr 1fr;
                }}
            }}
            .chart-title {{
                font-size: 18px;
                font-weight: bold;
                margin-bottom: 10px;
                color: #333;
            }}
            .info-panel {{
                background: #e9ecef;
                padding: 15px;
                border-radius: 8px;
                margin-bottom: 20px;
                font-size: 14px;
                color: #666;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📊 QuantBrain 量化分析仪表板</h1>
            <p>更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="info-panel">
            <p>📈 这是一个交互式量化分析仪表板，包含价格走势分析和量化因子分析两部分。</p>
            <p>🧬 所有图表都是交互式的，支持缩放、平移和悬停查看详细信息。</p>
        </div>
        
        <div class="dashboard-grid">
            <div class="chart-container">
                <div class="chart-title">📈 价格走势分析</div>
                <iframe src="{price_chart_path}" class="chart-wrapper"></iframe>
                <p style="font-size: 12px; color: #666; margin-top: 10px;">
                    包含K线图、成交量、移动平均线和技术指标
                </p>
            </div>
            
            <div class="chart-container">
                <div class="chart-title">🧬 量化因子分析</div>
                <iframe src="{factor_chart_path}" class="chart-wrapper"></iframe>
                <p style="font-size: 12px; color: #666; margin-top: 10px;">
                    包含IC值排名、IR值排名、权重分布和相关性热图
                </p>
            </div>
        </div>
        
        <div class="info-panel">
            <p>💡 使用提示：</p>
            <ul>
                <li>在价格图表上，可以拖动选择区域进行缩放</li>
                <li>双击图表可以重置视图</li>
                <li>鼠标悬停在数据点上可以查看详细信息</li>
                <li>因子分析图表支持点击图例来显示/隐藏特定因子</li>
            </ul>
        </div>
    </body>
    </html>
    """
    
    dashboard_path = "quant_visualization_dashboard.html"
    with open(dashboard_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print("✅ 仪表板创建完成！")
    print("📁 单个图表: charts/ 目录")
    print("🌐 完整仪表板: quant_visualization_dashboard.html")
    
    return dashboard_path

if __name__ == "__main__":
    dashboard_path = create_dashboard()