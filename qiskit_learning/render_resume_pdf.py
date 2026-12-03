from pathlib import Path
import fitz

source = Path(r"D:\wexinfile\xwechat_files\wxid_57zph8hbhuc522_678b\msg\file\2025-10\唐雨梦简历.pdf")
out = Path(r"D:\ferrite\qiskit_learning\resume_source_page.png")
document = fitz.open(source)
page = document[0]
pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
pix.save(out)
print(out)
