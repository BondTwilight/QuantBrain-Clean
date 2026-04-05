"""
将茅台投资分析报告 Markdown 转为专业 PDF
使用 reportlab 生成高质量排版
"""
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.colors import HexColor, black, white, grey, lightgrey
from reportlab.lib.units import mm, cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import os
font_paths = [
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/simsun.ttc",
]
for fp in font_paths:
    if os.path.exists(fp):
        try:
            pdfmetrics.registerFont(TTFont('Chinese', fp))
            break
        except:
            continue

output_path = r"c:\Users\Twilight\WorkBuddy\20260404233303\QuantBrain_Maotai_Analysis_Report.pdf"

doc = SimpleDocTemplate(output_path, pagesize=A4,
    rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='MainTitle', fontName='Chinese', fontSize=24, leading=30,
    alignment=TA_CENTER, spaceAfter=6*mm, textColor=HexColor('#1a237e')))
styles.add(ParagraphStyle(name='SubTitle', fontName='Chinese', fontSize=12, leading=16,
    alignment=TA_CENTER, spaceAfter=3*mm, textColor=HexColor('#455a64')))
styles.add(ParagraphStyle(name='H1c', fontName='Chinese', fontSize=16, leading=22,
    spaceBefore=8*mm, spaceAfter=4*mm, textColor=HexColor('#1565c0')))
styles.add(ParagraphStyle(name='H2c', fontName='Chinese', fontSize=13, leading=18,
    spaceBefore=5*mm, spaceAfter=3*mm, textColor=HexColor('#1976d2')))
styles.add(ParagraphStyle(name='Body', fontName='Chinese', fontSize=10, leading=16,
    alignment=TA_JUSTIFY, spaceAfter=2*mm, firstLineIndent=20, textColor=HexColor('#263238')))
styles.add(ParagraphStyle(name='BulletText', fontName='Chinese', fontSize=10, leading=15,
    leftIndent=15*mm, bulletIndent=5*mm, spaceAfter=1.5*mm, textColor=HexColor('#37474f')))

story = []
story.append(Spacer(1, 40*mm))
story.append(Paragraph("贵州茅台 (600519.SH)", styles['MainTitle']))
story.append(Paragraph("投资分析报告", styles['MainTitle']))
story.append(Spacer(1, 10*mm))
story.append(HRFlowable(width="80%", thickness=2, color=HexColor('#1565c0'), spaceAfter=10))
story.append(Paragraph("WorkBuddy Agent 多角色辩论式分析 | trading-analysis framework", styles['SubTitle']))
story.append(Paragraph("2026-04-05 | 零额外API成本 | Agent驱动", styles['SubTitle']))

meta_data = [['分析日期', '2026-04-05'], ['数据源', 'finance-data-retrieval + AlphaForge'],
    ['分析模式', 'Agent 驱动（零额外API成本）'], ['报告类型', 'Phase 1-5 完整五阶段分析']]
t = Table(meta_data, colWidths=[35*mm, 90*mm])
t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Chinese'),('FONTSIZE',(0,0),(-1,-1),10),
    ('TEXTCOLOR',(0,0),(0,-1),HexColor('#455a64')),('ALIGN',(0,0),(0,-1),'RIGHT'),
    ('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8)]))
story.append(t)
story.append(PageBreak())

# 最终建议
story.append(Paragraph("一、最终建议", styles['H1c']))
decision_data = [['项目','内容'],['最终决策','HOLD (持有/观望)'],['信心水平','中高'],
    ['风险等级','中'],['建议持仓期','中期(3-6个月)'],['建议仓位','15-25%(不变)']]
dt = Table(decision_data, colWidths=[40*mm,85*mm])
dt.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Chinese'),('FONTSIZE',(0,0),(-1,-1),10),
    ('BACKGROUND',(0,0),(-1,0),HexColor('#1565c0')),('TEXTCOLOR',(0,0),(-1,0),white),
    ('ALIGN',(0,0),(-1,-1),'CENTER'),('GRID',(0,0),(-1,-1),0.5,HexColor('#90caf9')),
    ('BACKGROUND',(0,1),(0,-1),HexColor('#e3f2fd')),('ROWHEIGHT',(0,0),(-1,-1),22),
    ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
story.append(dt)
story.append(Spacer(1,4*mm))
reason_text = """<b>决策理由</b>：茅台当前处于<b>估值合理但趋势偏弱</b>的纠结区域。PE-TTM 20.3x 处于历史中低位，提供了安全边际；但从高点回落至1460元（约-40%），技术面空头排列尚未扭转。短期缺乏催化事件，建议等待右侧信号确认后再做方向性操作。"""
story.append(Paragraph(reason_text, styles['Body']))

# 技术分析
story.append(Paragraph("二、市场技术分析", styles['H1c']))
tech_data = [['关键指标','数值','信号'],['最新价','1,460.00 元','-'],
    ['MA5 / MA20','~1,467 / ~1,495','空头排列'],['MA60 / MA120','~1,685 / ~2,030','强压力区'],
    ['RSI(14)','~42','偏弱未超卖'],['MACD柱','负值收窄','空头动能减弱'],
    ['布林带位置','接近下轨','有反弹需求'],['近期区间','2,460 ~ 1,440','大幅回撤']]
tt = Table(tech_data, colWidths=[38*mm,40*mm,47*mm])
tt.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Chinese'),('FONTSIZE',(0,0),(-1,-1),9),
    ('BACKGROUND',(0,0),(-1,0),HexColor('#37474f')),('TEXTCOLOR',(0,0),(-1,0),white),
    ('ALIGN',(0,0),(-1,-1),'CENTER'),('GRID',(0,0),(-1,-1),0.5,HexColor('#cfd8dc')),
    ('ROWHEIGHT',(0,0),(-1,-1),18),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
story.append(tt)
for finding in ["<b>长期下降趋势明确</b>：从2025年9月高点持续回落","<b>均线完全空头排列</b>：典型熊市格局",
    "<b>成交量萎缩</b>：抛压减轻但买盘不足","<b>关键技术位</b>：支撑1,440 | 阻力1,495/1,685"]:
    story.append(Paragraph(f"• {finding}", styles['BulletText']))

# 基本面
story.append(Paragraph("三、基本面分析", styles['H1c']))
fund_data = [['指标','数值','解读'],['PE(TTM)','20.3x','历史中低位'],['PB','8.05x','偏高可接受'],
    ['总市值','1.83万亿元','A股第5大'],['股息率','3.54%','优于银行理财'],['换手率','0.16%','极低锁仓坚定']]
ft = Table(fund_data, colWidths=[33*mm,33*mm,59*mm])
ft.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Chinese'),('FONTSIZE',(0,0),(-1,-1),9),
    ('BACKGROUND',(0,0),(-1,0),HexColor('#2e7d32')),('TEXTCOLOR',(0,0),(-1,0),white),
    ('ALIGN',(0,0),(-1,-1),'CENTER'),('GRID',(0,0),(-1,-1),0.5,HexColor('#a5d6a7')),
    ('ROWHEIGHT',(0,0),(-1,-1),18),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
story.append(ft)
for p in ["<b>估值吸引力提升</b>：PE降至20.3x，PEG约1.0-1.3","<b>盈利质量顶级</b>：毛利率91%，净利率50%，ROE25-30%",
    "<b>风险点</b>：行业增速放缓/渠道库存偏高/政策不确定性"]:
    story.append(Paragraph(f"• {p}", styles['BulletText']))

# 辩论
story.append(Paragraph("四、多空辩论", styles['H1c']))
story.append(Paragraph("多头核心论点", styles['H2c']))
for p in ["PE 20.3x 对应15%+增长公司，已反映悲观预期","品牌护城河不可替代，中国白酒第一品牌",
    "股息率3.54% > 国债2.2%，具配置价值","历次大幅回调均是中长期买入机会"]:
    story.append(Paragraph(f"• {p}", styles['BulletText']))
story.append(Paragraph("空头核心论点", styles['H2c']))
for p in ["趋势向下，均线空头排列 — 不要接飞刀","白酒结构性变化：年轻人不爱喝 + 政务消费萎缩",
    "1.83万亿市值决定无法爆发性增长","机会成本高 — 同样资金可买更有弹性标的"]:
    story.append(Paragraph(f"• {p}", styles['BulletText']))
story.append(Paragraph("研究主管裁决: HOLD（持有观望）", styles['H2c']))
story.append(Paragraph("<b>HOLD</b>。多头和空头均有道理。最优策略是耐心等待：已持仓者继续持有设止损1380；空仓者等站上1495再建仓。", styles['Body']))

# 操作建议
story.append(Paragraph("五、操作建议", styles['H1c']))
action_data = [['项目','建议'],['最终决策','HOLD（持有/观望）'],['入场价位','站稳 1,495 后'],
    ['目标价位','1,685 / 1,850'],['止损价位','1,380'],['仓位比例','现有不变; 新建仓<=10%'],
    ['关注事件','一季报/五一消费数据/北向资金流向']]
at = Table(action_data, colWidths=[35*mm,90*mm])
at.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Chinese'),('FONTSIZE',(0,0),(-1,-1),10),
    ('BACKGROUND',(0,0),(-1,0),HexColor('#c62828')),('TEXTCOLOR',(0,0),(-1,0),white),
    ('ALIGN',(0,0),(-1,-1),'CENTER'),('GRID',(0,0),(-1,-1),0.5,HexColor('#ffcdd2')),
    ('BACKGROUND',(0,1),(0,-1),HexColor('#ffebee')),('ROWHEIGHT',(0,0),(-1,-1),20),
    ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
story.append(at)

# 风险提示
story.append(Paragraph("六、关键风险提示", styles['H1c']))
for r in ["<b>消费降级持续</b>：经济复苏不及预期时高端白酒承压",
    "<b>业绩不及预期</b>：年报/一季报低于预期可能引发新一轮杀跌",
    "<b>系统性风险</b>：大盘回调时茅台难以独善其身","<b>政策风险</b>：消费税改革、反腐升级黑天鹅"]:
    story.append(Paragraph(f"! {r}", styles['BulletText']))

story.append(Spacer(1,8*mm))
story.append(HRFlowable(width="100%", thickness=1, color=HexColor('#bdbdbd'), spaceAfter=5))
disclaimer = """<b>免责声明</b>: 本分析由 WorkBuddy Agent 基于 finance-data-retrieval 数据和 trading-analysis 多角色辩论方法论自动生成，仅供参考，不构成投资建议。投资有风险，入市需谨慎。Agent运行时间: 2026-04-05"""
story.append(Paragraph(disclaimer, ParagraphStyle(name='Disc', fontName='Chinese', fontSize=8,
    leading=11, alignment=TA_LEFT, textColor=HexColor('#757575'), backColor=HexColor('#fafafa'), borderPadding=8)))

doc.build(story)
print(f"OK: {output_path}")
