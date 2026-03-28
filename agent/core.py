from typing import Callable
from .planner import Planner
from .executor import Executor
from .tool_executor import SibuchenToolExecutor
from llm.client import SibuchenLLM

class ZhiQi:
    # 初始化智能体
    def __init__(self, llm_client: SibuchenLLM, max_step_retries: int = 5):
        self.llm = llm_client
        # 实例化工具执行器
        self.tool_executor = SibuchenToolExecutor()
        
        self.planner = Planner(self.llm)
        # 将工具执行器传递给执行器
        self.executor = Executor(self.llm, self.tool_executor, max_step_retries)

    # 向智能体注册工具
    def register_tool(self, name: str, description: str, func: Callable):
        self.tool_executor.registerTool(name, description, func)

    # 运行智能体的完整流程：先规划，后执行。
    def run(self, question: str):
        print(f"\n--- 开始处理问题 ---\n问题: {question}")

        # 1. 调用规划器生成计划
        plan = self.planner.plan(question)

        # 检查计划是否成功生成
        if not plan:
            print("\n--- 任务终止 --- \n无法生成有效的行动计划。")
            return

        # 2. 调用执行器执行计划（执行器内部会针对每个步骤进行 ReAct/工具调用）
        final_answer = self.executor.execute(question, plan)

        print(f"\n--- 任务完成 ---\n最终答案: {final_answer}")
        return final_answer