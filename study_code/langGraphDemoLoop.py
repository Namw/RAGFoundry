from langgraph.graph import StateGraph, END

def worker(state):
    count = state.get("count", 0) + 1
    if count >= 3:
        return {"count": count, "output": "任务完成", "completed": True}
    return {"count": count, "output": f"第 {count} 次尝试", "completed": False}

graph = StateGraph(dict)
graph.add_node("worker", worker)

# 使用明确的条件判断
graph.add_conditional_edges(
    "worker",
    lambda state: END if state.get("completed", False) else "worker"
)

graph.set_entry_point("worker")
app = graph.compile()

result = app.invoke({})
print(result)