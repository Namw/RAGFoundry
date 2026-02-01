import os
import pandas as pd
import openpyxl
from typing import Union

class ExcelChunker:
    def __init__(self, path: str, sheet_name: Union[str, None] = None):
        """
        Excel 文件加载与清洗工具
        :param path: Excel 或 CSV 文件路径
        :param sheet_name: 指定要加载的 sheet（默认第一个）
        """
        self.path = path
        self.sheet_name = sheet_name
        self.df = None

    def load(self) -> dict:
        datas = {}
        """加载 Excel 或 CSV 文件"""
        ext = os.path.splitext(self.path)[1].lower()
        if ext in ['.xlsx', '.xls']:
            all_sheets = self._load_excel_with_merges()  # dict: sheet_name -> df
            for sheet, sheet_df in all_sheets.items():
                clean_df = self.clean_sheet(sheet_df)
                datas[sheet] = clean_df
            print(f"[INFO] 未指定 sheet_name，已加载全部 {len(all_sheets)} 个 sheet")
        else:
            raise ValueError(f"Unsupported file type: {ext}")

        return datas

    def _load_excel_with_merges(self) -> dict:
        """加载 Excel 文件并处理合并单元格（所有 sheet）"""
        wb = openpyxl.load_workbook(self.path, data_only=True)
        sheet_dict = {}

        for ws in wb.worksheets:
            sheet_name = ws.title
            data = [[cell.value for cell in row] for row in ws.iter_rows()]

            # 处理合并单元格
            for merged_range in ws.merged_cells.ranges:
                min_row, min_col, max_row, max_col = (
                    merged_range.min_row,
                    merged_range.min_col,
                    merged_range.max_row,
                    merged_range.max_col,
                )
                top_left_value = ws.cell(row=min_row, column=min_col).value
                for r in range(min_row, max_row + 1):
                    for c in range(min_col, max_col + 1):
                        data[r - 1][c - 1] = top_left_value

            df = pd.DataFrame(data)
            df = df.dropna(how="all").reset_index(drop=True)
            sheet_dict[sheet_name] = df

        print(f"[INFO] 已加载 {len(sheet_dict)} 个 sheet: {list(sheet_dict.keys())}")
        return sheet_dict

    def clean_sheet(self, df: pd.DataFrame) -> pd.DataFrame:
        """清理单个 sheet 的数据"""
        df = df.copy()

        # 删除整行都是 NaN 的行
        df = df.dropna(how="all").reset_index(drop=True)

        # 删除整列都是 NaN 的列
        df = df.dropna(axis=1, how="all")

        # 统一列名为字符串
        df.columns = df.columns.astype(str)

        # 删除列名中包含 'Unnamed' 的列
        df = df.loc[:, ~df.columns.str.contains("Unnamed")]

        # 填充 NaN
        for col in df.columns:
            df[col] = df[col].astype(str).fillna("N/A")

        # 重置索引
        df = df.reset_index(drop=True)

        return df