"""
Excel生成模块 - 生成标准化的财务对比Excel文件
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from typing import Dict, List, Any, Optional
from datetime import datetime
import os


class ExcelGenerator:
    """财务对比Excel生成器"""
    
    # 样式定义
    HEADER_FILL = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    COMPANY_FILL = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
    SECTION_FILL = PatternFill(start_color="B8CCE4", end_color="B8CCE4", fill_type="solid")
    
    HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
    COMPANY_FONT = Font(bold=True, size=11)
    SECTION_FONT = Font(bold=True, size=10)
    
    CENTER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)
    LEFT_ALIGN = Alignment(horizontal="left", vertical="center")
    RIGHT_ALIGN = Alignment(horizontal="right", vertical="center")
    
    THIN_BORDER = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    def __init__(self, output_dir: str = "output"):
        """
        初始化生成器
        
        Args:
            output_dir: 输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_comparison_excel(
        self,
        standardized_data: List[Dict[str, Any]],
        filename: Optional[str] = None
    ) -> str:
        """
        生成财务对比Excel文件
        
        Args:
            standardized_data: 标准化后的财务数据列表
            filename: 输出文件名，默认为自动生成
            
        Returns:
            生成的文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"财务对比分析_{timestamp}.xlsx"
        
        output_path = os.path.join(self.output_dir, filename)
        
        # 创建工作簿
        wb = Workbook()
        
        # 创建汇总表
        self._create_summary_sheet(wb.active, standardized_data)
        
        # 创建详细报表
        self._create_detail_sheets(wb, standardized_data)
        
        # 创建原始数据表
        self._create_raw_data_sheet(wb, standardized_data)
        
        # 保存文件
        wb.save(output_path)
        
        return output_path
    
    def _create_summary_sheet(self, ws, data: List[Dict[str, Any]]):
        """创建汇总对比表"""
        ws.title = "财务指标对比"
        
        # 准备数据
        companies = [d.get("company_name", f"公司{i+1}") for i, d in enumerate(data)]
        periods = [d.get("report_period", "") for d in data]
        standards = [d.get("original_standard", "") for d in data]
        
        # 标题行
        row = 1
        ws.merge_cells(f"A{row}:B{row}")
        ws[f"A{row}"] = "财务指标对比分析表"
        ws[f"A{row}"].font = Font(bold=True, size=14)
        ws[f"A{row}"].alignment = self.CENTER_ALIGN
        row += 2
        
        # 公司信息头
        ws[f"A{row}"] = "指标"
        ws[f"B{row}"] = "单位"
        
        for i, company in enumerate(companies):
            col_letter = chr(ord('C') + i)
            ws[f"{col_letter}{row}"] = f"{company}\n({periods[i]})"
            ws[f"{col_letter}{row}"].alignment = self.CENTER_ALIGN
            ws[f"{col_letter}{row}"].fill = self.COMPANY_FILL
            ws[f"{col_letter}{row}"].font = self.COMPANY_FONT
        
        # 设置表头样式
        ws[f"A{row}"].fill = self.HEADER_FILL
        ws[f"A{row}"].font = self.HEADER_FONT
        ws[f"B{row}"].fill = self.HEADER_FILL
        ws[f"B{row}"].font = self.HEADER_FONT
        row += 1
        
        # 资产负债表部分
        ws[f"A{row}"] = "【资产负债表】"
        ws[f"A{row}"].fill = self.SECTION_FILL
        ws[f"A{row}"].font = self.SECTION_FONT
        row += 1
        
        balance_items = [
            ("总资产", "total_assets", "元"),
            ("总负债", "total_liabilities", "元"),
            ("所有者权益", "total_equity", "元"),
            ("流动资产", "current_assets", "元"),
            ("非流动资产", "non_current_assets", "元"),
            ("流动负债", "current_liabilities", "元"),
            ("非流动负债", "non_current_liabilities", "元"),
        ]
        
        for item_name, item_key, unit in balance_items:
            ws[f"A{row}"] = item_name
            ws[f"B{row}"] = unit
            for i, d in enumerate(data):
                col_letter = chr(ord('C') + i)
                value = d.get("balance_sheet", {}).get(item_key, "")
                ws[f"{col_letter}{row}"] = value
            row += 1
        
        row += 1
        
        # 利润表部分
        ws[f"A{row}"] = "【利润表】"
        ws[f"A{row}"].fill = self.SECTION_FILL
        ws[f"A{row}"].font = self.SECTION_FONT
        row += 1
        
        income_items = [
            ("营业收入", "revenue", "元"),
            ("营业成本", "operating_cost", "元"),
            ("毛利", "gross_profit", "元"),
            ("营业利润", "operating_profit", "元"),
            ("净利润", "net_profit", "元"),
        ]
        
        for item_name, item_key, unit in income_items:
            ws[f"A{row}"] = item_name
            ws[f"B{row}"] = unit
            for i, d in enumerate(data):
                col_letter = chr(ord('C') + i)
                value = d.get("income_statement", {}).get(item_key, "")
                ws[f"{col_letter}{row}"] = value
            row += 1
        
        row += 1
        
        # 现金流量表部分
        ws[f"A{row}"] = "【现金流量表】"
        ws[f"A{row}"].fill = self.SECTION_FILL
        ws[f"A{row}"].font = self.SECTION_FONT
        row += 1
        
        cashflow_items = [
            ("经营活动现金流净额", "operating_cash_flow", "元"),
            ("投资活动现金流净额", "investing_cash_flow", "元"),
            ("筹资活动现金流净额", "financing_cash_flow", "元"),
        ]
        
        for item_name, item_key, unit in cashflow_items:
            ws[f"A{row}"] = item_name
            ws[f"B{row}"] = unit
            for i, d in enumerate(data):
                col_letter = chr(ord('C') + i)
                value = d.get("cash_flow", {}).get(item_key, "")
                ws[f"{col_letter}{row}"] = value
            row += 1
        
        # 调整列宽
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 10
        for i in range(len(companies)):
            col_letter = chr(ord('C') + i)
            ws.column_dimensions[col_letter].width = 20
        
        # 设置边框
        for row_cells in ws[f"A1:{chr(ord('C') + len(companies) - 1)}{row-1}"]:
            for cell in row_cells:
                cell.border = self.THIN_BORDER
    
    def _create_detail_sheets(self, wb: Workbook, data: List[Dict[str, Any]]):
        """为每个公司创建详细报表"""
        for i, d in enumerate(data):
            company_name = d.get("company_name", f"公司{i+1}")
            # 简化公司名作为sheet名（Excel限制31字符）
            sheet_name = company_name[:20] if len(company_name) > 20 else company_name
            
            ws = wb.create_sheet(title=sheet_name)
            
            row = 1
            ws[f"A{row}"] = f"{company_name} - {d.get('report_period', '')}"
            ws[f"A{row}"].font = Font(bold=True, size=12)
            row += 2
            
            # 会计准则信息
            ws[f"A{row}"] = "会计准则"
            ws[f"B{row}"] = d.get("original_standard", "")
            ws[f"A{row}"].font = Font(bold=True)
            row += 1
            
            ws[f"A{row}"] = "货币单位"
            ws[f"B{row}"] = d.get("currency", "")
            row += 2
            
            # 资产负债表
            ws[f"A{row}"] = "资产负债表"
            ws[f"A{row}"].fill = self.SECTION_FILL
            ws[f"A{row}"].font = self.SECTION_FONT
            row += 1
            
            for key, value in d.get("balance_sheet", {}).items():
                ws[f"A{row}"] = key
                ws[f"B{row}"] = value
                row += 1
            
            row += 1
            
            # 利润表
            ws[f"A{row}"] = "利润表"
            ws[f"A{row}"].fill = self.SECTION_FILL
            ws[f"A{row}"].font = self.SECTION_FONT
            row += 1
            
            for key, value in d.get("income_statement", {}).items():
                ws[f"A{row}"] = key
                ws[f"B{row}"] = value
                row += 1
            
            row += 1
            
            # 现金流量表
            ws[f"A{row}"] = "现金流量表"
            ws[f"A{row}"].fill = self.SECTION_FILL
            ws[f"A{row}"].font = self.SECTION_FONT
            row += 1
            
            for key, value in d.get("cash_flow", {}).items():
                ws[f"A{row}"] = key
                ws[f"B{row}"] = value
                row += 1
            
            # 转换说明
            if d.get("conversion_notes"):
                row += 2
                ws[f"A{row}"] = "标准化转换说明"
                ws[f"A{row}"].font = Font(bold=True, color="FF0000")
                row += 1
                for note in d["conversion_notes"]:
                    ws[f"A{row}"] = note
                    row += 1
            
            # 调整列宽
            ws.column_dimensions['A'].width = 35
            ws.column_dimensions['B'].width = 25
    
    def _create_raw_data_sheet(self, wb: Workbook, data: List[Dict[str, Any]]):
        """创建原始数据表（便于进一步分析）"""
        ws = wb.create_sheet(title="原始数据")
        
        # 创建DataFrame
        rows = []
        for d in data:
            base_info = {
                "公司名称": d.get("company_name", ""),
                "报告期": d.get("report_period", ""),
                "会计准则": d.get("original_standard", ""),
                "目标准则": d.get("target_standard", ""),
                "货币": d.get("currency", "")
            }
            
            # 合并所有数据
            for statement_type in ["balance_sheet", "income_statement", "cash_flow"]:
                for key, value in d.get(statement_type, {}).items():
                    base_info[f"{statement_type}.{key}"] = value
            
            rows.append(base_info)
        
        df = pd.DataFrame(rows)
        
        # 写入Excel
        for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
            for c_idx, value in enumerate(row, 1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)
                if r_idx == 1:
                    cell.fill = self.HEADER_FILL
                    cell.font = self.HEADER_FONT
                    cell.alignment = self.CENTER_ALIGN
    
    def generate_individual_excel(
        self,
        financial_data: Dict[str, Any],
        filename: Optional[str] = None
    ) -> str:
        """
        为单个公司生成Excel
        
        Args:
            financial_data: 单个公司的财务数据
            filename: 输出文件名
            
        Returns:
            生成的文件路径
        """
        company_name = financial_data.get("company_name", "Unknown")
        period = financial_data.get("report_period", "")
        
        if not filename:
            safe_name = "".join(c if c.isalnum() else "_" for c in company_name)
            filename = f"{safe_name}_{period}.xlsx".replace(" ", "_")
        
        return self.generate_comparison_excel([financial_data], filename)
