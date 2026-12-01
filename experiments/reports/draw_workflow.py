"""Draw the implemented workflow as editable SVG; no experiment files changed."""
from pathlib import Path
from html import escape
import re,math

OUT=Path(__file__).resolve().parents[1]/'visuals'
OUT.mkdir(exist_ok=True)
parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="1720" height="1540" viewBox="0 0 1720 1540" role="img" aria-labelledby="title desc">
<title id="title">Analogy-Guided Planning：已实现的实验工作流</title>
<desc id="desc">从 MBPP 与人工来源库准备数据，经配置冻结和三组独立生成、最多一次开发反馈修复、held-out 最终评估，再进行性能测量与本地暂定评分。右侧为复现保障、独立类比质量研究与当前进度。T1 已运行，人工复核及 T2–T10 待完成。</desc>
<defs>
 <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#60718b"/></marker>
 <marker id="repair" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="#c47c18"/></marker>
 <style>
 text {font-family:'Microsoft YaHei','Noto Sans CJK SC','Segoe UI',sans-serif;fill:#20324a}
 .title {font-size:36px;font-weight:700} .subtitle {font-size:19px;fill:#64748b}
 .heading {font-size:23px;font-weight:700} .body {font-size:19px} .small {font-size:17px;fill:#52647c}
 .section {font-size:17px;letter-spacing:1px;font-weight:700;fill:#59708c}
 .arrow {fill:none;stroke:#60718b;stroke-width:2.5;marker-end:url(#arrow);stroke-linejoin:round}
 .repair {fill:none;stroke:#c47c18;stroke-width:2.5;stroke-dasharray:7 5;marker-end:url(#repair);stroke-linejoin:round}
 </style>
</defs>
<rect width="1720" height="1540" fill="#f6f8fc"/>
''']

def text(x,y,s,cls='body',color=None):
    size={'title':36,'subtitle':19,'heading':23,'body':19,'small':17,'section':17}[cls]
    if x>=1300 and cls in ['heading','body']:size=21 if cls=='heading' else 17
    if s=='C2  Random Distant Concept':size=21
    ink=color or ('#64748b' if cls in ['subtitle','small','section'] else '#20324a')
    weight='700' if cls in ['title','heading','section'] else '400'
    parts.append(f'<text x="{x}" y="{y}" class="{cls}" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="{size}" font-weight="{weight}" fill="{ink}">'+escape(s)+'</text>')
def rect(x,y,w,h,fill='#ffffff',stroke='#d7e0ec',r=14):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
def box(x,y,w,h,title,lines,fill='#ffffff',accent='#366fc2'):
    rect(x,y,w,h,fill)
    parts.append(f'<rect x="{x}" y="{y+18}" width="5" height="29" rx="2" fill="{accent}"/>')
    text(x+22,y+40,title,'heading')
    for i,line in enumerate(lines):text(x+22,y+77+i*29,line)
def path(d,repair=False):
    color='#c47c18' if repair else '#60718b'
    parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"'+(' stroke-dasharray="7 5"' if repair else '')+'/>')
    # Explicit arrowheads also render in SVG viewers without marker support.
    x=y=0;previous=(0,0)
    for command,values in re.findall(r'([MHV])([^MHV]+)',d):
        nums=[float(v) for v in values.split()]
        previous=(x,y)
        if command=='M':x,y=nums
        elif command=='H':x=nums[0]
        else:y=nums[0]
    dx=x-previous[0];dy=y-previous[1];length=math.hypot(dx,dy)
    if length:
        ux,uy=dx/length,dy/length
        a=(x-9*ux-4*uy,y-9*uy+4*ux);b=(x-9*ux+4*uy,y-9*uy-4*ux)
        parts.append(f'<polygon points="{x},{y} {a[0]},{a[1]} {b[0]},{b[1]}" fill="{color}"/>')

text(60,66,'Analogy-Guided Planning','title')
text(60,105,'当前实际工作流  ·  T1 / MBPP 10  ·  2026-11-26','subtitle')
text(1300,66,'实现状态与复现保障','heading')
text(60,148,'01  固定材料与任务契约','section')

box(60,165,365,164,'官方任务与独立测试',[
 '保存原题、ID、接口与原始测试',
 '明确顺序、重复值和边界语义',
 '独立 oracle；开发 / held-out 分离'])
box(457,165,365,164,'固定类比材料',[
 'C1：人工准备计算机领域机制',
 'C2：10 项非计算机来源库',
 '固定种子，有放回抽样并留档'])
box(854,165,365,164,'配置、试跑与规模校准',[
 '统一模型、参数和修复预算',
 'mock、人工校准、真实 pilot 分存',
 '正式生成前确定输入规模和超时'])
for x in [242,639,1036]:path(f'M{x} 329 V355')
rect(60,358,1159,67,'#e7eefb','#b9ccee')
text(85,386,'配置冻结与一致性检查','heading')
text(85,412,'manifest：配置、提示词、来源、种子、测试、引擎哈希与环境；恢复时拒绝漂移','small')
for x in [242,639,1036]:path(f'M{x} 425 V470')

text(60,457,'02  三组主实验：每组 5 次，初始上下文相互独立','section')
box(60,475,365,147,'C0  Direct Generation',[
 '任务 + 接口 + 示例 + 统一约束',
 '简短计划 → Python 实现'],fill='#ffffff',accent='#708297')
box(457,475,365,147,'C1  In-domain Analogy',[
 'C0 输入 + 固定计算机机制',
 'source → target 映射 → 计划 → 代码'],fill='#edf4ff',accent='#366fc2')
box(854,475,365,147,'C2  Random Distant Concept',[
 'C0 输入 + 随机抽到的固定来源',
 '与 C1 相同映射指令和长度限制'],fill='#eef8f5',accent='#278370')
for x in [242,639,1036]:path(f'M{x} 622 V645 H639 V665')
rect(60,668,1159,102,'#ffffff')
text(85,704,'统一生成与解析：15 个正式实现','heading')
text(85,735,'OpenAI / gpt-6.1-sol  ·  temperature 1  ·  reasoning low  ·  输出上限 4096 tokens','body')
text(85,759,'固定打乱执行顺序；保存请求、原始响应、源码、调用时间、用量及异常','small')
path('M310 770 V824')
box(60,827,500,127,'解析与开发检查',[
 '原始 MBPP 测试 + 开发测试，共 72 项',
 '只允许将开发反馈用于最多一次修复'],fill='#fffaf0',accent='#c47c18')
box(719,827,500,127,'最终 held-out 评估',[
 '327 项独立检查；不向模型反馈',
 '最终正确性由开发与 held-out 共同决定'],fill='#eef8f5',accent='#278370')
path('M560 891 H712')
text(575,867,'通过或修复耗尽','small')
path('M460 827 V794 H1110 V772',True)
text(648,792,'开发失败反馈 ↺ 最多修复一次','small',color='#a9680d')
path('M969 954 V983')
rect(60,986,1159,54,'#edf1f7','#d2dce9',10)
text(83,1020,'所有成功、失败、超时和解析异常均留档；无代码直接记失败；仅正确实现进入性能比较','body')
path('M310 1040 V1080')
path('M969 1040 V1080')

text(60,1067,'03  性能比较与实现证据','section')
box(60,1085,550,180,'正确性门控的性能测量',[
 '固定输入：4 个 n/k 组合 × 2 种分布',
 '每输入预热 1 次、计时 5 次；取中位数',
 'speedup = 通过的 C0 中位基线 / 候选时间',
 '独立子进程：峰值工作集（包含解释器）'])
box(669,1085,550,180,'本地暂定评分 → 人工复核',[
 'Novelty：去注释、隐藏条件与 source 标签',
 '对照预先策略目录及正确 C0 策略',
 'Reliability：单独显示来源，检查代码动作',
 '保存关键代码与执行例子；C0 为 N/A'],accent='#8a67b3')
path('M335 1265 V1290 H639 V1312')
path('M944 1265 V1290 H639 V1312')
rect(60,1315,1159,127,'#e7eefb','#b9ccee')
text(85,1352,'结果归档、汇总与审计','heading')
text(85,1385,'源码 + 原始计时 + 内存 + 测试结果 + 评分依据 → JSON / JSONL / CSV / 报告','body')
text(85,1416,'保留无提升与失败结果；T1 完成本地评估，人工复核待完成；T2–T10 按任务逐个启用','small')

box(1300,165,360,276,'贯穿全流程的保障',[
 '固定 seed、来源与执行顺序',
 '每个请求写入预算预留账本',
 '临时 API 错误最多尝试 3 次',
 '已保存响应直接复用',
 '崩溃 pending 请求先核对',
 '断点恢复避免重复付费',
 '密钥不写入实验记录'],accent='#526987')
box(1300,474,360,276,'生成代码的执行隔离',[
 '独立 Python -I 子进程',
 '临时目录；清理环境变量',
 '限制 AST、导入和内置函数',
 '正确性超时 15 s',
 '每组测量超时 60 s',
 '内存上限 1024 MiB',
 '属于执行防护，非完整 OS 沙箱'],accent='#526987')
box(1300,783,360,276,'独立的类比质量研究',[
 'T1：5 次新上下文生成',
 '检查：非计算机来源',
 '检查：source / target 关系对应',
 '检查：可在代码中检查的动作',
 '原始输出和评分依据单独保存',
 '不替换主实验固定来源库',
 '本次收集在主实验测量后进行'],fill='#f3eff9',accent='#8a67b3')
box(1300,1092,360,230,'当前完成情况',[
 'T1：三组各 5/5 正确，无修复',
 '120 组计时 / 内存记录齐全',
 '600 条原始计时；审计通过',
 '代码评分与 5 个类比均待人工复核',
 'T2–T10：原题已归档，实验待运行'],fill='#eef8f5',accent='#278370')
text(1300,1360,'实线：数据 / 执行流程','small')
text(1300,1392,'橙色虚线：唯一允许的修复反馈','small',color='#a9680d')
text(60,1494,'实现入口：experiments/engine.py    |    图示依据：当前代码、冻结配置与 T1 审计记录','small')
parts.append('</svg>')
path_out=OUT/'implemented_workflow.svg'
path_out.write_text('\n'.join(parts),encoding='utf-8')
print(path_out)
