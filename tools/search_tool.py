import os
from tavily import TavilyClient

def search_web(query: str) -> str:
    """
    使用Tavily Search API进行网页搜索。
    """
    # 从环境变量中读取API密钥
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return "错误：未配置TAVILY_API_KEY。"

    # 初始化Tavily客户端
    tavily = TavilyClient(api_key=api_key)

    try:
        # 调用API，include_answe=True会返回一个综合性的回答
        response = tavily.search(query=query,search_depth="basic",include_answer=True)

        # response['answer']是一个基于所有搜索结果的总结性回答
        if response.get("answer"):
            ans = response['answer']
            return ans[:2000] if len(ans) > 2000 else ans

        # 如果没有综合性回答，则格式化原始结果
        formatted_results = []
        for result in response.get("results",[]):
            formatted_results.append(f"- {result['title']}: {result['content']}")

        if not formatted_results:
            return "抱歉，没有找到相关的旅游景点推荐。"

        res_str = "根据搜索，为您找到以下信息:\n" + "\n".join(formatted_results)
        return res_str[:2000] if len(res_str) > 2000 else res_str

    except Exception as e:
        return f"错误:执行Tavily搜索时出现问题 - {e}"

