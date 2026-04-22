# AutoStream AI Assistant

A Conversational AI Agent for **AutoStream** — a SaaS product providing automated video editing tools for content creators. Built with LangGraph, Llama 3.1 (via Groq), RAG, and Streamlit.

---

## How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/your-username/autostream-ai-agent.git
cd autostream-ai-agent
```

### 2. Create and activate virtual environment
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
Create a `.env` file in the root directory:
```
GROQ_API_KEY=your_groq_api_key_here
```
Get your free Groq API key at: https://console.groq.com

### 5. Run the app
```bash
streamlit run app.py
```

---

## Architecture Explanation

This agent is built using **LangGraph**, a framework for building stateful, multi-step AI agents as directed graphs. LangGraph was chosen over AutoGen because it provides explicit, deterministic control flow through conditional edges — making it ideal for a workflow that needs to route between distinct behaviors (greeting, RAG retrieval, lead capture) based on user intent. AutoGen is better suited for multi-agent collaboration, which is overkill here.

**LLM:** The agent uses **Llama 3.1 8B** served via **Groq** — a free, fast inference API with no credit card required.

**State Management:** A typed `AgentState` dictionary is passed through every node in the graph. It retains the full conversation history (`messages`), current intent, and lead collection fields (`lead_name`, `lead_email`, `lead_platform`, `lead_captured`, `collecting_lead`) across all turns. Streamlit's `session_state` persists this state across UI interactions.

**Knowledge Base:** Product pricing and company policies are stored in local Markdown files (`src/knowledge_base/pricing.md` and `src/knowledge_base/policies.md`). These are loaded, chunked, and embedded using HuggingFace's `all-MiniLM-L6-v2` model into a local **ChromaDB** vector store for retrieval.

**Flow:** Every user message enters the `intent` node first, which classifies it as `greeting`, `inquiry`, or `high_intent`. A conditional router then directs to the appropriate node — `greeting_node` for casual messages, `rag_node` for product/pricing questions (retrieves from ChromaDB vector store), or `lead_collection_node` for high-intent users. The lead collection node progressively collects name → email → platform across multiple turns before firing `mock_lead_capture()`.

---

## WhatsApp Deployment via Webhooks

To deploy this agent on WhatsApp, you would use the **WhatsApp Business API (via Meta)** with a webhook-based architecture:

1. **Set up a Meta Developer App** and enable the WhatsApp Business product. Configure a webhook URL pointing to your server.

2. **Build a webhook endpoint** (e.g., using FastAPI or Flask) that:
   - Handles `GET` requests for webhook verification (Meta sends a challenge token you must echo back).
   - Handles `POST` requests for incoming messages — Meta sends a JSON payload containing the sender's phone number and message text.

3. **Connect to the agent:** Extract the user message and phone number from the payload. Use the phone number as a session key to retrieve and persist `AgentState` (stored in a database like Redis or DynamoDB) so each user has their own conversation memory.

4. **Send replies** back to the user by calling the WhatsApp API's `messages` endpoint with your access token and the reply text.

5. **Deploy** the webhook server on a public HTTPS URL (e.g., AWS Lambda + API Gateway, or a server on EC2/Railway/Render).

This way, every WhatsApp message triggers the webhook → agent processes it with persistent state → reply is sent back via the API.

---

## Project Structure

```
├── app.py                        # Streamlit UI
├── requirements.txt
├── .env                          # API keys (not committed)
├── .gitignore
└── src/
    ├── agent.py                  # LangGraph agent & state
    ├── intent.py                 # Intent classification
    ├── rag.py                    # RAG pipeline (ChromaDB)
    ├── tools.py                  # mock_lead_capture tool
    └── knowledge_base/
        ├── pricing.md            # AutoStream plans & pricing
        └── policies.md           # Company policies
```

## Agent Capabilities

| Capability | Implementation |
|---|---|
| Intent Detection | Llama 3.1 8B (Groq) classifies into greeting / inquiry / high_intent |
| RAG Knowledge Retrieval | Local Markdown files → ChromaDB vector store + HuggingFace embeddings |
| Lead Capture | Progressive multi-turn collection → mock_lead_capture() |
| State Management | LangGraph AgentState across 5-6 turns |
| UI | Streamlit chat interface |
