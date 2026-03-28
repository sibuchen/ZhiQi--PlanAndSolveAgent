import re
from .prompt import EXECUTOR_REACT_PROMPT_TEMPLATE
from .tool_executor import SibuchenToolExecutor
from llm.client import SibuchenLLM

class Executor:
    def __init__(self, llm_client: SibuchenLLM, tool_executor: SibuchenToolExecutor, max_step_retries: int = 5):
        self.llm = llm_client
        self.tool_executor = tool_executor
        self.max_step_retries = max_step_retries

    # LLM输出解析器1(提取 Thought 和 Action)
    def _parse_output(self, text: str):
        # LLM的回复 -- 思考过程 + 行动指令（字符串）
        if not text:
            return None, None

        # 提取 Thought
        thought_match = re.search(r"Thought:\s*(.*?)(?=\nAction:|$)", text, re.DOTALL)
        # 提取 Action
        # 注意：Action 可能是最后一行，或者后面跟着多余内容，我们尽量匹配到第一个完整的 Action[]
        action_match = re.search(r"Action:\s*(.*?)(?=\nObservation:|\nThought:|$)", text, re.DOTALL)

        thought = thought_match.group(1).strip() if thought_match else None
        action = action_match.group(1).strip() if action_match else None
        return thought, action

    # LLM输出解析器2(解析工具调用 Name[Args])
    def _parse_action_cmd(self, action_text: str):
        # 行动指令（字符串）-- 工具名 + 参数
        if not action_text:
            return None, None

        # 预清理：去除可能存在的反引号、引号和多余空白
        action_text = action_text.strip().strip("`").strip("'").strip('"')

        # 匹配 Name[Args]
        # 允许工具名包含字母数字下划线，参数部分匹配到最后一个闭合的中括号
        match = re.match(r"(\w+)\[(.*)\]", action_text, re.DOTALL)
        if match:
            name = match.group(1).strip()
            args = match.group(2).strip()
            return name, args
        return None, None

    def execute(self, question: str, plan: list[str]) -> str:
        """
        根据计划，逐步执行并解决问题。
        """
        # history 存储已完成步骤的结果
        history_summary = ""
        
        print("🚀 【执行器】 开始执行计划...")

        for i, current_step in enumerate(plan):
            step_num = i + 1
            print(f"└─🗡 正在执行步骤 {step_num}/{len(plan)}: {current_step}")
            
            # 每一个步骤内部，都进行 ReAct 推理
            # step_history 存储当前步骤内的 reasoning trace (Thought, Action, Observation)
            step_history = []
            step_final_result = None

            for attempt in range(1, self.max_step_retries + 1):
                # 1. 填充提示词
                tools_desc = self.tool_executor.getAvailableTools()
                history_str = "\n".join(step_history) if step_history else "无推理记录"

                # 此处不区分system_prompt和user_prompt会更好
                prompt = EXECUTOR_REACT_PROMPT_TEMPLATE.format(
                    question=question,
                    plan=plan,
                    history=history_summary if history_summary else "（暂无历史记录）",
                    current_step=current_step,
                    step_index=step_num,
                    total_steps=len(plan),
                    tools=tools_desc,
                    step_history=history_str # 此处使用 step_history 来引导 LLM 在该步骤内的进度
                )

                messages = [{"role": "user", "content": prompt}]

                # 2. 调用 LLM
                response = self.llm.think(messages=messages) or ""
                
                # 美化输出，清理 LLM 输出中可能存在的尾部奇怪标点 (如 "。")
                response = response.strip().rstrip("。")

                # 截断多余的 Thought-Action 对
                match = re.search(r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)', response, re.DOTALL)
                if match:
                    truncated = match.group(1).strip()
                    if truncated != response.strip():
                        response = truncated
                        print("⚠️ 已截断多余的 Thought-Action 对")

                # 将当前步骤内的一次完整推理（Thought + Action）存下
                step_history.append(response)

                # 3. 解析LLM的输出
                thought, action = self._parse_output(response)
                if thought:
                    # 去掉末尾的冗余标点符号
                    thought = thought.rstrip("。").strip()
                    print(f"    🤔 【Thought】: {thought}")

                if not action:
                    print("    ❌ 【错误】: 未能解析到有效动作")
                    step_history.append("Observation: 错误：未解析到 Action，请按照 `Thought-Action` 格式输出。")
                    continue

                # 4. 执行 Action
                #   Finish型：任务成功结束
                if action.startswith("Finish"):
                    match_finish = re.match(r"Finish\s*\[(.*)\]", action, re.DOTALL)
                    if match_finish:
                        step_final_result = match_finish.group(1)
                        print(f"    🎯 【Finish】: {step_final_result}\n")
                        break
                    else:
                        print("    ❌ 【格式错误】: Finish 语法无效")
                        step_history.append("Observation: 错误：Finish 格式错误，请使用 `Finish[答案]`。")
                        continue

                #   工具调用型
                tool_name, tool_args = self._parse_action_cmd(action)
                if not tool_name or not tool_args:
                    print(f"    ❌ 【无法解析指令】: {action}")
                    step_history.append(f"Observation: 错误：无法解析指令 {action}。")
                    continue

                print(f"    🎬 【Action】: {tool_name}[{tool_args}]")
                #       调用真实工具
                tool_func = self.tool_executor.getTool(tool_name)
                if not tool_func:
                    print(f"    ❌ 【工具不存在】: {tool_name}")
                    observation = f"错误：未找到名为 {tool_name} 的工具。"
                else:
                    print(f"      └─⚙️ 正在调用外部工具: {tool_func}, 参数: {tool_args}")
                    try:
                        observation = tool_func(tool_args)
                    except Exception as e:
                        observation = f"工具执行出错: {str(e)}"
                
                print(f"    👀 【Observation】: {observation}\n")
                step_history.append(f"Observation: {observation}")

            if step_final_result is None:
                print("    ❌ 【步数耗尽】")
                step_final_result = "该步骤已达最大重试次数，未得出结论。"
            
            # 更新总体计划的历史摘要
            history_summary += f"步骤{step_num}:{current_step}\n结果:{step_final_result}\n\n"

        # 最终答案通常是最后一步的结果
        return step_final_result