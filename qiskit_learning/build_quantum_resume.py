from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"D:\ferrite\qiskit_learning")
OUT = ROOT / "resume_output" / "唐雨梦_量子算法量子纠错实习_中文简历.docx"


def set_font(run, size, bold=False, color=None, name="Microsoft YaHei"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if edge in kwargs:
            tag = "w:{}".format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key in ["val", "sz", "space", "color"]:
                if key in kwargs[edge]:
                    element.set(qn("w:{}".format(key)), str(kwargs[edge][key]))


def add_section(doc, title):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(title)
    set_font(run, 12, True, (26, 84, 150))
    return p


def add_meta_line(doc, left, right=""):
    table = doc.add_table(rows=1, cols=2)
    table.autofit = False
    table.columns[0].width = Cm(12.7)
    table.columns[1].width = Cm(4.2)
    for cell in table.row_cells(0):
        set_cell_border(cell, top={"val":"nil"}, bottom={"val":"nil"}, left={"val":"nil"}, right={"val":"nil"})
        cell.vertical_alignment = 1
    p1 = table.cell(0, 0).paragraphs[0]
    p1.paragraph_format.space_after = Pt(0)
    r1 = p1.add_run(left); set_font(r1, 10.5, True)
    p2 = table.cell(0, 1).paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_after = Pt(0)
    r2 = p2.add_run(right); set_font(r2, 10.0)
    return table


def add_bullet(doc, text):
    p = doc.add_paragraph(style="Resume Bullet")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    set_font(run, 9.3)
    return p


def add_project(doc, title, period, bullets):
    add_meta_line(doc, title, period)
    for bullet in bullets:
        add_bullet(doc, bullet)


doc = Document()
section = doc.sections[0]
section.top_margin = Cm(1.35)
section.bottom_margin = Cm(1.25)
section.left_margin = Cm(1.55)
section.right_margin = Cm(1.55)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Microsoft YaHei"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
normal.font.size = Pt(9.3)
normal.paragraph_format.space_after = Pt(0)

bullet = styles.add_style("Resume Bullet", WD_STYLE_TYPE.PARAGRAPH)
bullet.base_style = normal
bullet.paragraph_format.left_indent = Cm(0.45)
bullet.paragraph_format.first_line_indent = Cm(-0.35)
bullet.paragraph_format.space_after = Pt(1)
bullet._element.get_or_add_pPr().insert(0, OxmlElement("w:keepNext"))

# Header
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
r = p.add_run("唐雨梦")
set_font(r, 22, True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(3)
r = p.add_run("量子算法  量子纠错  数值模拟方向实习")
set_font(r, 10.5, True, (26, 84, 150))

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(7)
r = p.add_run("13596324548  |  tym202406@126.com  |  籍贯地：吉林省吉林市  |  北京")
set_font(r, 9.8)

add_section(doc, "教育经历")
add_meta_line(doc, "北京航空航天大学  计算机学院  电子信息硕士", "2025.09 - 至今")
add_bullet(doc, "研究兴趣：量子算法、量子纠错、量子信息与数值模拟。")

add_section(doc, "技术能力")
add_bullet(doc, "量子计算：Stim、PyMatching、Qiskit、量子线路、Pauli 算符、变分量子算法、稳定子测量、MWPM 解码。")
add_bullet(doc, "数值与工程：Python、NumPy、SciPy、Matplotlib、Monte Carlo 模拟、非线性优化、单元测试、可复现结果管理。")
add_bullet(doc, "相关基础：量子力学、线性代数、概率统计、优化方法；联邦学习、隐私计算与网络安全项目经历。")

add_section(doc, "量子算法与量子纠错项目")
add_project(doc, "Surface Code Decoder Benchmark｜Python · Stim · PyMatching", "2026.10", [
    "构建旋转表面码 memory experiment，扫描 code distance d=3/5/7 与 6 组 circuit-level depolarizing noise，共完成 18 组 Monte Carlo 配置。",
    "从 circuit detector error model 构建 minimum-weight perfect matching decoder；以 decoder 预测的 logical observable 与采样 logical observable 是否一致定义 logical failure。",
    "记录 raw/decoded failures、p_L、binomial 标准误差、配置 SHA-256 与依赖版本；零失败计数以有限 shots 下的 95% 上界展示，避免将未观测到失败误写为 p_L=0。"
])
add_project(doc, "手写 VQE 与 Pauli 测量验证｜Python · Qiskit · SciPy", "2026.09 - 2026.10", [
    "从 Pauli Hamiltonian、参数化 ansatz、逐项期望值计算到经典优化，独立实现双量子比特 VQE；以 NumPy 精确对角化独立核验基态能量与 state fidelity。",
    "手动实现 ZI/IZ/ZZ/XX 的 basis rotation 与 shot-based 测量估计，对比 100、1,000、10,000 shots 下的能量统计偏差；为 Hamiltonian、期望值和优化结果编写自动化测试。"
])
add_project(doc, "物理约束主动学习：冷原子 Hall 标定｜Python · DMRG · ED · Gaussian Process", "2026.09 - 2026.10", [
    "将 Hall 磁通反转奇对称写入 Gaussian process，并结合多 seed 策略比较、冻结 holdout、输入哈希与质量控制，构建可审计的主动学习工作流。",
    "在公开 DMRG reference、有限 ED 和显式合成 prospective 数据上分层验证；保留有限尺寸先验失配与高漂移条件下策略失效的负结果，避免把数值结果夸大为真实实验加速。"
])

doc.add_page_break()

add_section(doc, "量子实验系统相关项目")
add_project(doc, "中性原子阵列标定与漂移监控数字孪生｜Python · NumPy · SciPy", "2026.10", [
    "模拟二维原子荧光成像中的 Poisson/readout noise、缺原子、平移、旋转、格距变化与饱和等故障；完成阵列几何、占据状态和漂移估计。",
    "实现坏帧 QC、状态滤波和人工复核建议；报告输入哈希与不确定度，明确系统为离线 synthetic-only 分析且不具备硬件控制能力。"
])
add_project(doc, "原子相干控制自动标定平台｜Python · SciPy · Monte Carlo", "2026.10", [
    "基于 shot-level 合成观测拟合 Rabi、Ramsey 与 spin-echo 序列，估计 Rabi frequency、detuning、T2* 与 T2，并输出拟合协方差。",
    "构建多轮漂移 campaign、失败运行拒绝及 pulse-sequence metadata compiler；下一测量点仅由仿真审批层追加，分析层不直接控制设备。"
])

add_section(doc, "既有科研与工程经历")
add_project(doc, "医学领域联邦大语言模型研究现状与展望｜一作", "2024.01 - 2024.06", [
    "研究大模型在医疗场景中的低秩微调、联邦学习与差分隐私；分析隐私保护与通信效率之间的权衡，论文已收录。"
])
add_project(doc, "基于网络空间安全的隐私加密保护可验证联邦学习方法｜一作", "2023.09 - 2024.01", [
    "结合安全多方计算与同态加密，在不暴露参与方数据的条件下实现模型训练与参数更新；采用 FedAvg 优化聚合过程。"
])
add_project(doc, "物联网终端设备无线安全检测、提示模板与网络安全报警装置｜专利项目 一作", "2023.03 - 2024.07", [
    "参与无线流量异常检测、访问控制与报警规则设计；完成提示模板结构设计与安全报警系统功能实现。"
])

add_section(doc, "荣誉奖项")
add_bullet(doc, "华为 ICT 比赛实践计算赛道省赛特等奖、国赛一等奖、全球赛三等奖；中国大学生计算机设计大赛国赛二等奖。")
add_bullet(doc, "全国大学生数学竞赛二等奖；中国高校计算机大赛网络挑战赛国赛三等奖、省赛二等奖；睿抗机器人大赛智能系统国赛二等奖。")

# Footer
for sec in doc.sections:
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = footer.add_run("唐雨梦｜量子算法与量子纠错方向")
    set_font(rr, 8, False, (110, 110, 110))

doc.core_properties.title = "唐雨梦 量子算法量子纠错实习中文简历"
doc.core_properties.author = "唐雨梦"
doc.save(OUT)
print(OUT)
