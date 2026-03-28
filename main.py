import os
from agent.factory import creat_zhiqi
from tools import search_web, get_weather

def main():
    """
    ZhiQi (执棋) AIAgent
    ZhiQi融合了 Plan-and-Solve (规划与执行) 范式与 ReAct (推理与行动) 能力。
    1. 规划器 (Planner): 将复杂任务拆解为可执行的计划步骤。
    2. 执行器 (Executor): 对计划中的每一个步骤，利用 ReAct 范式调用工具并得出结论。
    """
    
    print("--------------------------------------------------")
    print("      🚀 欢迎体验 ZhiQi (执棋)  AIAgent 🚀")
    print("         (Plan-and-Solve + ReAct 架构)")
    print("--------------------------------------------------")

    # 1. 定义智能体可以使用的工具
    # 工具列表，包含名称、描述和对应的函数
    tools_list = [
        {
            "name": "Search",
            "desc": "搜索工具，用于获取实时的外部信息、新闻、百科等内容。参数可以是任何搜索查询词。",
            "func": search_web
        },
        {
            "name": "Weather",
            "desc": "天气工具，用于查询指定城市的实时天气预报。参数必须是城市名称（如：北京）。",
            "func": get_weather
        }
    ]

    # 2. 使用工厂函数创建智能体
    # max_step_retries 定义了在同一个计划步骤中，ReAct 推理允许的最大尝试次数（防止死循环）
    try:
        agent = creat_zhiqi(tools=tools_list, max_step_retries=5)
    except Exception as e:
        print(f"🚨 初始化智能体失败: {e}")
        return

    # 3. 运行智能体
    # 示例复杂问题，需要先查询天气，然后再查询旅游景点等。
    question = "明天我和父母要从广州出发去邵阳游玩，一共是2天1夜，有什么推荐的景点"
    
    print(f"\n💡 用户提问: {question}")
    
    # 启动处理流程
    final_answer = agent.run(question)
    
    print("\n==================================================")
    print("✨ 处理完成，建议如下:")
    print(final_answer)
    print("==================================================")

if __name__ == "__main__":
    main()
