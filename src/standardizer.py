"""
会计准则标准化模块 - 处理不同准则间的差异，确保数据可比性
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum


class AccountingStandard(Enum):
    """会计准则枚举"""
    CAS = "CAS"           # 中国企业会计准则
    US_GAAP = "US_GAAP"   # 美国通用会计准则
    IFRS = "IFRS"         # 国际财务报告准则
    HKFRS = "HKFRS"       # 香港财务报告准则
    UNKNOWN = "Unknown"


class StandardConverter:
    """
    会计准则转换器
    
    处理不同会计准则间的差异，将数据统一转换为目标准则格式
    """
    
    # 各准则的主要差异及调整系数/方法
    CONVERSION_RULES = {
        # 从CAS转换到其他准则
        ("CAS", "IFRS"): {
            "description": "CAS与IFRS在大多数方面已趋同，主要差异在部分资产减值和公允价值计量",
            "adjustments": {}
        },
        ("CAS", "US_GAAP"): {
            "description": "US GAAP与CAS存在较多差异，特别是租赁、收入确认等方面",
            "adjustments": {}
        },
        # 从US GAAP转换
        ("US_GAAP", "IFRS"): {
            "description": "US GAAP与IFRS在存货计价、资产减值等方面存在差异",
            "adjustments": {
                # 例如：LIFO库存调整
                "inventory_method": "可能需要从LIFO调整为FIFO"
            }
        },
        ("US_GAAP", "CAS"): {
            "description": "US GAAP转换为CAS",
            "adjustments": {}
        },
        # 从IFRS转换
        ("IFRS", "CAS"): {
            "description": "IFRS与CAS已高度趋同",
            "adjustments": {}
        },
        ("IFRS", "US_GAAP"): {
            "description": "IFRS转换为US GAAP",
            "adjustments": {}
        }
    }
    
    # 报表项目在不同准则下的名称映射
    FIELD_NAME_MAPPINGS = {
        "balance_sheet": {
            "CAS": {
                "total_assets": "资产总计",
                "total_liabilities": "负债合计",
                "total_equity": "所有者权益合计",
                "current_assets": "流动资产合计",
                "non_current_assets": "非流动资产合计",
                "current_liabilities": "流动负债合计",
                "non_current_liabilities": "非流动负债合计"
            },
            "US_GAAP": {
                "total_assets": "Total Assets",
                "total_liabilities": "Total Liabilities",
                "total_equity": "Total Stockholders' Equity",
                "current_assets": "Total Current Assets",
                "non_current_assets": "Total Non-current Assets",
                "current_liabilities": "Total Current Liabilities",
                "non_current_liabilities": "Total Non-current Liabilities"
            },
            "IFRS": {
                "total_assets": "Total Assets",
                "total_liabilities": "Total Liabilities",
                "total_equity": "Total Equity",
                "current_assets": "Total Current Assets",
                "non_current_assets": "Total Non-current Assets",
                "current_liabilities": "Total Current Liabilities",
                "non_current_liabilities": "Total Non-current Liabilities"
            },
            "HKFRS": {
                "total_assets": "資產總值",
                "total_liabilities": "負債總額",
                "total_equity": "權益總額",
                "current_assets": "流動資產",
                "non_current_assets": "非流動資產",
                "current_liabilities": "流動負債",
                "non_current_liabilities": "非流動負債"
            }
        },
        "income_statement": {
            "CAS": {
                "revenue": "营业收入",
                "operating_cost": "营业成本",
                "gross_profit": "毛利",
                "operating_profit": "营业利润",
                "total_profit": "利润总额",
                "net_profit": "净利润"
            },
            "US_GAAP": {
                "revenue": "Revenue",
                "operating_cost": "Cost of Revenue",
                "gross_profit": "Gross Profit",
                "operating_profit": "Operating Income",
                "total_profit": "Income Before Tax",
                "net_profit": "Net Income"
            },
            "IFRS": {
                "revenue": "Revenue",
                "operating_cost": "Cost of Sales",
                "gross_profit": "Gross Profit",
                "operating_profit": "Operating Profit",
                "total_profit": "Profit Before Tax",
                "net_profit": "Profit for the Year"
            },
            "HKFRS": {
                "revenue": "收益",
                "operating_cost": "銷售成本",
                "gross_profit": "毛利",
                "operating_profit": "經營溢利",
                "total_profit": "除稅前溢利",
                "net_profit": "年度溢利"
            }
        },
        "cash_flow": {
            "CAS": {
                "operating_cash_flow": "经营活动产生的现金流量净额",
                "investing_cash_flow": "投资活动产生的现金流量净额",
                "financing_cash_flow": "筹资活动产生的现金流量净额"
            },
            "US_GAAP": {
                "operating_cash_flow": "Net Cash from Operating Activities",
                "investing_cash_flow": "Net Cash from Investing Activities",
                "financing_cash_flow": "Net Cash from Financing Activities"
            },
            "IFRS": {
                "operating_cash_flow": "Net Cash from Operating Activities",
                "investing_cash_flow": "Net Cash from Investing Activities",
                "financing_cash_flow": "Net Cash from Financing Activities"
            },
            "HKFRS": {
                "operating_cash_flow": "經營活動所得現金淨額",
                "investing_cash_flow": "投資活動所用現金淨額",
                "financing_cash_flow": "融資活動所得現金淨額"
            }
        }
    }
    
    def __init__(self, target_standard: AccountingStandard = AccountingStandard.CAS):
        """
        初始化转换器
        
        Args:
            target_standard: 目标会计准则
        """
        self.target_standard = target_standard
    
    def detect_standard(self, financial_data: Dict[str, Any]) -> AccountingStandard:
        """
        自动检测财报使用的会计准则
        
        Args:
            financial_data: 财务数据字典
            
        Returns:
            检测到的会计准则
        """
        # 从数据中获取声明的准则
        declared = financial_data.get("accounting_standard", "").upper()
        
        if "CAS" in declared or "中国" in declared:
            return AccountingStandard.CAS
        elif "US" in declared or "GAAP" in declared:
            return AccountingStandard.US_GAAP
        elif "HK" in declared or "香港" in declared:
            return AccountingStandard.HKFRS
        elif "IFRS" in declared or "国际" in declared:
            return AccountingStandard.IFRS
        
        # 如果没有声明，尝试从字段名推断
        balance_sheet = financial_data.get("balance_sheet", {})
        
        # 检查字段名语言
        for key in balance_sheet.keys():
            key_str = str(key).lower()
            if any(char in key for char in ["资", "负", "权"]):
                return AccountingStandard.CAS
            elif any(char in key for char in ["資", "負", "權"]):
                return AccountingStandard.HKFRS
            elif "asset" in key_str or "liabilit" in key_str or "equity" in key_str:
                return AccountingStandard.IFRS  # 可能是US GAAP或IFRS
        
        return AccountingStandard.UNKNOWN
    
    def standardize(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        将财务数据标准化为目标会计准则格式
        
        Args:
            financial_data: 原始财务数据
            
        Returns:
            标准化后的数据
        """
        source_standard = self.detect_standard(financial_data)
        
        result = {
            "original_standard": source_standard.value,
            "target_standard": self.target_standard.value,
            "company_name": financial_data.get("company_name", ""),
            "report_period": financial_data.get("report_period", ""),
            "currency": financial_data.get("currency", "CNY"),
            "conversion_notes": []
        }
        
        # 添加转换说明
        if source_standard != self.target_standard:
            rule_key = (source_standard.value, self.target_standard.value)
            if rule_key in self.CONVERSION_RULES:
                result["conversion_notes"].append(
                    self.CONVERSION_RULES[rule_key]["description"]
                )
        
        # 标准化各报表
        result["balance_sheet"] = self._standardize_statement(
            financial_data.get("balance_sheet", {}),
            "balance_sheet",
            source_standard
        )
        
        result["income_statement"] = self._standardize_statement(
            financial_data.get("income_statement", {}),
            "income_statement",
            source_standard
        )
        
        result["cash_flow"] = self._standardize_statement(
            financial_data.get("cash_flow", {}),
            "cash_flow",
            source_standard
        )
        
        return result
    
    def _standardize_statement(
        self, 
        data: Dict[str, Any], 
        statement_type: str,
        source_standard: AccountingStandard
    ) -> Dict[str, Any]:
        """
        标准化单个报表
        
        Args:
            data: 原始报表数据
            statement_type: 报表类型
            source_standard: 源会计准则
            
        Returns:
            标准化后的报表
        """
        result = {}
        
        # 获取字段映射
        mappings = self.FIELD_NAME_MAPPINGS.get(statement_type, {})
        source_names = mappings.get(source_standard.value, {})
        target_names = mappings.get(self.target_standard.value, {})
        
        # 反向映射：从源准则字段名找到标准字段名
        reverse_map = {v: k for k, v in source_names.items()}
        
        # 标准化每个字段
        for key, value in data.items():
            # 找到标准字段名
            standard_key = reverse_map.get(key, key)
            # 使用目标准则的字段名
            target_key = target_names.get(standard_key, standard_key)
            result[target_key] = value
        
        return result
    
    def batch_standardize(
        self, 
        financial_data_list: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """批量标准化多个公司的财务数据"""
        return [self.standardize(data) for data in financial_data_list]


@dataclass
class ComparisonTemplate:
    """对比分析模板"""
    companies: List[str]
    periods: List[str]
    metrics: Dict[str, List[str]]
    
    @classmethod
    def create_default(cls) -> "ComparisonTemplate":
        """创建默认对比模板"""
        return cls(
            companies=[],
            periods=[],
            metrics={
                "balance_sheet": [
                    "total_assets",
                    "total_liabilities", 
                    "total_equity",
                    "current_assets",
                    "current_liabilities"
                ],
                "income_statement": [
                    "revenue",
                    "operating_profit",
                    "net_profit"
                ],
                "cash_flow": [
                    "operating_cash_flow",
                    "investing_cash_flow",
                    "financing_cash_flow"
                ]
            }
        )
