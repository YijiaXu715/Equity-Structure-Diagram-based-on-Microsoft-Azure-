from graphviz import Digraph
import pandas as pd

# 已有的向上追溯的CSV文件路径
csv_file_path_upstream = r'C:\Users\Lenovo\Desktop\Python\Python_study\pythonProject\output.csv'
# 向下追溯的CSV文件路径
csv_file_path_downstream = r'C:\Users\Lenovo\Desktop\Python\Python_study\pythonProject\603682_tables.csv'

# 定义列名
#column_names_upstream = ['Column', 'Row', 'Text', 'Page Number', 'Other Columns...']  # 根据实际情况调整列名
column_names_downstream = ['Company Name', 'Service Type', 'Share Percentage', 'Registered Capital', 'Total Assets', 'Net Assets', 'Profit', 'Unnamed: 7', 'Unnamed: 8']

# 读取CSV文件，确保包括文件中的所有数据行
df = pd.read_csv(csv_file_path_upstream)
df_downstream = pd.read_csv(csv_file_path_downstream, header=None, names=column_names_downstream)

# 初始化Graphviz有向图
dot = Digraph(comment='股权架构图')
dot.attr(fontname='Microsoft YaHei')

# 添加目标企业节点，这里使用您的目标企业代码
target_company = "603682"
dot.node(target_company, target_company, fontname='Microsoft YaHei')

# 颜色映射，根据服务类型分配不同的颜色
color_map = {
    '经营服务': '#FF000050',
    '信息科技': '#00FF0050',
    '投资管理': '#0000FF50',
    # 根据需要添加更多映射
}

# 根据向上追溯的CSV文件中的数据添加节点和边（股东→目标企业）
stop_processing = False  # 添加一个标志来指示何时停止处理数据

for index, row in df.iterrows():
    # 如果已经决定停止处理，则跳过当前迭代
    if stop_processing:
        continue

    #如果遇到指定的终止字符串，则设置标志为True并跳过后续处理
    if "持有无限售条件流通股的数量" in row['Text']:
        stop_processing = True
        continue

    if row['Column'] == 0 and row['Row'] != 0:  # 忽略标题行并查找股东名称所在的列
        shareholder = row['Text'].strip()
        page_number = row['Page Number']
        shareholder_key = f"{shareholder}_{page_number}_{row['Row']}"  # 创建唯一键以区分不同页/行的股东

        # 创建股东节点
        dot.node(shareholder_key, shareholder, fontname='Microsoft YaHei')

        # 查找股东对应的持股比例，假设比例位于第四列
        share_percentage_row = df[(df['Page Number'] == page_number) & (df['Row'] == row['Row']) & (df['Column'] == 3)]
        share_category_row = df[(df['Page Number'] == page_number) & (df['Row'] == row['Row']) & (df['Column'] == 7)]
        if not share_percentage_row.empty:
            share_percentage_text = str(share_percentage_row.iloc[0]['Text'])
            share_percentage = share_percentage_text.strip() if isinstance(share_percentage_text, str) else share_percentage_text
            share_category_text = str(share_category_row.iloc[0]['Text'])
            share_category = share_category_text.strip() if isinstance(share_category_text, str) else share_category_text
            # 检查是否包含“境外”
            if "境外" in share_category:
                # 如果包含“境外”，将股东框标红
                dot.node(shareholder_key, shareholder, fontname='Microsoft YaHei', color='red')
                dot.edge(shareholder_key, target_company, label=f"{share_percentage} ({share_category})",
                         fontname='Microsoft YaHei', color='red')
            else:
                # 添加带有股份比例和股份类别标签的边
                dot.edge(shareholder_key, target_company, label=f"{share_percentage} ({share_category})",
                         fontname='Microsoft YaHei')

            # 添加带有股份比例标签的边
            # dot.edge(shareholder_key, target_company, label=share_percentage, fontname='Microsoft YaHei')

# 根据向下追溯的CSV文件中的数据添加节点和边（目标企业→被投资企业）
for index, row in df_downstream.iterrows():
    subsidiary = str(row['Company Name']).strip()  # 被投资企业的名称
    service_type = str(row['Service Type']).strip()  # 服务类型
    fill_color = color_map.get(service_type, 'gray')  # 根据服务类型获取颜色，未映射的类型使用灰色
    subsidiary_key = f"subsidiary_{index}"  # 创建唯一键
    dot.node(subsidiary_key, subsidiary, style='filled', fillcolor=fill_color, fontname='Microsoft YaHei')  # 创建被投资企业节点

    # 假设持股比例在"Share Percentage"列
    share_percentage = str(row['Share Percentage']).strip() if not pd.isnull(row['Share Percentage']) else ""
    dot.edge(target_company, subsidiary_key, label=share_percentage, fontname='Microsoft YaHei')  # 添加边

# 保存图形文件到新的路径
output_path = r'C:\Users\Lenovo\Desktop\Python\Python_study\pythonProject\equity_structure'
dot.render(output_path, view=False)

# 返回生成文件的路径
print(output_path + '.pdf')  # Graphviz默认输出为PDF格式