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
from datetime import datetime, timezone
import os

# ========== CONFIGURATION ==========
MONGO_URI = os.getenv("MONGO_URI")
SERPAPI_KEY = os.getenv("SERPAPI_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# MongoDB Setup
if not MONGO_URI:
    raise RuntimeError("MONGO_URI environment variable is required")

client = MongoClient(MONGO_URI)
db = client["audemo2"]
users_col = db["users"]
roadmaps_col = db["roadmaps"]
skill_progress_col = db["skill_progress"]
chat_state_col = db["chat_state"]

# ========== STATE DEFINITION ==========
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]
    user_id: str
    domain: str
    next_action: str

# ========== MONGODB HELPER FUNCTIONS ==========

def get_user_data(user_id: str):
    """Fetch user profile from MongoDB"""
    return users_col.find_one({"user_id": user_id})

def get_roadmap_data(user_id: str):
    """Fetch user's roadmap from MongoDB"""
    return roadmaps_col.find_one({"user_id": user_id})

def get_skill_progress(user_id: str):
    """Fetch all skill progress for a user"""
    return list(skill_progress_col.find({"user_id": user_id}))

def save_chat_state(user_id: str, domain: str, chat_history: List[dict], last_node: str):
    """Save chat state to MongoDB"""
    chat_state_col.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "domain": domain,
                "chat_history": chat_history,
                "last_node": last_node,
                "updated_at": datetime.utcnow()
            }
        },
        upsert=True
    )

def get_chat_state(user_id: str):
    """Retrieve chat state from MongoDB"""
    return chat_state_col.find_one({"user_id": user_id})

def update_skill_progress(user_id: str, skill: str, new_progress: int):
    """Update skill progress in MongoDB"""
    skill_progress_col.update_one(
        {"user_id": user_id, "skill": skill},
        {"$set": {"progress_percent": new_progress, "last_updated": datetime.utcnow()}},
        upsert=True
    )

# ========== TOOL DEFINITIONS ==========

@tool
def progress_tracker(user_id: str) -> str:
    """
    Get user's overall progress, completion percentage, and expected duration.
    Use this for queries like: 'Show my progress', 'How am I doing?', 'What's my completion status?'
    """
    try:
        user = get_user_data(user_id)
        roadmap = get_roadmap_data(user_id)
        
        if not user or not roadmap:
            return f"❌ No data found for user {user_id}. Please complete your profile setup."
        
        # Calculate overall progress
        total_subtopics = 0
        completed_subtopics = 0
        total_duration = 0
        
        for topic in roadmap.get("roadmap", []):
            total_duration += topic.get("expected_duration_days", 0)
            for subtopic in topic.get("subtopics", []):
                total_subtopics += 1
                if subtopic.get("status") == "completed":
                    completed_subtopics += 1
        
        progress_percent = (completed_subtopics / total_subtopics * 100) if total_subtopics > 0 else 0
        
        # Format output
        output = f"""
📊 **PROGRESS REPORT FOR {user['name'].upper()}**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 **Career Goal:** {user.get('career_goal', 'Not Set')}
🌐 **Domain:** {user.get('current_domain', 'N/A').replace('_', ' ').title()}

📈 **Overall Progress:** {progress_percent:.1f}% Complete
   ├─ Completed: {completed_subtopics}/{total_subtopics} subtopics
   └─ Remaining: {total_subtopics - completed_subtopics} subtopics

⏱️  **Expected Duration:** {total_duration} days total

🔍 **Current Status:**
"""
        
        for topic in roadmap.get("roadmap", []):
            topic_name = topic.get("topic", "Unknown")
            subtopic_count = len(topic.get("subtopics", []))
            completed = sum(1 for s in topic.get("subtopics", []) if s.get("status") == "completed")
            output += f"   • {topic_name}: {completed}/{subtopic_count} completed\n"
        
        return output.strip()
        
    except Exception as e:
        return f"❌ Error fetching progress: {str(e)}"


@tool
def skill_gap_analyzer(user_id: str, query: str = "") -> str:
    """
    Analyze skill gaps and identify bottlenecks.
    Use for: 'What is my bottleneck?', 'Where am I lagging?', 'What should I prioritize?'
    """
    try:
        user = get_user_data(user_id)
        roadmap = get_roadmap_data(user_id)
        skill_progress = get_skill_progress(user_id)
        
        if not user or not roadmap:
            return f"❌ No data found for user {user_id}."
        
        # Identify gaps
        gaps = []
        priorities = []
        
        for topic in roadmap.get("roadmap", []):
            for subtopic in topic.get("subtopics", []):
                current = subtopic.get("current_level", "noob")
                required = subtopic.get("level_required", "intermediate")
                progress = subtopic.get("progress", 0)
                name = subtopic.get("name", "Unknown")
                
                # Skill level mapping
                level_map = {"noob": 1, "intermediate": 2, "pro": 3}
                gap_size = level_map.get(required, 2) - level_map.get(current, 1)
                
                if gap_size > 0 or progress < 50:
                    gaps.append({
                        "skill": name,
                        "topic": topic.get("topic"),
                        "current": current,
                        "required": required,
                        "progress": progress,
                        "gap": gap_size
                    })
        
        # Sort by gap size and low progress
        gaps.sort(key=lambda x: (x["gap"], -x["progress"]), reverse=True)
        
        output = f"""
🚨 **SKILL GAP ANALYSIS FOR {user['name'].upper()}**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 **Domain:** {user.get('current_domain', 'N/A').replace('_', ' ').title()}

🔴 **CRITICAL BOTTLENECKS** (Top 3 Priorities):
"""
        
        for i, gap in enumerate(gaps[:3], 1):
            output += f"""
{i}. **{gap['skill']}** ({gap['topic']})
   ├─ Current Level: {gap['current'].upper()}
   ├─ Required Level: {gap['required'].upper()}
   ├─ Progress: {gap['progress']}%
   └─ 🎯 Priority: {"🔥 URGENT" if gap['gap'] >= 2 else "⚠️ HIGH"}
"""
        
        if len(gaps) > 3:
            output += f"\n📋 **Additional gaps identified:** {len(gaps) - 3} more skills need attention\n"
        
        output += f"""
💡 **RECOMMENDATION:**
Focus on the top 3 bottlenecks above. Tackle them sequentially for maximum impact.
Use 'Find courses for [skill name]' to get learning resources.
"""
        
        return output.strip()
        
    except Exception as e:
        return f"❌ Error analyzing skill gaps: {str(e)}"


@tool
def domain_resource_finder(user_id: str, query: str) -> str:
    """
    Find courses, tutorials, and learning resources using SerpAPI.
    Use for: 'Find courses for X', 'I need resources for Y', 'Show me tutorials on Z'
    """
    try:
        user = get_user_data(user_id)
        if not user:
            return f"❌ User {user_id} not found."
        
        domain = user.get("current_domain", "").replace("_", " ")
        
        # Enhance query with domain context
        enhanced_query = f"{query} {domain} online course tutorial"
        
        # Determine search engine based on query
        if any(word in query.lower() for word in ["video", "tutorial", "watch"]):
            engine = "youtube"
            params = {
                "q": enhanced_query,
                "engine": "youtube",
                "api_key": SERPAPI_KEY
            }
        else:
            engine = "google"
            params = {
                "q": enhanced_query,
                "engine": "google",
                "num": 5,
                "api_key": SERPAPI_KEY
            }
        
        search = GoogleSearch(params)
        results = search.get_dict()
        
        output = f"""
📚 **LEARNING RESOURCES FOR: {query.upper()}**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🌐 Domain Context: {domain.title()}

🔍 **Top Resources:**
"""
        
        if engine == "youtube":
            videos = results.get("video_results", [])[:5]
            for i, video in enumerate(videos, 1):
                output += f"""
{i}. 🎥 **{video.get('title', 'N/A')}**
   ├─ Channel: {video.get('channel', {}).get('name', 'Unknown')}
   ├─ Duration: {video.get('length', 'N/A')}
   └─ 🔗 {video.get('link', 'N/A')}
"""
        else:
            # Check for courses
            courses = results.get("courses", [])
            organic = results.get("organic_results", [])[:5]
            
            if courses:
                for i, course in enumerate(courses[:3], 1):
                    output += f"""
{i}. 📖 **{course.get('title', 'N/A')}**
   ├─ Provider: {course.get('provider', 'Unknown')}
   ├─ Rating: {course.get('rating', 'N/A')}
   └─ 🔗 {course.get('link', 'N/A')}
"""
            
            output += "\n🌐 **Additional Resources:**\n"
            for i, result in enumerate(organic[:3], 1):
                output += f"{i}. {result.get('title', 'N/A')}\n   🔗 {result.get('link', 'N/A')}\n\n"
        
        return output.strip()
        
    except Exception as e:
        return f"❌ Error finding resources: {str(e)}\nPlease check your SerpAPI key and try again."


# ========== TOOLS LIST ==========
tools = [progress_tracker, skill_gap_analyzer, domain_resource_finder]
tool_node = ToolNode(tools)

# ========== LLM SETUP ==========
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY environment variable is required")

llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=OPENAI_API_KEY)
llm_with_tools = llm.bind_tools(tools)

# ========== SUPERVISOR NODE ==========

def supervisor_node(state: AgentState):
    """Main orchestration node that decides what to do"""
    messages = state["messages"]
    user_id = state.get("user_id", "unknown")
    
    # Get user domain for context
    user = get_user_data(user_id)
    domain = user.get("current_domain", "general") if user else "general"
    
    system_prompt = f"""You are an intelligent career mentor for the Holistic Skill Intelligence System.

**USER CONTEXT:**
- User ID: {user_id}
- Domain: {domain.replace('_', ' ').title() if domain != 'general' else 'Not Set'}

**YOUR CAPABILITIES:**
You have access to 3 specialized tools:

1. **progress_tracker** - Shows overall progress, completion %, expected duration
   Use for: "show my progress", "how am I doing", "what's my status"

2. **skill_gap_analyzer** - Identifies bottlenecks, lagging areas, priorities
   Use for: "what is my bottleneck", "where am I lagging", "what should I prioritize"

3. **domain_resource_finder** - Finds courses, tutorials, videos for specific skills
   Use for: "find courses for X", "I need resources for Y", "show tutorials on Z"

**STRICT RULES:**
1. ✅ ONLY answer questions about: progress tracking, skill gaps, domain-specific learning resources
2. ❌ REJECT any queries about: general chat, weather, news, politics, unrelated topics
3. If query is vague (e.g., "help me", "I want to learn"), ask clarifying questions:
   - "What specific skill do you want to learn?"
   - "Are you looking for your progress report or skill gaps?"
4. If query is OUT OF SCOPE (not related to their learning journey), politely decline:
   - "I can only help with your learning progress, skill gaps, and finding domain-specific resources."
5. For domain queries ({domain}), ALWAYS use domain_resource_finder to get real resources

**IMPORTANT:**
- Be concise but helpful
- Use the tools - don't make up progress data
- After tool responses, summarize key points clearly"""

    full_history = [SystemMessage(content=system_prompt)] + messages
    response = llm_with_tools.invoke(full_history)
    
    return {"messages": [response]}


# ========== ROUTER ==========

def router(state: AgentState) -> Literal["tools", "end"]:
    """Decide if we need to call tools or end"""
    messages = state["messages"]
    last_message = messages[-1]
    
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    
    return "end"


# ========== BUILD GRAPH ==========

workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("tools", tool_node)

# Add edges
workflow.add_edge(START, "supervisor")

workflow.add_conditional_edges(
    "supervisor",
    router,
    {
        "tools": "tools",
        "end": END
    }
)

workflow.add_edge("tools", "supervisor")

# Compile
app = workflow.compile()


# ========== CHAT INTERFACE ==========

def chat(user_id: str, message: str):
    """Main chat interface"""
    
    # Get user data
    user = get_user_data(user_id)
    if not user:
        return "❌ User not found. Please register first."
    
    domain = user.get("current_domain", "general")
    
    # Get chat history
    chat_state = get_chat_state(user_id)
    history = chat_state.get("chat_history", []) if chat_state else []
    
    # Convert history to messages
    message_history = []
    for msg in history[-10:]:  # Keep last 10 messages for context
        if msg["role"] == "user":
            message_history.append(HumanMessage(content=msg["content"]))
        else:
            message_history.append(AIMessage(content=msg["content"]))
    
    # Add current message
    message_history.append(HumanMessage(content=message))
    
    # Run the agent
    inputs = {
        "messages": message_history,
        "user_id": user_id,
        "domain": domain,
        "next_action": ""
    }
    
    final_response = ""
    last_node = "supervisor"
    
    for output in app.stream(inputs):
        for key, value in output.items():
            last_node = key
            last_msg = value['messages'][-1]
            if hasattr(last_msg, 'content'):
                final_response = last_msg.content
    
    # Save chat state
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": final_response})
    save_chat_state(user_id, domain, history, last_node)
    
    return final_response


# ========== USAGE EXAMPLES ==========

if __name__ == "__main__":
    # Example: Initialize a test user (normally done via your platform)
    test_user = {
        "user_id": "u123",
        "name": "Vanshal",
        "current_domain": "smart_city",
        "career_goal": "Smart City IoT Engineer",
        "created_at": datetime.utcnow()
    }
    users_col.update_one({"user_id": "u123"}, {"$set": test_user}, upsert=True)
    
    print("🤖 Skill Intelligence Agent Ready!\n")
    print("=" * 50)
    
    # Test cases
    test_queries = [
        "Show my progress",
        "What is my bottleneck?",
        "Find courses for Edge Computing",
        "What's the weather today?",  # Should reject
        "I want to learn something"   # Should ask for clarification
    ]
    
    for query in test_queries:
        print(f"\n👤 USER: {query}")
        print(f"🤖 AGENT: {chat('u123', query)}")
        print("-" * 50)