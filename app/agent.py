import json
import operator
import os
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from openai import OpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

from app.database import create_database, get_order, cancel_order
from app.rag import load_policies, search_policies

load_dotenv()
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url="https://api.groq.com/openai/v1")
MODEL = "openai/gpt-oss-120b"
SYSTEM = (
    "You are a shop support agent. Use the tools for order details and shop rules. Never invent them. "
    "If the customer asks to cancel an order, call cancel_order. "
    "Never say an order is cancelled unless the tool result says so."
)
load_policies()


def make_tool(name, description, arg, arg_type):
    return {"type": "function", "function": {
        "name": name,
        "description": description,
        "parameters": {"type": "object", "properties": {arg: {"type": arg_type}}, "required": [arg]},
    }}


tools = [
    make_tool("get_order", "Get an order's status by its order ID", "order_id", "integer"),
    make_tool("search_policies", "Search shop rules", "question", "string"),
    make_tool("cancel_order", "Request cancellation of an order", "order_id", "integer"),
]


class State(TypedDict):
    messages: Annotated[list, operator.add]


def think(state):
    messages = [{"role": "system", "content": SYSTEM}] + state["messages"]
    reply = client.chat.completions.create(model=MODEL, messages=messages, tools=tools).choices[0].message
    message = {"role": "assistant", "content": reply.content or ""}
    if reply.tool_calls:
        message["tool_calls"] = [call.model_dump() for call in reply.tool_calls]
    return {"messages": [message]}


def run_tool(name, args):
    if name == "get_order":
        row = get_order(args["order_id"])
        return str(row) if row else "Order not found"
    if name == "search_policies":
        return search_policies(args["question"])
    if name == "cancel_order":
        approved = interrupt(f"Approve cancelling order {args['order_id']}?")
        if not approved:
            return "A human rejected the cancellation."
        if cancel_order(args["order_id"]):
            return "Order cancelled."
        return "Not cancelled: the order was not found or is not Processing."
    return "Unknown tool"


def use_tools(state):
    results = []
    for call in state["messages"][-1]["tool_calls"]:
        args = json.loads(call["function"]["arguments"])
        result = run_tool(call["function"]["name"], args)
        results.append({"role": "tool", "tool_call_id": call["id"], "content": result})
    return {"messages": results}


def next_step(state):
    return "tools" if state["messages"][-1].get("tool_calls") else END


graph = StateGraph(State)
graph.add_node("think", think)
graph.add_node("tools", use_tools)
graph.add_edge(START, "think")
graph.add_conditional_edges("think", next_step)
graph.add_edge("tools", "think")
agent = graph.compile(checkpointer=InMemorySaver())


def read_result(result):
    if "__interrupt__" in result:
        return "WAITING FOR APPROVAL: " + result["__interrupt__"][0].value
    return result["messages"][-1]["content"]


def ask_agent(question, thread_id="default"):
    config = {"configurable": {"thread_id": thread_id}}
    if agent.get_state(config).next:
        return "A request is still waiting for human approval."
    return read_result(agent.invoke({"messages": [{"role": "user", "content": question}]}, config))


def approve(approved, thread_id="default"):
    config = {"configurable": {"thread_id": thread_id}}
    return read_result(agent.invoke(Command(resume=approved), config))


if __name__ == "__main__":
    create_database()
    answer = ask_agent("Please cancel my order 103.")
    print(answer)
    while answer.startswith("WAITING"):
        choice = input("Type yes or no: ").strip().lower()
        answer = approve(choice == "yes")
        print(answer)