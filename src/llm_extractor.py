"""
LLM信息提取模块 - 使用Kimi API提取结构化财务数据
"""

import json
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class FinancialData:
    """财务数据结构"""
    company_name: str
    report_period: str
    accounting_standard: str  # CAS / US GAAP / IFRS / HKFRS
    currency: str
    
    # 资产负债表关键指标
    balance_sheet: Dict[str, Any]
    
    # 利润表关键指标
    income_statement: Dict[str, Any]
    
    # 现金流量表关键指标
    cash_flow: Dict[str, Any]


class LLMExtractor:
    """基于LLM的财务数据提取器"""
    
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """
        初始化提取器
        
        Args:
            api_key: Kimi API密钥，如果不提供则尝试从环境变量获取
            base_url: API基础URL
        """
        self.api_key = api_key or os.getenv("KIMI_API_KEY")
        self.base_url = base_url or os.getenv("KIMI_BASE_URL", "https://api.moonshot.cn/v1")
        self.model = os.getenv("DEFAULT_MODEL", "moonshot-v1-128k")
        
        # 尝试初始化OpenAI客户端
        try:
            from openai import OpenAI
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
        except Exception as e:
            self.client = None
            print(f"OpenAI客户端初始化失败: {e}")
    
    def extract_with_kimi_cli(self, text: str, prompt: str) -> str:
        """
        使用kimi-cli的上下文进行提取
        当你在kimi-cli中运行此代码时，可以直接利用当前会话
        """
        # 这里只是一个占位符，实际使用时根据环境调整
        return ""
    
    def extract_financial_data(self, pdf_content: Dict[str, Any]) -> FinancialData:
        """
        从PDF内容中提取结构化财务数据
        
        Args:
            pdf_content: PDFParser.parse_pdf()的输出
            
        Returns:
            FinancialData对象
        """
        # 构建提示词
        prompt = self._build_extraction_prompt(pdf_content)
        
        # 调用LLM
        response = self._call_llm(prompt, pdf_content["text_content"][:100000])  # 限制文本长度
        
        # 解析响应
        data = self._parse_llm_response(response)
        
        return FinancialData(
            company_name=data.get("company_name", "Unknown"),
            report_period=data.get("report_period", ""),
            accounting_standard=data.get("accounting_standard", "Unknown"),
            currency=data.get("currency", "CNY"),
            balance_sheet=data.get("balance_sheet", {}),
            income_statement=data.get("income_statement", {}),
            cash_flow=data.get("cash_flow", {})
        )
    
    def _build_extraction_prompt(self, pdf_content: Dict[str, Any]) -> str:
        """构建提取提示词"""
        return """你是一位专业的财务分析师，擅长从企业财报中提取关键财务数据。

请仔细分析提供的财报内容，提取以下信息并以JSON格式返回：

{
    "company_name": "公司全称",
    "report_period": "报告期（如：2023年度、2023年Q3）",
    "accounting_standard": "会计准则（CAS/US GAAP/IFRS/HKFRS）",
    "currency": "货币单位（CNY/USD/HKD等）",
    
    "balance_sheet": {
        "total_assets": "总资产",
        "total_liabilities": "总负债",
        "total_equity": "所有者权益/股东权益合计",
        "current_assets": "流动资产",
        "non_current_assets": "非流动资产",
        "current_liabilities": "流动负债",
        "non_current_liabilities": "非流动负债"
    },
    
    "income_statement": {
        "revenue": "营业收入",
        "operating_cost": "营业成本",
        "gross_profit": "毛利",
        "operating_profit": "营业利润",
        "net_profit": "净利润",
        "total_profit": "利润总额"
    },
    
    "cash_flow": {
        "operating_cash_flow": "经营活动现金流量净额",
        "investing_cash_flow": "投资活动现金流量净额",
        "financing_cash_flow": "筹资活动现金流量净额",
        "net_cash_increase": "现金及现金等价物净增加额"
    }
}

注意：
1. 如果某个字段在财报中找不到，请设为null
2. 数值请保持原格式（如"1,234,567.89"或"123.45万"），不要转换
3. 识别会计准则：
   - CAS: 中国企业会计准则（常见于A股）
   - US GAAP: 美国通用会计准则（常见于美股）
   - IFRS: 国际财务报告准则（常见于港股、欧洲）
   - HKFRS: 香港财务报告准则（香港上市）

只返回JSON数据，不要有其他说明文字。
"""
    
    def _call_llm(self, prompt: str, context: str) -> str:
        """调用LLM API"""
        if not self.client:
            # 如果没有API客户端，返回模拟数据（用于测试）
            return self._mock_response()
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": f"请分析以下财报内容：\n\n{context}"}
                ],
                temperature=0.1,
                max_tokens=4000
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"API调用失败: {e}")
            return self._mock_response()
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """解析LLM返回的JSON"""
        try:
            # 尝试直接解析
            return json.loads(response)
        except json.JSONDecodeError:
            # 尝试提取JSON部分
            import re
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass
            # 返回空结构
            return {
                "company_name": "",
                "report_period": "",
                "accounting_standard": "Unknown",
                "currency": "CNY",
                "balance_sheet": {},
                "income_statement": {},
                "cash_flow": {}
            }
    
    def _mock_response(self) -> str:
        """测试用的模拟响应"""
        return json.dumps({
            "company_name": "示例公司",
            "report_period": "2023年度",
            "accounting_standard": "CAS",
            "currency": "CNY",
            "balance_sheet": {
                "total_assets": "1,000,000,000",
                "total_liabilities": "500,000,000",
                "total_equity": "500,000,000"
            },
            "income_statement": {
                "revenue": "800,000,000",
                "net_profit": "100,000,000"
            },
            "cash_flow": {
                "operating_cash_flow": "120,000,000"
            }
        }, ensure_ascii=False)
    
    def batch_extract(self, pdf_contents: List[Dict[str, Any]]) -> List[FinancialData]:
        """批量提取多个PDF的财务数据"""
        results = []
        for content in pdf_contents:
            try:
                data = self.extract_financial_data(content)
                results.append(data)
            except Exception as e:
                print(f"提取失败: {content.get('file_path', 'Unknown')} - {e}")
                # 添加空数据占位
                results.append(FinancialData(
                    company_name="提取失败",
                    report_period="",
                    accounting_standard="Unknown",
                    currency="CNY",
                    balance_sheet={},
                    income_statement={},
                    cash_flow={}
                ))
        return results


# 字段映射：不同准则下的同义词
FIELD_MAPPINGS = {
    "balance_sheet": {
        "total_assets": ["总资产", "资产总计", "资产合计", "Total Assets", "Total assets"],
        "total_liabilities": ["总负债", "负债总计", "负债合计", "Total Liabilities", "Total liabilities"],
        "total_equity": [
            "所有者权益", "股东权益", "权益合计", "Total Equity", "Total equity",
            "Total shareholders' equity", "股东权益合计", "所有者权益合计"
        ],
    },
    "income_statement": {
        "revenue": ["营业收入", "收入", "营业额", "Revenue", "Total revenue"],
        "net_profit": ["净利润", "归母净利润", "Net profit", "Net income"],
    }
}
