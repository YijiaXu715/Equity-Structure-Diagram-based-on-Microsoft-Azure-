import pdfplumber
import pandas as pd
import os
import re

def clean_text(text):
    """清理文本，移除因换行导致的不必要空格"""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def strip_first_column(cell):
    """如果是字符串，则去除第一个列的前导和尾随空格"""
    if isinstance(cell, str):
        return cell.strip()
    return cell

def process_pdf(pdf_path, start_keyword, end_keyword, csv_filename):
    with pdfplumber.open(pdf_path) as pdf:
        processing = False
        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            if start_keyword in text:
                processing = True
            if processing:
                print(f"Processing page {page_num+1}")
                tables = page.extract_tables()
                for table in tables:
                    cleaned_table = [[clean_text(cell) for cell in row] for row in table]
                    df = pd.DataFrame(cleaned_table[1:], columns=cleaned_table[0])
                    df[df.columns[0]] = df[df.columns[0]].apply(lambda x: x.replace(' ', ''))
                    df[df.columns[0]] = df[df.columns[0]].apply(lambda x: str(x).replace(' ', ''))
                    mode = 'a' if os.path.exists(csv_filename) else 'w'
                    df.to_csv(csv_filename, mode=mode, index=False, header=False, encoding='utf-8')
            if end_keyword in text and processing:
                break

path = 'PDFs'
files = [os.path.join(path, i) for i in os.listdir(path) if i.endswith('.pdf')]
start_keyword = "控股参股"
end_keyword = "公司控制的结构化主体"

for file_path in files:
    csv_filename = f"{os.path.splitext(os.path.basename(file_path))[0]}_tables.csv"
    process_pdf(file_path, start_keyword, end_keyword, csv_filename)
    print(f"Processed {file_path}, tables saved to {csv_filename}")
