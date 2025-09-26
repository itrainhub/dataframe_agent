"""
自助式数据分析智能体
根据问题预设几种回答信息: 普通的文字回答/表格数据的回答/可视化图表数据的回答
@File       demo05_自助式数据分析智能体.py
@Author     小明
@Date       2025/9/26 14:03
@Version    V0.0.1
"""
import json
import openpyxl
import streamlit as st
import pandas as pd
from langchain_experimental.agents import create_pandas_dataframe_agent
from utils import get_model

# 提示词文本前缀，约定几种输出数据的格式
PROMPT_PREFIX = """你是一位数据分析助手，你的回应内容取决于用户的请求内容，请按照下面的步骤处理用户请求：

1. 思考阶段 (Thought) ：先分析用户请求类型（文字回答/表格/图表），并验证数据类型是否匹配。
2. 行动阶段 (Action) ：根据分析结果选择以下严格对应的格式。
   - 纯文字回答: 
     {"answer": "不超过50个字符的明确答案"}

   - 表格数据：  
     {"table":{"columns":["列名1", "列名2", ...], "data":[["第一行值1", "值2", ...], ["第二行值1", "值2", ...]]}}

   - 柱状图 
     {"bar":{"columns": ["A", "B", "C", ...], "data":[35, 42, 29, ...]}}

   - 折线图 	
     {"line":{"columns": ["A", "B", "C", ...], "data": [35, 42, 29, ...]}}

3. 格式校验要求
   - 字符串值必须使用英文双引号
   - 数值类型不得添加引号
   - 确保数组闭合无遗漏

4. 关于多种不同格式的数据
   - 如果需要返回生成多种不同格式的数据，将它们合并，如：
     {"answer":"不超过50个字符的明确答案", "bar":{"columns": ["A", "B", "C", ...], "data":[35, 42, 29, ...]}}

   错误案例：{'columns':['Product', 'Sales'], data:[[A001, 200]]}  
   正确案例：{"columns":["product", "sales"], "data":[["A001", 200]]}

注意：除生成的数据本身外，响应输出不要有任何其它无关文本，响应数据的"output"中不要有换行符、制表符以及其他格式符号。

当前用户请求内容："""


def qa_agent(dataframe, _question):
    agent = create_pandas_dataframe_agent(
        llm=get_model(),
        df=dataframe,
        verbose=True, # 明细
        max_iterations=8, # 最大迭代次数
        allow_dangerous_code=True, # 允许执行危险代码
        agent_executor_kwargs={
            'handle_parsing_errors': True, # 出错后交回llm处理解决错误问题
        }
    )
    result = agent.invoke({'input': PROMPT_PREFIX + _question})
    return result['output']

st.title('自助式数据分析智能体')
file_type_option = st.radio('文件类型', options=['CSV', 'EXCEL'], horizontal=True)
file_type = 'csv' if file_type_option == 'CSV' else 'xlsx'
file = st.file_uploader('选择文件', type=file_type)
# 当选择了文件后，如果选择的是 csv 文件，则调用 pd.read_csv() 读取文件数据，
# 如果选择的是 excel 文件，则调用 pd.read_excel() 读取文件数据
if file:
    if file_type == 'csv':
        df = pd.read_csv(file)
    else:
        wb = openpyxl.load_workbook(file)
        sheet_option = st.radio('工作表', options=wb.sheetnames, horizontal=True)
        df = pd.read_excel(file, sheet_name=sheet_option)
    with st.expander('原始数据'):
        st.dataframe(df)
question = st.text_area('提问', placeholder='请输入问题')
btn = st.button('发送')

# 选择文件后，输入提问问题，点击发送按钮，交给大语言模型处理
if file and question and btn:
    with st.spinner('思考中...'):
        answer = qa_agent(df, question)
        st.text(answer)
    # 大语言模板有处理结果返回后，继续根据返回数据字典中的key进行处理
    dict_data = json.loads(answer)
    if 'answer' in dict_data: # 文字回答
        st.text(f'回答: {dict_data["answer"]}')
    if 'table' in dict_data: # 表格
        df = pd.DataFrame(data=dict_data['table']['data'], columns=dict_data['table']['columns'])
        st.dataframe(df)
    if 'bar' in dict_data: # 柱状图
        df = pd.DataFrame({
            'x': dict_data['bar']['columns'],
            'y': dict_data['bar']['data'],
        })
        st.bar_chart(df)
    if 'line' in dict_data: # 折线图
        df = pd.DataFrame({
            'x': dict_data['line']['columns'],
            'y': dict_data['line']['data'],
        })
        st.line_chart(df)
