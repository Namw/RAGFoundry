import os
from App.RagLab.StructureChunk.ExcelChunker import ExcelChunker
import json

path = "/Users/wangchunyang/PycharmProjects/ai_study_913/App/resource/"
file_names = [
    "MTBG产研团队&作战中心对接人.xlsx"
]
for file_name in file_names:
    file_path = os.path.join(path, file_name)
    chunker = ExcelChunker(path=file_path)
    df = chunker.load()  # 已返回清洗后的 DataFrame，带 sheet_name 列

print('jjj')