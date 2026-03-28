import ast
from .prompt import PLANNER_PROMPT_TEMPLATE
from llm.client import SibuchenLLM

class Planner:
    def __init__(self, llm_client: SibuchenLLM):
        self.llm = llm_client

    # 优化LLM输出，采用括号计数法，提取第一个闭合的列表 [...]，以应对 LLM 输出尾部多余字符的问题
    def extract_balanced_list(self, text):
        stack = []
        start = -1
        for i, char in enumerate(text):
            if char == '[':
                if not stack:
                    start = i
                stack.append('[')
            elif char == ']':
                if stack:
                    stack.pop()
                    if not stack:
                        return text[start:i + 1]
        return None

    def plan(self, question:str) -> list[str]:
        """
        依据用户问题生成一个执行计划。
        """

        # 1. 填充提示词
        prompt = PLANNER_PROMPT_TEMPLATE.format(question=question)

        # 为了调用LLM（生成计划），我们先构建一个简单的消息列表
        messages = [{"role":"user", "content":prompt}]

        print("📋 【规划器】 正在拆解任务...")

        # 2. 调用LLM（使用流式输出来获取完整的计划）
        response_text = self.llm.think(messages=messages) or ""
        print(f"   计划已生成:\n{response_text}")

        # 3. 解析LLM输出的列表字符串
        try:
            # 3.1. 找到```python和```之间的内容
            if "```python" in response_text:
                content = response_text.split("```python")[1].split("```")[0].strip()
            else:
                content = response_text

            # 优化LLM输出
            content_list_str = self.extract_balanced_list(content)
            if content_list_str:
                content = content_list_str

            # 3.2. 使用ast.literal_eval来安全地执行字符串，将其转换为Python列表
            plan_list = ast.literal_eval(content)

            if isinstance(plan_list, list):
                print(f"📋 【规划器】 计划生成成功，共 {len(plan_list)} 个步骤")
                return plan_list
            else:
                raise ValueError("🚨 模型返回的不是列表格式")

        except (ValueError, SyntaxError, IndexError)as e:
            print(f"❌ 解析计划时出错：{e}")
            print(f"原始响应：{response_text}")
            return []
        except Exception as e:
            print(f"❌ 解析计划时发生未知错误: {e}")
            return []
