from pathlib import Path
from docx import Document

source = Path(r"D:\实习后简历\输出\唐雨梦_量子算法量子纠错实习_中文简历_本科计算机项目版.docx")
target = Path(r"D:\ferrite\qiskit_learning\resume_output\唐雨梦_量子算法量子纠错实习_中文简历_最终版.docx")

document = Document(source)

# The older federated-learning / privacy-computing project group has already been
# replaced in this base document. Remove its residual mention from the skills line
# so the resume stays consistently targeted to quantum algorithms and QEC.
old = "；联邦学习、隐私计算与网络安全项目经历。"
new = "；机器学习与系统工程基础。"
for paragraph in document.paragraphs:
    for run in paragraph.runs:
        if old in run.text:
            run.text = run.text.replace(old, new)
for table in document.tables:
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    if old in run.text:
                        run.text = run.text.replace(old, new)

document.core_properties.title = "唐雨梦 量子算法量子纠错实习中文简历"
document.core_properties.author = "唐雨梦"
document.save(target)

print(target)
print("federated_learning_residual:", any("联邦学习" in paragraph.text for paragraph in document.paragraphs))
print("patent_residual:", any("专利" in paragraph.text for paragraph in document.paragraphs))
