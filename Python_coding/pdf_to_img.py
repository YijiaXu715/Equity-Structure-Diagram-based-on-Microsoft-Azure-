import os
import PyPDF2
from pdf2image import convert_from_path


def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

def find_pages_with_keywords(pdf_path, start_keyword, end_keyword):
    start_page_index = None
    end_page_index = None

    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        num_pages = len(reader.pages)

        for i in range(num_pages):
            page_text = reader.pages[i].extract_text()

            if start_page_index is None and start_keyword in page_text:
                start_page_index = i
                # 检查同一页是否也包含结束关键字
                if end_keyword in page_text:
                    end_page_index = i
                    break

            if end_page_index is None and end_keyword in page_text and i > start_page_index:
                end_page_index = i
                break

    return start_page_index, end_page_index


def convert_pages_to_images(pdf_path, start_page, end_page, output_dir, dpi=600):
    images = convert_from_path(pdf_path, first_page=start_page + 1, last_page=end_page + 1, fmt='jpeg', dpi=dpi)
    ensure_dir(output_dir)  # 确保输出目录存在
    for i, image in enumerate(images, start=start_page):
        image.save(os.path.join(output_dir, f'page_{i}.jpg'), 'JPEG')



def main():
    pdf_filename = input("请输入证券代码: ") + '.pdf'
    pdf_folder = 'PDFs'  # PDF文件所在的文件夹
    images_folder = 'images'  # 图片要保存到的文件夹
    pdf_path = os.path.join(pdf_folder, pdf_filename)  # 构建PDF文件的完整路径

    start_keyword = '前十名股东持股情况'
    end_keyword = '前十名无限售条件股东持股情况'

    start_page, end_page = find_pages_with_keywords(pdf_path, start_keyword, end_keyword)
    if start_page is not None and end_page is not None:
        output_dir = os.path.join(images_folder, os.path.splitext(pdf_filename)[0])  # 图片的输出目录
        convert_pages_to_images(pdf_path, start_page, end_page, output_dir)
        print(f"转换完成。起始页: {start_page}, 结束页: {end_page}")
    else:
        print("未找到指定的关键字页面。")


if __name__ == "__main__":
    main()