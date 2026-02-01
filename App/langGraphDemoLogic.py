from langgraph.graph import StateGraph, END
from typing import Dict

# ----------- 节点函数 -----------

def step_solver(state: Dict) -> Dict:
    steps = state.get("steps", [])
    current = state.get("current_step", 0)
    results = state.get("results", [])

    if current < len(steps):
        # 处理当前步骤
        result = f"解第 {current + 1} 步: {steps[current]}"
        results.append(result)
        # 更新状态
        state["current_step"] = current + 1
        state["results"] = results
    return state

# ----------- 创建 Graph -----------

graph = StateGraph(dict)

# 添加节点
graph.add_node("step_solver", step_solver)

# 条件判断函数，决定下一步去哪里
def step_condition(state: Dict):
    if state.get("current_step", 0) < len(state.get("steps", [])):
        return "loop"
    else:
        return "done"

# 添加条件边，实现循环
graph.add_conditional_edges(
    "step_solver",
    step_condition,
    {
        "loop": "step_solver",  # 回到自己
        "done": END             # 完成，结束 Graph
    }
)

# 设置入口
graph.set_entry_point("step_solver")
app = graph.compile()

# ----------- 测试 -----------

initial_state = {
    "steps": ["化简方程", "移项", "解未知数"],
    "current_step": 0,
    "results": []
}

final_state = app.invoke(initial_state)

print("分步解题结果：")
for r in final_state["results"]:
    print(r)