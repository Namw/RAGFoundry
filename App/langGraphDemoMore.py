from langgraph.graph import StateGraph, END
from typing import Dict

# ----------- Node 定义 -----------

def understand_node(state: Dict) -> Dict:
    """模拟理解用户问题"""
    question = state["question"]
    # 简单模拟：提取关键词
    keywords = question.replace("?", "").split()
    state["keywords"] = keywords
    print(f"[理解] 提取关键词: {keywords}")
    return state


def retrieve_node(state: Dict) -> Dict:
    """模拟检索过程"""
    keywords = state.get("keywords", [])
    # 假装从知识库里检索，返回 top-k 文档
    docs = [f"文档片段_{k}" for k in keywords]
    state["docs"] = docs
    print(f"[检索] 找到文档: {docs}")
    return state


def answer_node(state: Dict) -> Dict:
    """模拟回答生成"""
    question = state["question"]
    docs = state.get("docs", [])
    # 简单拼接回答
    answer = f"基于文档 {docs}，我认为 {question} 的答案是 XXX。"
    state["answer"] = answer
    print(f"[回答] {answer}")
    return state


# ----------- Graph 构建 -----------

graph = StateGraph(dict)

graph.add_node("understand", understand_node)
graph.add_node("retrieve", retrieve_node)
graph.add_node("answer", answer_node)

# 串联：理解 → 检索 → 回答 → END
graph.set_entry_point("understand")
graph.add_edge("understand", "retrieve")
graph.add_edge("retrieve", "answer")
graph.add_edge("answer", END)

app = graph.compile()

# ----------- 测试 -----------

initial_state = {
    "question": "量子计算对人工智能有什么影响?"
}

final_state = app.invoke(initial_state)

print("\n最终回答：", final_state["answer"])