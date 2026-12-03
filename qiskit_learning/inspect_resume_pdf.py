from pathlib import Path
from pypdf import PdfReader

path = Path(r"D:\wexinfile\xwechat_files\wxid_57zph8hbhuc522_678b\msg\file\2025-10\唐雨梦简历.pdf")
reader = PdfReader(path)
print("PAGES", len(reader.pages))
for index, page in enumerate(reader.pages, start=1):
    print(f"---PAGE {index}---")
    print(page.extract_text())
