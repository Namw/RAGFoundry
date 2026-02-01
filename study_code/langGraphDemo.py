from langgraph.graph import StateGraph, END

def search_node(state):
    return {"result": f"查找结果: {state['input']}"}

def llm_node(state):
    return {"result": f"普通对话回复: {state['input']}"}

graph = StateGraph(dict)
graph.add_node("search_node", search_node)
graph.add_node("llm_node", llm_node)

# 直接使用条件路由，从入口点开始
graph.add_conditional_edges(
    "__start__",  # 使用内置的起始点
    lambda state: "search_node" if "search" in state["input"] else "llm_node"
)

graph.add_edge("search_node", END)
graph.add_edge("llm_node", END)

app = graph.compile()

print(app.invoke({"input": "我要 search 天气"}))
print(app.invoke({"input": "你好"}))