"""
财报智能处理 Agent - Streamlit 主应用
"""

import streamlit as st
import os
import sys
import tempfile
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd

# 添加src到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.pdf_parser import PDFParser
from src.llm_extractor import LLMExtractor, FinancialData
from src.standardizer import StandardConverter, AccountingStandard
from src.excel_generator import ExcelGenerator


# 页面配置
st.set_page_config(
    page_title="财报智能处理 Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .company-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2ca02c;
    }
    .stProgress > div > div > div > div {
        background-color: #1f77b4;
    }
</style>
""", unsafe_allow_html=True)


# 初始化session state
if 'processed_data' not in st.session_state:
    st.session_state.processed_data = []
if 'output_file' not in st.session_state:
    st.session_state.output_file = None


def save_uploaded_file(uploaded_file) -> str:
    """保存上传的文件到临时目录"""
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getvalue())
    return file_path


def process_single_report(
    file_path: str,
    target_standard: AccountingStandard,
    use_llm: bool = False,
    api_key: str = None
) -> Dict[str, Any]:
    """处理单个财报文件"""
    
    # 1. 解析PDF
    parser = PDFParser()
    pdf_content = parser.extract_key_pages(file_path)
    
    # 2. 提取财务数据
    if use_llm and api_key:
        extractor = LLMExtractor(api_key=api_key)
        financial_data = extractor.extract_financial_data({
            "file_path": file_path,
            "text_content": pdf_content["raw_content"],
            "tables": [],
            "metadata": {},
            "pages_count": 0
        })
        
        data = {
            "company_name": financial_data.company_name,
            "report_period": financial_data.report_period,
            "accounting_standard": financial_data.accounting_standard,
            "currency": financial_data.currency,
            "balance_sheet": financial_data.balance_sheet,
            "income_statement": financial_data.income_statement,
            "cash_flow": financial_data.cash_flow
        }
    else:
        # 基础提取（基于规则）
        data = {
            "company_name": pdf_content.get("company_name", "未知公司"),
            "report_period": pdf_content.get("report_period", ""),
            "accounting_standard": "Unknown",
            "currency": "CNY",
            "balance_sheet": {},
            "income_statement": {},
            "cash_flow": {}
        }
    
    # 3. 标准化
    converter = StandardConverter(target_standard=target_standard)
    standardized = converter.standardize(data)
    
    return standardized


def main():
    """主应用"""
    
    # 页面标题
    st.markdown('<div class="main-header">📊 财报智能处理 Agent</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">自动化财报阅读与对比分析工具，替代繁琐的手动数据提取工作</div>', unsafe_allow_html=True)
    
    # 侧边栏配置
    with st.sidebar:
        st.header("⚙️ 配置选项")
        
        # 会计准则选择
        st.subheader("标准化设置")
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
        
        # LLM设置
        st.subheader("智能提取设置")
        use_llm = st.checkbox("启用LLM智能提取（需要API Key）", value=False)
        
        api_key = None
        if use_llm:
            api_key = st.text_input(
                "Kimi API Key",
                type="password",
                help="从 https://platform.moonshot.cn/ 获取",
                value=os.getenv("KIMI_API_KEY", "")
            )
        
        st.divider()
        st.info("💡 **使用提示**\n\n"
                "1. 支持同时上传多份财报\n"
                "2. 系统会自动识别会计准则\n"
                "3. 启用LLM可提高提取精度\n"
                "4. 输出为标准Excel格式")
    
    # 主内容区
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📁 上传财报文件")
        
        uploaded_files = st.file_uploader(
            "选择PDF格式的财报文件（支持批量上传）",
            type=["pdf"],
            accept_multiple_files=True,
            help="支持A股、港股、美股等多市场财报"
        )
        
        if uploaded_files:
            st.info(f"已选择 {len(uploaded_files)} 个文件")
            
            # 显示文件列表
            for file in uploaded_files:
                col_file, col_size = st.columns([3, 1])
                with col_file:
                    st.write(f"📄 {file.name}")
                with col_size:
                    st.write(f"{file.size / 1024:.1f} KB")
    
    with col2:
        st.subheader("📊 处理统计")
        
        # 显示统计信息
        total_files = len(uploaded_files) if uploaded_files else 0
        processed = len(st.session_state.processed_data)
        
        st.metric("待处理文件", total_files)
        st.metric("已处理文件", processed)
        
        if st.session_state.output_file:
            st.success("✅ 处理完成！")
    
    # 处理按钮
    if uploaded_files and st.button("🚀 开始分析处理", type="primary", use_container_width=True):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        st.session_state.processed_data = []
        
        for i, uploaded_file in enumerate(uploaded_files):
            progress = (i + 1) / len(uploaded_files)
            progress_bar.progress(progress)
            status_text.text(f"正在处理: {uploaded_file.name} ({i+1}/{len(uploaded_files)})")
            
            try:
                # 保存文件
                file_path = save_uploaded_file(uploaded_file)
                
                # 处理文件
                result = process_single_report(
                    file_path,
                    target_standard,
                    use_llm=use_llm,
                    api_key=api_key
                )
                
                st.session_state.processed_data.append(result)
                
            except Exception as e:
                st.error(f"处理失败 {uploaded_file.name}: {str(e)}")
        
        progress_bar.empty()
        status_text.empty()
        
        # 生成Excel
        if st.session_state.processed_data:
            generator = ExcelGenerator(output_dir="output")
            output_path = generator.generate_comparison_excel(
                st.session_state.processed_data
            )
            st.session_state.output_file = output_path
            st.rerun()
    
    # 显示处理结果
    if st.session_state.processed_data:
        st.divider()
        st.subheader("📈 处理结果预览")
        
        # 公司概览
        cols = st.columns(len(st.session_state.processed_data))
        for i, data in enumerate(st.session_state.processed_data):
            with cols[i]:
                with st.container():
                    st.markdown('<div class="company-card">', unsafe_allow_html=True)
                    st.write(f"**{data.get('company_name', f'公司{i+1}')}**")
                    st.write(f"📅 {data.get('report_period', '')}")
                    st.write(f"📋 {data.get('original_standard', 'Unknown')} → {data.get('target_standard', '')}")
                    st.markdown('</div>', unsafe_allow_html=True)
        
        # 详细数据预览
        with st.expander("查看详细数据", expanded=False):
            for i, data in enumerate(st.session_state.processed_data):
                st.write(f"**{data.get('company_name', f'公司{i+1}')}**")
                
                tabs = st.tabs(["资产负债表", "利润表", "现金流量表"])
                
                with tabs[0]:
                    df = pd.DataFrame(
                        list(data.get('balance_sheet', {}).items()),
                        columns=['项目', '金额']
                    )
                    st.dataframe(df, use_container_width=True, hide_index=True)
                
                with tabs[1]:
                    df = pd.DataFrame(
                        list(data.get('income_statement', {}).items()),
                        columns=['项目', '金额']
                    )
                    st.dataframe(df, use_container_width=True, hide_index=True)
                
                with tabs[2]:
                    df = pd.DataFrame(
                        list(data.get('cash_flow', {}).items()),
                        columns=['项目', '金额']
                    )
                    st.dataframe(df, use_container_width=True, hide_index=True)
                
                st.divider()
        
        # 下载按钮
        if st.session_state.output_file and os.path.exists(st.session_state.output_file):
            st.divider()
            st.subheader("💾 下载结果")
            
            with open(st.session_state.output_file, "rb") as f:
                file_name = os.path.basename(st.session_state.output_file)
                st.download_button(
                    label=f"📥 下载对比分析表 ({file_name})",
                    data=f,
                    file_name=file_name,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            
            st.success(f"✅ Excel文件已生成，包含 {len(st.session_state.processed_data)} 家公司的对比数据")


if __name__ == "__main__":
    main()
