from pathlib import Path
from docx import Document

path = Path(r"D:\实习后简历\输出\唐雨梦_量子算法量子纠错实习_中文简历_本科计算机项目版.docx")
document = Document(path)
for paragraph in document.paragraphs:
    if paragraph.text.strip():
        print(paragraph.text)
for table_index, table in enumerate(document.tables, start=1):
    print(f"--- TABLE {table_index} ---")
    for row in table.rows:
        print(" | ".join(cell.text.replace("\n", " / ") for cell in row.cells))
