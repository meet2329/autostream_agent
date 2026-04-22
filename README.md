# AutoStream Conversational AI Agent

AutoStream is an agentic AI solution designed to handle customer inquiries and capture high-intent leads for a fictional video editing SaaS. Built with **LangGraph** and **Gemini 1.5 Flash**, it provides a structured, stateful conversation flow.

## 🚀 Setup Instructions

### 1. Prerequisites
- Python 3.9 or higher
- A Google AI (Gemini) API Key. [Get one here](https://aistudio.google.com/app/apikey).

### 2. Installation
Clone this directory and install dependencies:
```bash
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root directory or set the environment variable:
```bash
GOOGLE_API_KEY=your_api_key_here
```

### 4. Run the Agent
```bash
python app.py
```

## 🏗️ Architecture Explanation

The agent follows an **Agentic Workflow** using **LangGraph**. Unlike a linear chatbot, this system uses a directed graph to manage states and transitions.

1.  **Intent Classification**: Every user input is first analyzed by the LLM to determine if it's a Greeting, a Product Inquiry, or a Lead.
2.  **RAG-based Retrieval**: For inquiries, the agent queries `knowledge.json` to extract relevant product details, pricing, and policies. This ensures accuracy and prevents halluncinations.
3.  **Stateful Lead Capture**: When high intent is detected, the agent enters a dedicated "Lead Capture" node. It recursively asks for the user's Name, Email, and Platform, storing progress in the `AgentState`.
4.  **Tool Execution**: Once all fields are validated, the `mock_lead_capture` function is triggered.

### Why LangGraph?
LangGraph was chosen because lead generation requires a **multi-turn state machine**. Standard Chatbot chains struggle with "forgetting" which field they were asking for next. LangGraph allows us to define clear nodes and edges, ensuring the agent never skips a step in the lead capture process.

### Memory Handling
Memory is managed using LangGraph's `MemorySaver` (Checkpointer). This allows the agent to:
- Persist state across specific `thread_id` values.
- Maintain a buffer of the last 5-6 messages.
- Resume lead capture even if the user asks a clarifying question mid-flow.

## 📱 WhatsApp Integration (Webhooks)

To integrate this agent with WhatsApp:

1.  **Expose the API**: Use a framework like **FastAPI** or **Flask** to create a POST endpoint `/webhook`.
2.  **Twilio / Meta API**: Connect your WhatsApp Business API to this endpoint.
3.  **Handle Incoming Messages**:
    - Extract the sender's phone number as the `thread_id`.
    - Pass the message text to `agent.chat(user_input, phone_number)`.
4.  **Send Outgoing Messages**: Use the integration's SDK to send the agent's response back to the user's phone number.

---
*Built for AutoStream - Automating Video Workflows.*
