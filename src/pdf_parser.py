"""
PDF解析模块 - 提取财报文本和表格
"""

import pdfplumber
import fitz  # PyMuPDF
from typing import List, Dict, Any, Optional
import pandas as pd
import io
import re


class PDFParser:
    """PDF财报解析器"""
    
    def __init__(self):
        self.max_pages_to_preview = 5
    
    def parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        解析PDF文件，提取文本和表格
        
        Args:
            file_path: PDF文件路径
            
        Returns:
            包含文本、表格、元信息的字典
        """
        result = {
            "file_path": file_path,
            "text_content": "",
            "tables": [],
            "metadata": {},
            "pages_count": 0
        }
        
        # 使用pdfplumber提取表格和文本
        with pdfplumber.open(file_path) as pdf:
            result["pages_count"] = len(pdf.pages)
            full_text = []
            
            for i, page in enumerate(pdf.pages):
                # 提取文本
                text = page.extract_text() or ""
                full_text.append(f"\n--- 第{i+1}页 ---\n{text}")
                
                # 提取表格
                tables = page.extract_tables()
                for table in tables:
                    if table and len(table) > 1:  # 至少有表头和一行数据
                        result["tables"].append({
                            "page": i + 1,
                            "data": table
                        })
            
            result["text_content"] = "\n".join(full_text)
        
        # 使用PyMuPDF获取元信息
        with fitz.open(file_path) as doc:
            result["metadata"] = {
                "title": doc.metadata.get("title", ""),
                "author": doc.metadata.get("author", ""),
                "subject": doc.metadata.get("subject", ""),
                "page_count": len(doc)
            }
        
        return result
    
    def extract_key_pages(self, file_path: str) -> Dict[str, Any]:
        """
        智能提取关键页面（财报通常有固定结构）
        
        Args:
            file_path: PDF路径
            
        Returns:
            分类后的内容
        """
        result = {
            "company_name": "",
            "report_period": "",
            "balance_sheet": [],
            "income_statement": [],
            "cash_flow_statement": [],
            "raw_content": ""
        }
        
        with pdfplumber.open(file_path) as pdf:
            all_text = []
            
            for i, page in enumerate(pdf.pages):
                text = page.extract_text() or ""
                all_text.append(text)
                
                # 识别公司名称（通常在开头几页）
                if i < 3 and not result["company_name"]:
                    company = self._extract_company_name(text)
                    if company:
                        result["company_name"] = company
                
                # 识别报告期
                if not result["report_period"]:
                    period = self._extract_report_period(text)
                    if period:
                        result["report_period"] = period
                
                # 识别三大表
                tables = page.extract_tables()
                for table in tables:
                    if not table:
                        continue
                    
                    # 转换表头为文本用于识别
                    header_text = " ".join(str(cell) for cell in table[0] if cell)
                    
                    if self._is_balance_sheet(header_text, table):
                        result["balance_sheet"].append({
                            "page": i + 1,
                            "data": table
                        })
                    elif self._is_income_statement(header_text, table):
                        result["income_statement"].append({
                            "page": i + 1,
                            "data": table
                        })
                    elif self._is_cash_flow_statement(header_text, table):
                        result["cash_flow_statement"].append({
                            "page": i + 1,
                            "data": table
                        })
            
            result["raw_content"] = "\n\n".join(all_text)
        
        return result
    
    def _extract_company_name(self, text: str) -> str:
        """提取公司名称"""
        # 常见模式：xxx公司、xxx集团、xxx股份
        patterns = [
            r'([^\n]{2,20}?(?:公司|集团|股份|企业|银行|保险|证券))(?:20\d{2}|年度报告|半年度|季度)',
            r'^(.*?)(?:股份有限公司|有限责任公司|有限公司)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        return ""
    
    def _extract_report_period(self, text: str) -> str:
        """提取报告期"""
        # 匹配 2023年年度报告、2023年1-6月、2023年三季度等
        patterns = [
            r'(20\d{2})\s*年\s*度\s*报告',
            r'(20\d{2})\s*年\s*(第)?[一二三四1234]\s*季度',
            r'(20\d{2})\s*年\s*\d+\s*月\s*[至~-]\s*\d+\s*月',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return ""
    
    def _is_balance_sheet(self, header_text: str, table: List) -> bool:
        """判断是否为资产负债表"""
        keywords = [
            "资产", "负债", "所有者权益", "股东权益",
            "asset", "liabilit", "equity",
            "資產", "負債", "權益"
        ]
        header_lower = header_text.lower()
        return any(kw in header_lower for kw in keywords)
    
    def _is_income_statement(self, header_text: str, table: List) -> bool:
        """判断是否为利润表/损益表"""
        keywords = [
            "利润", "损益", "收入", "成本", "费用",
            "income", "profit", "loss", "revenue",
            "收益", "盈虧", "收入"
        ]
        header_lower = header_text.lower()
        return any(kw in header_lower for kw in keywords)
    
    def _is_cash_flow_statement(self, header_text: str, table: List) -> bool:
        """判断是否为现金流量表"""
        keywords = [
            "现金流量", "现金流入", "现金流出",
            "cash flow", "operating", "investing", "financing",
            "現金流量"
        ]
        header_lower = header_text.lower()
        return any(kw in header_lower for kw in keywords)
    
    def table_to_dataframe(self, table_data: List[List]) -> pd.DataFrame:
        """将表格数据转换为DataFrame"""
        if not table_data or len(table_data) < 2:
            return pd.DataFrame()
        
        # 第一行作为表头
        headers = [str(cell).strip() if cell else "" for cell in table_data[0]]
        
        # 剩余行作为数据
        data = []
        for row in table_data[1:]:
            cleaned_row = [str(cell).strip() if cell else "" for cell in row]
            if any(cleaned_row):  # 跳过空行
                data.append(cleaned_row)
        
        return pd.DataFrame(data, columns=headers)


# 测试代码
if __name__ == "__main__":
    parser = PDFParser()
    # 测试代码示例
    print("PDF Parser 模块已加载")
