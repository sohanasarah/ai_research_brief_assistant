from pathlib import Path
from pypdf import PdfReader

project_folder = Path(__file__).resolve().parent
reader = PdfReader(project_folder / "paper.pdf")

page_number = 6
page = reader.pages[page_number - 1]

text = page.extract_text()

if not text or not text.strip():
    raise ValueError("No text was extracted from this page.")

output = project_folder / "page_6_plain.txt"
output.write_text(text, encoding="utf-8")

print(f"Saved PDF page {page_number} to {output}")