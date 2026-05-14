import sys
from pathlib import Path
from PyPDF2 import PdfReader

pdf_paths = [
    r"c:\\Users\\Dixit_Nagda\\DAY_6__Multi-Agent__Session\\MultiAgent_TokenOptimizer_ImplementationPlan.pdf",
    r"c:\\Users\\Dixit_Nagda\\DAY_6__Multi-Agent__Session\\Track_A_Customer_Support.pdf",
    r"c:\\Users\\Dixit_Nagda\\DAY_6__Multi-Agent__Session\\Track_B_Content_Production.pdf",
    r"c:\\Users\\Dixit_Nagda\\DAY_6__Multi-Agent__Session\\Track_C_QA_Pipeline.pdf",
]

for pdf_path in pdf_paths:
    reader = PdfReader(pdf_path)
    text = "".join(page.extract_text() or "" for page in reader.pages)
    txt_path = Path(pdf_path + ".txt")
    txt_path.write_text(text, encoding="utf-8")
    print(f"Extracted to {txt_path}")
