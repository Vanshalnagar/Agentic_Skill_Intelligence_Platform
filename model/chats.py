import operator
from typing import Annotated, List, TypedDict, Literal
from datetime import datetime
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from pymongo import MongoClient
from serpapi import GoogleSearch
import os

MONGO_URI = os.getenv("MONGO_URI")
SERPAPI_KEY = os.getenv("SERPAPI_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = MongoClient(MONGO_URI)
db = client["audemo2"]

career_col = db["careeranalysis"]
chat_state_col = db["chat_state"]

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]
    user_id: str
    domain: str
    next_action: str

def get_career_analysis(user_id: str):
    return career_col.find_one({"userId": user_id})

def save_chat_state(user_id: str, domain: str, history, last_node: str):
    chat_state_col.update_one(
        {"user_id": user_id},
        {"$set": {
            "domain": domain,
            "chat_history": history,
            "last_node": last_node,
            "updated_at": datetime.utcnow()
        }},
        upsert=True
    )

def get_chat_state(user_id: str):
    return chat_state_col.find_one({"user_id": user_id})

@tool
def progress_tracker(user_id: str) -> str:
    data = get_career_analysis(user_id)
    if not data:
        return "❌ Career analysis not found."

    gap = data.get("gap_percentage", 0)
    readiness = 100 - gap

    return f"""
📊 CAREER PROGRESS
━━━━━━━━━━━━━━━━━━
🎯 Goal: {data['career_goal']}
📈 Readiness: {readiness:.1f}%
🔴 Gap: {gap:.1f}%

✔ Current Skills:
{", ".join(data.get("current_skills", []))}

🧠 Required Skills:
{", ".join(data.get("required_skills", []))}
""".strip()

@tool
def skill_gap_analyzer(user_id: str) -> str:
    data = get_career_analysis(user_id)
    if not data:
        return "❌ Career analysis not found."

    gaps = data.get("skill_gap", [])

    output = f"""
🚨 SKILL BOTTLENECKS
━━━━━━━━━━━━━━━━━━
🎯 Career Goal: {data['career_goal']}

Top Gaps:
"""
    for i, g in enumerate(gaps[:3], 1):
        output += f"""
{i}. {g['skill_name']}
   Importance: {g['importance'].upper()}
"""

    return output.strip()

@tool
def domain_resource_finder(user_id: str, skill: str) -> str:
    data = get_career_analysis(user_id)
    if not data:
        return "❌ Career analysis not found."

    for gap in data.get("skill_gap", []):
        if skill.lower() in gap["skill_name"].lower():
            output = f"""
📚 CURATED RESOURCES: {gap['skill_name'].upper()}
━━━━━━━━━━━━━━━━━━
Importance: {gap['importance'].upper()}
"""
            for r in gap.get("resources", []):
                output += f"""
- {r['type'].upper()}: {r['title']}
  Level: {r.get('difficulty','N/A')}
  🔗 {r['url']}
"""
            return output.strip()

    return "NO_DB_RESOURCE"

@tool
def serpapi_resource_fallback(skill: str) -> str:
    params = {
        "q": f"{skill} tutorial course",
        "engine": "google",
        "num": 5,
        "api_key": SERPAPI_KEY
    }

    search = GoogleSearch(params)
    results = search.get_dict()
    organic = results.get("organic_results", [])

    output = f"""
🌐 LIVE WEB RESOURCES (SerpAPI)
━━━━━━━━━━━━━━━━━━
Topic: {skill}

"""
    for i, r in enumerate(organic[:5], 1):
        output += f"{i}. {r.get('title')}\n   🔗 {r.get('link')}\n\n"

    return output.strip()

tools = [
    progress_tracker,
    skill_gap_analyzer,
    domain_resource_finder,
    serpapi_resource_fallback
]

tool_node = ToolNode(tools)

llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=OPENAI_API_KEY)
llm_with_tools = llm.bind_tools(tools)

def supervisor_node(state: AgentState):
    system_prompt = """
You are a Career Intelligence Mentor.
You ONLY answer:
- Progress
- Skill gaps
- Learning resources
Rules:
1. Try curated DB first.
2. If DB has no resource or user asks "latest / more / online", use SerpAPI.
3. Persist conversation in chat_state.
Reject all unrelated queries.
"""
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def router(state: AgentState) -> Literal["tools", "end"]:
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return "end"

workflow = StateGraph(AgentState)
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("tools", tool_node)

workflow.add_edge(START, "supervisor")
workflow.add_conditional_edges("supervisor", router, {"tools": "tools", "end": END})
workflow.add_edge("tools", "supervisor")

app_graph = workflow.compile()

def chat(user_id: str, message: str):
    state = get_chat_state(user_id)
    history = state.get("chat_history", []) if state else []

    messages = []
    for h in history[-10:]:
        messages.append(
            HumanMessage(content=h["content"]) if h["role"] == "user"
            else AIMessage(content=h["content"])
        )

    messages.append(HumanMessage(content=message))

    inputs = {
        "messages": messages,
        "user_id": user_id,
        "domain": "",
        "next_action": ""
    }

    final = ""
    last_node = "supervisor"

    for out in app_graph.stream(inputs):
        for k, v in out.items():
            last_node = k
            final = v["messages"][-1].content

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": final})
    save_chat_state(user_id, "", history, last_node)

    return final