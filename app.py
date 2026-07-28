import streamlit as st
from openai import OpenAI
import os
from docx import Document
import io

# ===========================
# DeepSeek API配置
# ===========================
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)
# ===========================
# 页面设置
# ===========================
st.title("📋 项目管理AI助手")
st.write("支持项目周报生成、风险分析、企业知识辅助")

# ===========================
# 企业知识库读取
# ===========================
def load_knowledge():
    folder = "knowledge"
    knowledge = ""
    if os.path.exists(folder):
        for file in os.listdir(folder):
            path = os.path.join(folder, file)
            if path.endswith(".txt"):
                with open(path, "r", encoding="utf-8") as f:
                    knowledge += "\n" + f.read()
    return knowledge

knowledge = load_knowledge()

# ===========================
# 项目信息输入
# ===========================
project = st.text_input("项目名称")
leader = st.text_input("项目负责人")
finished = st.text_area("本周完成情况")
problem = st.text_area("存在问题")
plan = st.text_area("下周计划")

# ===========================
# 工具函数：将文本转换为 Word 字节流
# ===========================
def text_to_docx(text, title="文档"):
    """将纯文本按段落拆分，生成一个简单的 Word 文档"""
    doc = Document()
    doc.add_heading(title, level=1)
    # 按行拆分，忽略空行，每行作为一个段落
    for line in text.split('\n'):
        line = line.strip()
        if line:
            doc.add_paragraph(line)
    # 保存到内存中的字节流
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

# ===========================
# AI生成项目周报
# ===========================
def generate_report():
    prompt = f"""
你是一名药企某部门项目经理。
请根据以下信息生成项目周报。
企业背景资料：
{knowledge}
项目名称：
{project}
负责人：
{leader}
本周完成：
{finished}
存在问题：
{problem}
下周计划：
{plan}
请按照以下结构输出：
【项目基本信息】

【本周完成情况】

【项目进展分析】

【存在问题与风险】

【风险等级】

【改进措施】

【下周计划】

【需要协调事项】

【领导汇报摘要】
要求：
1.语言正式
2.符合制药企业制造项目管理风格
3.突出项目进度、风险、改善措施
4.适合作为部门周报提交
"""
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# ===========================
# AI风险分析
# ===========================
def risk_analysis():
    prompt = f"""
你是一名药企项目风险管理专家。
请分析以下项目风险。
项目：
{project}
当前问题：
{problem}
请输出：
1.风险等级
2.风险类型
3.可能影响
4.原因分析
5.改进措施
6.负责人行动建议
要求：
符合制造企业项目管理语言。
"""
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# ===========================
# 功能按钮
# ===========================
col1, col2 = st.columns(2)

# -------- 生成周报 --------
with col1:
    if st.button("🚀生成项目周报"):
        with st.spinner("AI正在生成周报..."):
            result = generate_report()
            st.session_state.report = result
        st.success("周报生成完成")

# -------- 风险分析 --------
with col2:
    if st.button("⚠️项目风险分析"):
        with st.spinner("AI正在分析风险..."):
            risk = risk_analysis()
            st.session_state.risk = risk
        st.success("风险分析完成")

# ===========================
# 展示周报结果（含 Word 下载）
# ===========================
if "report" in st.session_state:
    st.divider()
    st.subheader("📄项目周报结果")
    st.markdown(st.session_state.report)

    # 生成 Word 文件并添加下载按钮
    docx_data = text_to_docx(st.session_state.report, "项目周报")
    st.download_button(
        label="⬇️ 下载周报（Word）",
        data=docx_data,
        file_name="项目周报.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

# ===========================
# 展示风险结果（含 Word 下载）
# ===========================
if "risk" in st.session_state:
    st.divider()
    st.subheader("⚠️项目风险分析结果")
    st.warning(st.session_state.risk)

    docx_data = text_to_docx(st.session_state.risk, "风险分析报告")
    st.download_button(
        label="⬇️ 下载风险分析（Word）",
        data=docx_data,
        file_name="风险分析.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )