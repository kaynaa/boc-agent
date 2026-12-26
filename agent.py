"""Ask a question:  python agent.py "What did the Bank expect for inflation in October?" """
import os
import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from tools import TOOLS

RULES = SystemMessage(
    "You answer questions about the Canadian economy using only your tools. "
    "Use search_reports for what the Bank said or expected, and get_data for what happened. "
    "Use both when a question compares them. After each claim from a report, cite it like "
    "[mpr-2026-10-28, PDF p. 5]. If the tools do not contain the answer, say so."
)


def build_agent(model):
    """Connect the model and the tools in a loop."""
    model_with_tools = model.bind_tools(TOOLS)

    def call_model(state: MessagesState):
        return {"messages": [model_with_tools.invoke([RULES] + state["messages"])]}

    graph = StateGraph(MessagesState)
    graph.add_node("model", call_model)
    graph.add_node("tools", ToolNode(TOOLS))
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", tools_condition)
    graph.add_edge("tools", "model")

    return graph.compile()


if __name__ == "__main__":
    load_dotenv()
    if len(sys.argv) < 2:
        sys.exit('Add a question, like: python agent.py "Why did the Bank change its rate?"')
    model = init_chat_model(os.environ["MODEL"], timeout=60, max_retries=2)
    agent = build_agent(model)
    result = agent.invoke(
        {"messages": [("user", " ".join(sys.argv[1:]))]}, {"recursion_limit": 12}
    )
    for message in result["messages"]:
        for call in getattr(message, "tool_calls", []):
            print("tool:", call["name"], call["args"])
    print("\n" + result["messages"][-1].text)
