import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

class SibuchenSettings:
    # LLM 配置
    LLM_BASE_URL = os.getenv('LLM_BASE_URL')
    LLM_MODEL_ID = os.getenv('LLM_MODEL_ID')
    LLM_API_KEY = os.getenv('LLM_API_KEY')
    LLM_TIMEOUT = int(os.getenv('LLM_TIMEOUT',"60"))

    # 工具 配置
    # 第一步：从 .env 文件把钥匙取出来，放到代码变量里（为了让你自己能用到，或者做判断）
    TAVILY_API_KEY = os.getenv('TAVILY_API_KEY')

    # 设置给 Tavily 使用的环境变量
    # 第二步：如果取出来了，赶紧把它塞进系统环境变量里（因为 Tavily 库只认这里！ 真是一个固执的老板！） [笑死了 这个是Qwen3.5-Plus的回答]
    if TAVILY_API_KEY:
        os.environ['TAVILY_API_KEY'] = TAVILY_API_KEY

    @classmethod
    def validate(cls):
        # 配置检查
        if not cls.LLM_BASE_URL:
            raise ValueError("LLM_BASE_URL is not set,please check your .env file")
        if not cls.LLM_MODEL_ID:
            raise ValueError("LLM_MODEL_ID is not set,please check your .env file")
        if not cls.LLM_API_KEY:
            raise ValueError("LLM_API_KEY is not set,please check your .env file")
        if not cls.TAVILY_API_KEY:
            raise ValueError("TAVILY_API_KEY is not set,please check your .env file")
        print("Configuration loaded successfully")

# 实例化配置对象
settings = SibuchenSettings()
