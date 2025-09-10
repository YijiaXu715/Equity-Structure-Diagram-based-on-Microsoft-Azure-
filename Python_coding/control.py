import os
import pdfplumber
from openpyxl import Workbook
import pandas as pd
import re

path = 'PDFs'
files = [os.path.join(path, i) for i in os.listdir(path) if i.endswith('.pdf')]

key_words1 = "控股股东及实际控制人情况"
# 定义一个关键词列表，以便检索包含这些词的单元格
keywords2 = ["单位负责人", "法定代表人"]

for file in files:
    with pdfplumber.open(file) as pdf:
        found = False
        wb = Workbook()
        ws = wb.active
        ws.title = "Extracted Data"
        pages_to_process = []
        for index, page in enumerate(pdf.pages):
            if key_words1 in page.extract_text():
                pages_to_process.append(index)
                break

        for i in pages_to_process:
            page = pdf.pages[i]
            tables = page.extract_tables()
            for page in pdf.pages:
                text = page.extract_text()
                if text and key_words1 in text:
                    found = True
                    tables = page.extract_tables()
                    if tables:
                        # 处理表格内容
                        for table in tables:
                            for row in table:
                                ws.append(row)
                    else:
                        # 处理文本内容
                        search_pattern = re.compile(r"法定代表人[:：]\s*([\u4e00-\u9fa5]+)")
                        match = search_pattern.search(text)
                        if match:
                            # 提取并打印“法定代表人”后面的这一行文字信息
                            print(match.group(1).strip())
                        else:
                            print("未找到‘法定代表人’的信息。")
                    break  # 找到后不再继续检查其他页面

                if not found:
                    pass

        excel_directory = 'Excel'
        if not os.path.exists(excel_directory):
            os.makedirs(excel_directory)
        excel_path = os.path.join(excel_directory, f"{os.path.splitext(os.path.basename(file))[0]}.xlsx")
        wb.save(excel_path)

        # 读取 Excel 文件
        df = pd.read_excel(excel_path)

        results = []
        # 遍历DataFrame来查找包含任一关键词的单元格
        for i in range(len(df)):
            for j in range(len(df.columns)):
                cell_value = str(df.iloc[i, j])
                if any(keyword in cell_value for keyword in keywords2):
                    result = df.iloc[i, j + 1] if j + 1 < len(df.columns) else None
                    results.append(result)

        # 打印或处理结果
        for result in results:
            print(result)
