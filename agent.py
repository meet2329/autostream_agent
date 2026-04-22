import json
import os
import re
from typing import Annotated, TypedDict, List, Dict, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

# Requirement 3.3: Mock API Function
def mock_lead_capture(name, email, platform):
    print(f"\nLead captured successfully: {name}, {email}, {platform}")
    return True

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], "History"]
    lead_details: Dict[str, str]
    next_required_field: Optional[str]
    lead_captured: bool

class AutoStreamAgent:
    def __init__(self, api_key: str):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            google_api_key=api_key, 
            temperature=0
        )
        with open(os.path.join(os.path.dirname(__file__), "knowledge.json"), "r") as f:
            self.kb = json.load(f)

        builder = StateGraph(AgentState)
        builder.add_node("agent", self.handle_turn)
        builder.set_entry_point("agent")
        builder.add_edge("agent", END)
        self.executor = builder.compile(checkpointer=MemorySaver())

    def handle_turn(self, state: AgentState):
        last_msg = state["messages"][-1].content
        details = dict(state.get("lead_details") or {"name": "", "email": "", "platform": ""})
        field = state.get("next_required_field")
        msg_low = last_msg.lower().strip().strip('!?. ')

        # 1. If mid-lead-capture, continue asking details
        if field:
            details[field] = last_msg
            return self._lead_capture_logic(details, state.get("lead_captured", False))

        # 2. Greeting Handling (Local)
        if msg_low in ["hi", "hello", "hey", "hii", "hiii"]:
            return {"messages": [AIMessage(content="Hello! Welcome to AutoStream. I can help you with pricing, policies, and signups. What would you like to know?")], "lead_details": details}

        # 3. Lead Capture Intent (Added 'pro' and 'basic' as direct triggers)
        plan_triggers = ["pro", "basic", "buy", "subscribe", "join", "get started", "sign up", "purchase", "choose", "want", "yes", "next"]
        if any(w in msg_low for w in plan_triggers) and not any(w in msg_low for w in ["price", "compare"]):
            if "youtube" in msg_low: details["platform"] = "YouTube"
            elif "pro" in msg_low: details["plan"] = "Pro"
            elif "basic" in msg_low: details["plan"] = "Basic"
            return self._lead_capture_logic(details, state.get("lead_captured", False))

        # 4. Success / Goodbye Handling
        if state.get("lead_captured"):
            if any(w in msg_low for w in ["ok", "bye", "thank", "done", "goodbye", "thx", "welcome"]):
                return {"messages": [AIMessage(content="You're very welcome! Our team will reach out at your email soon. Have a great day!")], "lead_details": details}

        # 5. RAG Inquiry (Uses AI) - Requirement 3.2
        context = json.dumps(self.kb)
        prompt = f"""You are AutoStream Sales Assistant. 
KB: {context}

REQUIREMENTS:
1. If user asks for PRICE/PLANS/FEATURES: List BOTH plans AND mention:
   - No refunds after 7 days.
   - 24/7 support is ONLY on the Pro plan ($79/mo).
2. If user asks to COMPARE: Show a comparison.
3. Be concise.

User: {last_msg}"""
        
        try:
            res = self.llm.invoke(prompt)
            return {"messages": [AIMessage(content=res.content)], "lead_details": details}
        except Exception:
            # Enhanced Fallback including ALL required policy info (Req 3.2)
            val = ("AutoStream Plans:\n"
                   "- Basic ($29/mo): 10 videos, 720p\n"
                   "- Pro ($79/mo): Unlimited videos, 4K, AI captions, 24/7 Support\n"
                   "Policy: No refunds after 7 days. Which plan would you like?")
            return {"messages": [AIMessage(content=val)], "lead_details": details}

    def _lead_capture_logic(self, details, captured):
        # Requirement 3.3
        if not details.get("name"):
            return {"messages": [AIMessage(content="Excellent! Let's get you registered. What is your name?")], "lead_details": details, "next_required_field": "name"}
        if not details.get("email"):
            return {"messages": [AIMessage(content=f"Thanks {details.get('name')}! And what is your best email address?")], "lead_details": details, "next_required_field": "email"}
        if not details.get("platform"):
            return {"messages": [AIMessage(content="Great! Which creator platform do you primarily use (YouTube, Instagram, etc.)?")], "lead_details": details, "next_required_field": "platform"}
        
        if not captured:
            mock_lead_capture(details["name"], details["email"], details["platform"])
            captured = True
        return {
            "messages": [AIMessage(content=f"Perfect! I've captured your details, {details['name']}. Our team will contact you at {details['email']} soon. Welcome aboard!")],
            "lead_details": details,
            "next_required_field": None,
            "lead_captured": captured
        }

    def chat(self, user_input: str, thread_id: str):
        config = {"configurable": {"thread_id": thread_id}}
        res = self.executor.invoke({"messages": [HumanMessage(content=user_input)]}, config)
        return res["messages"][-1].content
