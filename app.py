import streamlit as st
from src.agent import chat, initial_state

st.set_page_config(page_title="AutoStream AI", page_icon="🎬", layout="wide")

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif; }

/* ── Animated gradient background ── */
.stApp {
    background: linear-gradient(-45deg, #0f0c29, #302b63, #24243e, #1a1a2e);
    background-size: 400% 400%;
    animation: gradientBG 12s ease infinite;
    min-height: 100vh;
}
@keyframes gradientBG {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* ── Banner ── */
.banner {
    background: linear-gradient(135deg, rgba(108,99,255,0.9), rgba(233,69,96,0.9));
    padding: 28px 40px;
    border-radius: 20px;
    margin-bottom: 24px;
    text-align: center;
    box-shadow: 0 8px 32px rgba(108,99,255,0.4);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.15);
    animation: fadeInDown 0.6s ease;
}
.banner h1 { color: white; font-size: 2.2rem; margin: 0; font-weight: 700; letter-spacing: -0.5px; }
.banner p  { color: rgba(255,255,255,0.85); margin: 6px 0 0; font-size: 1rem; }

@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-20px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ── Welcome card ── */
.welcome-card {
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 20px;
    padding: 36px;
    text-align: center;
    margin: 20px auto;
    max-width: 600px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    animation: fadeIn 0.8s ease;
}
.welcome-card h2 { color: white; font-size: 1.6rem; margin-bottom: 12px; }
.welcome-card p  { color: rgba(255,255,255,0.7); font-size: 0.95rem; line-height: 1.6; }
.welcome-card .chips { margin-top: 20px; display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; }
.chip {
    background: rgba(108,99,255,0.3);
    border: 1px solid rgba(108,99,255,0.5);
    color: white;
    padding: 8px 16px;
    border-radius: 20px;
    font-size: 0.85rem;
    cursor: pointer;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ── Chat messages ── */
.stChatMessage {
    border-radius: 16px !important;
    margin-bottom: 10px !important;
    animation: slideIn 0.3s ease;
    backdrop-filter: blur(10px);
}
@keyframes slideIn {
    from { opacity: 0; transform: translateX(-10px); }
    to   { opacity: 1; transform: translateX(0); }
}

[data-testid="stChatMessage-user"] {
    background: rgba(108,99,255,0.15) !important;
    border: 1px solid rgba(108,99,255,0.3) !important;
}
[data-testid="stChatMessage-assistant"] {
    background: rgba(233,69,96,0.1) !important;
    border: 1px solid rgba(233,69,96,0.2) !important;
}

/* ── Chat input ── */
.stChatInputContainer {
    background: rgba(255,255,255,0.05) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(10px);
    border: 1px solid rgba(108,99,255,0.4) !important;
}
.stChatInputContainer textarea {
    color: white !important;
    background: transparent !important;
}

/* ── Sidebar glassmorphism ── */
section[data-testid="stSidebar"] {
    background: rgba(15,12,41,0.85) !important;
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(255,255,255,0.08) !important;
}

/* ── Glass cards in sidebar ── */
.glass-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 14px;
    backdrop-filter: blur(10px);
}
.glass-card h4 { color: white; margin: 0 0 12px; font-size: 0.9rem; font-weight: 600; }

/* ── Intent pill ── */
.pill {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.3px;
}
.pill-greeting  { background: rgba(76,175,80,0.2);  color: #81c784; border: 1px solid #4caf5055; }
.pill-inquiry   { background: rgba(33,150,243,0.2); color: #64b5f6; border: 1px solid #2196f355; }
.pill-high      { background: rgba(233,69,96,0.2);  color: #ef9a9a; border: 1px solid #e9456055; }
.pill-none      { background: rgba(255,255,255,0.1); color: #aaa;   border: 1px solid #ffffff22; }

/* ── Progress steps ── */
.step { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.step-icon { font-size: 1.1rem; }
.step-label { color: rgba(255,255,255,0.5); font-size: 0.85rem; }
.step-label.done { color: #81c784; font-weight: 500; }
.step-value { color: white; font-size: 0.85rem; margin-left: auto; max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

/* ── Reset button ── */
.stButton > button {
    background: linear-gradient(135deg, #6c63ff, #e94560) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 10px 20px !important;
    width: 100% !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 15px rgba(108,99,255,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(108,99,255,0.5) !important;
}

/* ── Sidebar text ── */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown { color: rgba(255,255,255,0.85) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(108,99,255,0.4); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ── Init session state ─────────────────────────────────────────────────────────
if "agent_state" not in st.session_state:
    st.session_state.agent_state = initial_state()
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align:center; margin-bottom:20px;'>
        <span style='font-size:2.5rem;'>🎬</span>
        <h2 style='color:white; margin:6px 0 2px; font-size:1.3rem;'>AutoStream</h2>
        <p style='color:rgba(255,255,255,0.5); font-size:0.8rem; margin:0;'>AI Sales Assistant</p>
    </div>
    """, unsafe_allow_html=True)

    agent_state = st.session_state.agent_state

    # ── Lead capture glass card ──
    name     = agent_state.get("lead_name", "")
    email    = agent_state.get("lead_email", "")
    platform = agent_state.get("lead_platform", "")
    captured = agent_state.get("lead_captured", False)
    collecting = agent_state.get("collecting_lead", False)

    filled = sum([bool(name), bool(email), bool(platform)])
    pct = int((filled / 3) * 100)

    if captured:
        status_label = "✅ Complete"
    elif collecting:
        status_label = "🔄 In Progress"
    else:
        status_label = "⏳ Not Started"

    st.markdown(f"""
    <div class='glass-card'>
        <h4>📋 Lead Capture &nbsp;<span style='float:right; color:rgba(255,255,255,0.4); font-weight:400;'>{pct}%</span></h4>
        <div class='step'>
            <span class='step-icon'>{'✅' if name else '⬜'}</span>
            <span class='step-label {'done' if name else ''}'>Name</span>
            <span class='step-value'>{name or '—'}</span>
        </div>
        <div class='step'>
            <span class='step-icon'>{'✅' if email else '⬜'}</span>
            <span class='step-label {'done' if email else ''}'>Email</span>
            <span class='step-value'>{email or '—'}</span>
        </div>
        <div class='step'>
            <span class='step-icon'>{'✅' if platform else '⬜'}</span>
            <span class='step-label {'done' if platform else ''}'>Platform</span>
            <span class='step-value'>{platform or '—'}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.progress(filled / 3, text=status_label)

    # ── Agent status glass card ──
    intent = agent_state.get("intent", "")
    turns  = len(st.session_state.chat_history) // 2

    if intent == "greeting":
        pill = "<span class='pill pill-greeting'>🟢 Greeting</span>"
    elif intent == "inquiry":
        pill = "<span class='pill pill-inquiry'>🔵 Inquiry</span>"
    elif intent == "high_intent":
        pill = "<span class='pill pill-high'>🔴 High Intent</span>"
    else:
        pill = "<span class='pill pill-none'>⚪ None</span>"

    st.markdown(f"""
    <div class='glass-card' style='margin-top:14px;'>
        <h4>🤖 Agent Status</h4>
        <div style='margin-bottom:8px;'>Intent: {pill}</div>
        <div style='color:rgba(255,255,255,0.6); font-size:0.85rem;'>💬 Conversation turns: <strong style='color:white;'>{turns}</strong></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("🔄 Reset Conversation"):
        st.session_state.agent_state = initial_state()
        st.session_state.chat_history = []
        st.rerun()

# ── Main area ──────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([1, 6, 1])
with col2:
    # Banner
    st.markdown("""
    <div class='banner'>
        <h1>🎬 AutoStream AI Assistant</h1>
        <p>Your intelligent guide to automated video editing for content creators</p>
    </div>
    """, unsafe_allow_html=True)

    # Welcome screen (only before first message)
    if not st.session_state.chat_history:
        st.markdown("""
        <div class='welcome-card'>
            <h2>👋 Welcome to AutoStream!</h2>
            <p>I'm your AI assistant. I can help you explore our plans, answer questions about features and policies, or get you signed up for the right plan.</p>
            <div class='chips'>
                <span class='chip'>💰 View Pricing Plans</span>
                <span class='chip'>🎬 Explore Features</span>
                <span class='chip'>📋 Company Policies</span>
                <span class='chip'>🚀 Get Started</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Chat history
    for role, msg in st.session_state.chat_history:
        with st.chat_message(role):
            st.markdown(msg)

    # User input
    user_input = st.chat_input("Ask me anything about AutoStream...")

    if user_input:
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                reply, new_state = chat(user_input, st.session_state.agent_state)
            st.markdown(reply)

        st.session_state.agent_state = new_state
        st.session_state.chat_history.append(("user", user_input))
        st.session_state.chat_history.append(("assistant", reply))

        st.rerun()
