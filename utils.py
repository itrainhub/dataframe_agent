"""
辅助模块
@File       utils.py
@Author     小明
@Date       2025/9/22 15:16
@Version    V0.0.1
"""
import dotenv
from langchain_openai import ChatOpenAI
dotenv.load_dotenv() # 加载 .env 的环境变量

# def get_model():
#     return ChatOpenAI(model='glm-4.5')


# def get_model():
#     return ChatOpenAI(model='gpt-3.5-turbo')

def get_model():
    return ChatOpenAI(model='deepseek-reasoner')
