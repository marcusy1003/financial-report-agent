"""
财报智能处理 Agent - Streamlit 主应用
"""

import streamlit as st
import os
import sys
import tempfile
from datetime import datetime
from typing import List, Dict, Any
import traceback

# 页面配置（必须在最前面）
st.set_page_config(
    page_title="财报智能处理 Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 错误处理包装器
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pandas as pd
    from src.pdf_parser import PDFParser
    from src.llm_extractor import LLMExtractor, FinancialData
    from src.standardizer import StandardConverter, AccountingStandard
    from src.excel_generator import ExcelGenerator
    MODULES_LOADED = True
    ERROR_MSG = ""
except Exception as e:
    MODULES_LOADED = False
    ERROR_MSG = f"模块加载失败: {str(e)}\n{traceback.format_exc()}"

# 自定义CSS
st.markdown("""
<style>
    .main-header { font-size: 2.5rem; font-weight: bold; color: #1f77b4; margin-bottom: 1rem; }
    .sub-header { font-size: 1.2rem; color: #666; margin-bottom: 2rem; }
    .company-card { background-color: #f0f2f6; padding: 1rem; border-radius: 0.5rem; margin: 0.5rem 0; }
</style>
""", unsafe_allow_html=True)

# 初始化session state
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = []
if 'output_file' not in st.session_state:
    st.session_state.output_file = None
if 'error_log' not in st.session_state:
    st.session_state.error_log = []


def log_error(msg: str):
    """记录错误"""
    st.session_state.error_log.append(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def save_uploaded_file(uploaded_file) -> str:
    """保存上传的文件到临时目录"""
    try:
        temp_dir = tempfile.mkdtemp()
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getvalue())
        return file_path
    except Exception as e:
        log_error(f"保存文件失败: {e}")
        raise


def safe_extract_text(parser, file_path: str) -> Dict[str, Any]:
    """安全提取PDF文本，带错误处理"""
    try:
        return parser.extract_key_pages(file_path)
    except Exception as e:
        log_error(f"PDF解析失败: {e}")
        # 返回空结构
        return {
            "company_name": "解析失败",
            "report_period": "",
            "balance_sheet": [],
            "income_statement": [],
            "cash_flow_statement": [],
            "raw_content": ""
        }


def process_single_report(
    file_path: str,
    target_standard: Any,
    use_llm: bool = False,
    api_key: str = None
) -> Dict[str, Any]:
    """处理单个财报文件"""
    
    log_error(f"开始处理: {os.path.basename(file_path)}")
    
    # 1. 解析PDF（带错误处理）
    parser = PDFParser()
    pdf_content = safe_extract_text(parser, file_path)
    log_error(f"PDF解析完成: {pdf_content.get('company_name', 'Unknown')}")
    
    # 2. 提取财务数据
    data = {
        "company_name": pdf_content.get("company_name", "未知公司") or "未知公司",
        "report_period": pdf_content.get("report_period", "") or "",
        "accounting_standard": "Unknown",
        "currency": "CNY",
        "balance_sheet": {},
        "income_statement": {},
        "cash_flow": {}
    }
    
    if use_llm and api_key:
        try:
            extractor = LLMExtractor(api_key=api_key)
            financial_data = extractor.extract_financial_data({
                "file_path": file_path,
                "text_content": pdf_content.get("raw_content", "")[:50000],  # 限制长度
                "tables": [],
                "metadata": {},
                "pages_count": 0
            })
            
            data["company_name"] = financial_data.company_name or data["company_name"]
            data["report_period"] = financial_data.report_period or data["report_period"]
            data["accounting_standard"] = financial_data.accounting_standard or "Unknown"
            data["currency"] = financial_data.currency or "CNY"
            data["balance_sheet"] = financial_data.balance_sheet or {}
            data["income_statement"] = financial_data.income_statement or {}
            data["cash_flow"] = financial_data.cash_flow or {}
            log_error("LLM提取完成")
        except Exception as e:
            log_error(f"LLM提取失败: {e}")
    
    # 3. 标准化（带错误处理）
    try:
        converter = StandardConverter(target_standard=target_standard)
        standardized = converter.standardize(data)
        log_error("标准化完成")
        return standardized
    except Exception as e:
        log_error(f"标准化失败: {e}")
        # 返回未标准化的数据
        return {
            "company_name": data["company_name"],
            "report_period": data["report_period"],
            "original_standard": data["accounting_standard"],
            "target_standard": str(target_standard),
            "currency": data["currency"],
            "balance_sheet": data["balance_sheet"],
            "income_statement": data["income_statement"],
            "cash_flow": data["cash_flow"],
            "conversion_notes": [f"标准化失败: {e}"]
        }


def main():
    """主应用"""
    
    # 检查模块加载
    if not MODULES_LOADED:
        st.error("⚠️ 应用初始化失败")
        st.code(ERROR_MSG, language="python")
        return
    
    # 页面标题
    st.markdown('<div class="main-header">📊 财报智能处理 Agent</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">自动化财报阅读与对比分析工具</div>', unsafe_allow_html=True)
    
    # 显示错误日志（调试用）
    if st.session_state.error_log:
        with st.expander("🐛 调试日志（开发用）", expanded=False):
            for log in st.session_state.error_log[-20:]:  # 显示最近20条
                st.text(log)
            if st.button("清除日志"):
                st.session_state.error_log = []
                st.rerun()
    
    # 侧边栏配置
    with st.sidebar:
        st.header("⚙️ 配置选项")
        
        st.subheader("标准化设置")
        try:
            target_standard = st.selectbox(
                "目标会计准则",
                options=[
                    ("CAS - 中国企业会计准则", AccountingStandard.CAS),
                    ("IFRS - 国际财务报告准则", AccountingStandard.IFRS),
                    ("US GAAP - 美国通用会计准则", AccountingStandard.US_GAAP),
                    ("HKFRS - 香港财务报告准则", AccountingStandard.HKFRS)
                ],
                format_func=lambda x: x[0]
            )[1]
        except Exception as e:
            st.error(f"配置加载失败: {e}")
            target_standard = AccountingStandard.CAS
        
        st.subheader("智能提取设置")
        use_llm = st.checkbox("启用LLM智能提取", value=False)
        
        api_key = None
        if use_llm:
            api_key = st.text_input(
                "Kimi API Key",
                type="password",
                value=os.getenv("KIMI_API_KEY", "")
            )
    
    # 主内容区
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📁 上传财报文件")
        
        uploaded_files = st.file_uploader(
            "选择PDF格式的财报文件（支持批量上传）",
            type=["pdf"],
            accept_multiple_files=True
        )
        
        if uploaded_files:
            st.info(f"已选择 {len(uploaded_files)} 个文件")
            for file in uploaded_files:
                st.write(f"📄 {file.name} ({file.size / 1024:.1f} KB)")
    
    with col2:
        st.subheader("📊 处理统计")
        total_files = len(uploaded_files) if uploaded_files else 0
        processed = len(st.session_state.processed_data)
        st.metric("待处理文件", total_files)
        st.metric("已处理文件", processed)
    
    # 处理按钮
    if uploaded_files and st.button("🚀 开始分析处理", type="primary", use_container_width=True):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        st.session_state.processed_data = []
        st.session_state.output_file = None
        
        for i, uploaded_file in enumerate(uploaded_files):
            progress = (i + 1) / len(uploaded_files)
            progress_bar.progress(progress)
            status_text.text(f"正在处理: {uploaded_file.name}")
            
            try:
                file_path = save_uploaded_file(uploaded_file)
                result = process_single_report(
                    file_path,
                    target_standard,
                    use_llm=use_llm,
                    api_key=api_key
                )
                st.session_state.processed_data.append(result)
                
            except Exception as e:
                error_msg = f"处理失败 {uploaded_file.name}: {str(e)}"
                log_error(error_msg)
                log_error(traceback.format_exc())
                st.error(error_msg)
                # 继续处理下一个文件，不中断
                st.session_state.processed_data.append({
                    "company_name": f"{uploaded_file.name} (处理失败)",
                    "report_period": "",
                    "original_standard": "Error",
                    "target_standard": str(target_standard),
                    "currency": "",
                    "balance_sheet": {},
                    "income_statement": {},
                    "cash_flow": {},
                    "conversion_notes": [str(e)]
                })
        
        progress_bar.empty()
        status_text.empty()
        
        # 生成Excel
        if st.session_state.processed_data:
            try:
                generator = ExcelGenerator(output_dir="output")
                output_path = generator.generate_comparison_excel(
                    st.session_state.processed_data
                )
                st.session_state.output_file = output_path
                st.success("✅ 处理完成！")
            except Exception as e:
                log_error(f"生成Excel失败: {e}")
                log_error(traceback.format_exc())
                st.error(f"生成Excel失败: {e}")
    
    # 显示处理结果
    if st.session_state.processed_data:
        st.divider()
        st.subheader("📈 处理结果预览")
        
        for i, data in enumerate(st.session_state.processed_data):
            with st.container():
                st.markdown(f"**{data.get('company_name', f'公司{i+1}')}**")
                cols = st.columns(3)
                with cols[0]:
                    st.write(f"📅 {data.get('report_period', 'N/A')}")
                with cols[1]:
                    st.write(f"📋 {data.get('original_standard', 'Unknown')}")
                with cols[2]:
                    st.write(f"💱 {data.get('currency', 'N/A')}")
        
        # 下载按钮
        if st.session_state.output_file and os.path.exists(st.session_state.output_file):
            try:
                with open(st.session_state.output_file, "rb") as f:
                    st.download_button(
                        label="📥 下载对比分析表",
                        data=f,
                        file_name=os.path.basename(st.session_state.output_file),
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
            except Exception as e:
                st.error(f"读取文件失败: {e}")


if __name__ == "__main__":
    main()
