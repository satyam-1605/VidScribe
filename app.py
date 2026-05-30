import streamlit as st
import os
import time
from dotenv import load_dotenv

# Import pipeline components
from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarize import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.vector_store import build_vector_store, load_vector_store, get_retriever

load_dotenv()

# ─── Page Settings ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="VidScribe — AI Video & Meeting Intelligence",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Premium Custom CSS ────────────────────────────────────────────────────────
CUSTOM_CSS = """
<style>
/* Import font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* Apply font, background, and smooth scrolling globally */
html, body, [data-testid="stAppViewContainer"], .main {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background-color: #09090B !important;
    color: #FAFAFA !important;
    scroll-behavior: smooth !important;
}

/* Enable smooth scrolling inside custom scrollable containers */
[data-testid="stAppViewBlockContainer"], div[style*="overflow-y: auto"] {
    scroll-behavior: smooth !important;
}

/* Eliminate excessive padding at the top and sides of the page */
.block-container, [data-testid="stAppViewBlockContainer"] {
    padding-top: 3.5rem !important;
    padding-bottom: 1.5rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

/* Header customization */
[data-testid="stHeader"] {
    background: rgba(9, 9, 11, 0.8) !important;
    backdrop-filter: blur(12px);
    border-bottom: 1px solid #27272A;
}
footer {
    visibility: hidden;
}

/* Custom Card Wrapper */
.premium-card {
    background-color: #18181B;
    border: 1px solid #27272A;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
    transition: border-color 0.3s ease, box-shadow 0.3s ease;
}
.premium-card:hover {
    border-color: rgba(245, 166, 35, 0.4);
    box-shadow: 0 4px 30px rgba(245, 166, 35, 0.08);
}

/* Headings style */
h1, h2, h3, h4, h5, h6 {
    color: #FAFAFA !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em;
}

/* Streamlit Inputs Customization */
.stTextInput input, .stTextArea textarea {
    background-color: #09090B !important;
    border: 1px solid #27272A !important;
    color: #FAFAFA !important;
    border-radius: 8px !important;
    padding: 12px 16px !important;
    transition: all 0.3s ease !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #F5A623 !important;
    box-shadow: 0 0 0 2px rgba(245, 166, 35, 0.15) !important;
}

/* Drag and Drop Uploader */
[data-testid="stFileUploader"] {
    background-color: #18181B !important;
    border: 1px dashed #27272A !important;
    border-radius: 8px !important;
    padding: 10px !important;
    transition: border-color 0.3s ease !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: #F5A623 !important;
}

/* Premium Button styling */
div.stButton > button {
    background-color: #18181B !important;
    color: #FAFAFA !important;
    border: 1px solid #27272A !important;
    border-radius: 8px !important;
    padding: 10px 20px !important;
    font-weight: 500 !important;
    width: 100%;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
div.stButton > button:hover {
    border-color: #F5A623 !important;
    color: #F5A623 !important;
    background: rgba(245, 166, 35, 0.05) !important;
    box-shadow: 0 0 15px rgba(245, 166, 35, 0.1) !important;
}

/* Primary Action Button Wrapper class */
div.accent-btn > div.stButton > button {
    background: #F5A623 !important;
    color: #09090B !important;
    border: 1px solid #F5A623 !important;
    font-weight: 600 !important;
}
div.accent-btn > div.stButton > button:hover {
    background: #FAFAFA !important;
    border-color: #FAFAFA !important;
    color: #09090B !important;
    box-shadow: 0 0 20px rgba(245, 166, 35, 0.25) !important;
}

/* Hide default streamlit tab borders */
div[data-testid="stTabs"] {
    background-color: #18181B;
    border: 1px solid #27272A;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

/* Custom Tabs Buttons */
button[data-baseweb="tab"] {
    background-color: transparent !important;
    color: #A1A1AA !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    padding: 10px 16px !important;
    transition: all 0.3s ease !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #F5A623 !important;
    border-bottom-color: #F5A623 !important;
    font-weight: 600 !important;
}

/* Scrollbars customization */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}
::-webkit-scrollbar-track {
    background: #09090B;
}
::-webkit-scrollbar-thumb {
    background: #27272A;
    border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
    background: #F5A623;
}

/* Badges styling */
.badge-amber {
    background-color: rgba(245, 166, 35, 0.1);
    color: #F5A623;
    border: 1px solid rgba(245, 166, 35, 0.3);
    border-radius: 12px;
    padding: 2px 10px;
    font-size: 0.8rem;
    font-weight: 500;
    display: inline-block;
}

.badge-emerald {
    background-color: rgba(16, 185, 129, 0.1);
    color: #10B981;
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 12px;
    padding: 2px 10px;
    font-size: 0.8rem;
    font-weight: 500;
    display: inline-block;
}

/* Chat Message Styling */
div[data-testid="stChatMessage"] {
    background-color: #09090B !important;
    border: 1px solid #27272A !important;
    border-radius: 12px !important;
    padding: 14px !important;
    margin-bottom: 10px !important;
}
div[data-testid="stChatMessage"][aria-label="Chat message from user"] {
    border-left: 3px solid #F5A623 !important;
}
div[data-testid="stChatMessage"][aria-label="Chat message from assistant"] {
    border-left: 3px solid #10B981 !important;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ─── Custom RAG Chain Loader ───────────────────────────────────────────────────
def get_custom_rag_chain():
    """Helper to safely build and load the RAG chain using the vector store."""
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.runnables import RunnablePassthrough, RunnableLambda
    from langchain_core.output_parsers import StrOutputParser
    from core.rag_file import get_llm, format_docs

    vector_store = load_vector_store()
    retriever = get_retriever(vector_store, k=4)
    llm = get_llm()

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """You are an expert meeting assistant. Answer the user's question 
based ONLY on the meeting transcript context provided below.

If the answer is not found in the context, say: 
"I could not find this information in the meeting transcript."

Always be concise and precise. If quoting someone, mention it clearly.

Context from meeting transcript:
{context}""",
        ),
        ("human", "{question}"),
    ])

    rag_chain = (
        {
            "context": retriever | RunnableLambda(format_docs),
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    return rag_chain

# ─── Session State Initialization ─────────────────────────────────────────────
if "results" not in st.session_state:
    st.session_state.results = None
if "processing" not in st.session_state:
    st.session_state.processing = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ─── Header Navbar ─────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0; margin-bottom: 15px; border-bottom: 1px solid #27272A;">
        <div>
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.8rem; line-height: 1; filter: drop-shadow(0 0 8px rgba(245, 166, 35, 0.4));">🎬</span>
                <span style="font-size: 1.8rem; font-weight: 700; letter-spacing: -0.5px; background: linear-gradient(135deg, #FAFAFA, #A1A1AA); -webkit-background-clip: text; -webkit-text-fill-color: transparent; line-height: 1;">VidScribe</span>
            </div>
            <p style="margin: 4px 0 0 38px; font-size: 0.8rem; color: #71717A; line-height: 1;">AI Video & Meeting Intelligence</p>
        </div>
        <div style="display: flex; gap: 12px; align-items: center;">
            <span class="badge-amber">SaaS Workspace</span>
            <span class="badge-emerald">System Online</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Helper function to print custom checklist progress
def update_progress_ui(status_placeholder, steps_state):
    html_lines = [
        "<div style='background-color:#18181B;border:1px solid #27272A;border-radius:12px;padding:28px;max-width:600px;margin:40px auto;box-shadow:0 8px 32px rgba(0,0,0,0.5);'>"
    ]
    html_lines.append("<h3 style='margin-top:0;margin-bottom:8px;color:#FAFAFA;'>Analyzing Video & Audio</h3>")
    html_lines.append("<p style='color:#A1A1AA;font-size:0.9rem;margin-bottom:24px;'>Extracting transcripts, building vector index, and compiling AI summaries.</p>")
    
    for step_title, state in steps_state.items():
        if state == "done":
            icon = "🟢"
            text_style = "color:#FAFAFA;font-weight:500;"
            badge = "<span class='badge-emerald'>Done</span>"
        elif state == "running":
            icon = "🟡"
            text_style = "color:#F5A623;font-weight:600;"
            badge = "<span class='badge-amber'>In Progress</span>"
        else:
            icon = "⚪"
            text_style = "color:#71717A;"
            badge = "<span style='color:#71717A;font-size:0.85rem;'>Waiting</span>"
            
        html_lines.append(
            f"<div style='display:flex;justify-content:space-between;align-items:center;padding:10px 0;border-bottom:1px solid rgba(39,39,42,0.4);'>"
            f"<div style='display:flex;align-items:center;gap:12px;'>"
            f"<span style='font-size:1.1rem;'>{icon}</span>"
            f"<span style='{text_style}'>{step_title}</span>"
            f"</div>"
            f"{badge}"
            f"</div>"
        )
    html_lines.append("</div>")
    status_placeholder.markdown("".join(html_lines), unsafe_allow_html=True)

# ─── Main Interface Router ────────────────────────────────────────────────────
if st.session_state.processing:
    # ─── Processing State ───
    status_placeholder = st.empty()
    
    # Initialize states
    steps_state = {
        "1. Audio Extraction & Chunking": "pending",
        "2. Transcription Engine (Whisper/Sarvam)": "pending",
        "3. AI Executive Summarization": "pending",
        "4. Key Insights & Action Items": "pending",
        "5. Vector Database Deployment (RAG)": "pending"
    }
    update_progress_ui(status_placeholder, steps_state)
    
    try:
        # Step 1: Audio Processing
        steps_state["1. Audio Extraction & Chunking"] = "running"
        update_progress_ui(status_placeholder, steps_state)
        
        source = st.session_state.get("pipeline_source")
        lang = st.session_state.get("pipeline_lang")
        
        chunks = process_input(source)
        steps_state["1. Audio Extraction & Chunking"] = "done"
        
        # Step 2: Transcription
        steps_state["2. Transcription Engine (Whisper/Sarvam)"] = "running"
        update_progress_ui(status_placeholder, steps_state)
        
        transcript = transcribe_all(chunks, lang)
        steps_state["2. Transcription Engine (Whisper/Sarvam)"] = "done"
        
        # Step 3: Summarization
        steps_state["3. AI Executive Summarization"] = "running"
        update_progress_ui(status_placeholder, steps_state)
        
        title = generate_title(transcript)
        summary = summarize(transcript)
        steps_state["3. AI Executive Summarization"] = "done"
        
        # Step 4: Insights Extraction
        steps_state["4. Key Insights & Action Items"] = "running"
        update_progress_ui(status_placeholder, steps_state)
        
        action_items = extract_action_items(transcript)
        key_decisions = extract_key_decisions(transcript)
        open_questions = extract_questions(transcript)
        steps_state["4. Key Insights & Action Items"] = "done"
        
        # Step 5: Vector Store
        steps_state["5. Vector Database Deployment (RAG)"] = "running"
        update_progress_ui(status_placeholder, steps_state)
        
        build_vector_store(transcript)
        steps_state["5. Vector Database Deployment (RAG)"] = "done"
        update_progress_ui(status_placeholder, steps_state)
        
        # Save results
        st.session_state.results = {
            "title": title,
            "transcript": transcript,
            "summary": summary,
            "action_items": action_items,
            "key_decisions": key_decisions,
            "open_questions": open_questions,
        }
        st.session_state.processing = False
        st.session_state.chat_history = []
        
        # Cleanup temporary files if uploaded
        if source.startswith(os.path.join("downloads", "temp")):
            try:
                os.remove(source)
            except Exception:
                pass
                
        st.rerun()
        
    except Exception as e:
        st.session_state.processing = False
        st.error(f"An error occurred during pipeline execution: {str(e)}")
        if st.button("Return to Input Control Center"):
            st.rerun()

elif st.session_state.results is None:
    # ─── Landing & Input State ───
    st.markdown(
        """
        <div style="text-align: center; margin-top: 15px; margin-bottom: 25px;">
            <h1 style="font-size: 2.8rem; font-weight: 800; letter-spacing: -1px; margin-bottom: 10px; line-height: 1.15;">
                Turn meetings and videos into <span style="color: #F5A623;">structured intelligence</span>
            </h1>
            <p style="font-size: 1.1rem; color: #A1A1AA; max-width: 650px; margin: 0 auto; line-height: 1.5;">
                Upload recordings or paste YouTube links. Get professional summaries, extract action items, and query your content interactively.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    col_l, col_c, col_r = st.columns([1, 3, 1])
    with col_c:
        # Check API Keys
        mistral_ok = bool(os.getenv("MISTRAL_API_KEY"))
        sarvam_ok = bool(os.getenv("SARVAM_API_KEY"))
        
        if not mistral_ok:
            st.warning("⚠️ MISTRAL_API_KEY is missing from your .env file. Summarization and RAG chat will not function.")
            
        # Display uploader & URL tabs inside stTabs styled container
        input_tabs = st.tabs(["🔗 YouTube URL", "📁 Upload Local File"])
        source_path = None
        
        with input_tabs[0]:
            youtube_url = st.text_input("YouTube Video URL", placeholder="https://www.youtube.com/watch?v=...")
            if youtube_url:
                source_path = youtube_url.strip()
                
        with input_tabs[1]:
            uploaded_file = st.file_uploader("Upload audio/video file", type=["mp4", "mp3", "wav", "m4a"])
            if uploaded_file:
                # Save file
                temp_dir = os.path.join("downloads", "temp")
                os.makedirs(temp_dir, exist_ok=True)
                temp_filepath = os.path.join(temp_dir, uploaded_file.name)
                with open(temp_filepath, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                source_path = temp_filepath
        
        # Engine details / Lang select
        st.markdown("<p style='font-size: 0.9rem; color: #FAFAFA; font-weight: 500; margin-bottom: 5px; margin-top: 15px;'>Language & Transcription Engine</p>", unsafe_allow_html=True)
        language_selection = st.radio(
            "Language Selector",
            options=[
                "English (Local Whisper model on CPU)", 
                "Hinglish (Sarvam AI Cloud STT API - translates to English)"
            ],
            index=0,
            label_visibility="collapsed"
        )
        lang_code = "english" if "English" in language_selection else "hinglish"
        
        if lang_code == "hinglish" and not sarvam_ok:
            st.error("❌ SARVAM_API_KEY is not set. Hinglish engine cannot be used.")
            
        st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
        
        # Analyze Button
        st.markdown("<div class='accent-btn'>", unsafe_allow_html=True)
        submit_btn = st.button("Analyze Video & Build Workspace", disabled=not mistral_ok)
        st.markdown("</div>", unsafe_allow_html=True)
        
        if submit_btn:
            if not source_path:
                st.error("Please enter a valid YouTube link or upload a local file.")
            elif lang_code == "hinglish" and not sarvam_ok:
                st.error("Please add your SARVAM_API_KEY to run Hinglish transcription.")
            else:
                st.session_state.pipeline_source = source_path
                st.session_state.pipeline_lang = lang_code
                st.session_state.processing = True
                st.rerun()

else:
    # ─── Workspace Dashboard State ───
    res = st.session_state.results
    
    # Workspace Navbar Actions Row
    col_nav_title, col_nav_btn = st.columns([6.2, 1.2])
    with col_nav_title:
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; min-height: 42px; background: #18181B; border: 1px solid #27272A; border-radius: 8px; padding: 0 15px; height: 100%;">
                <span class="badge-amber" style="white-space: nowrap;">Current Session</span>
                <span style="font-weight: 600; color: #FAFAFA; font-size: 0.95rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">{res['title']}</span>
            </div>
            """,
            unsafe_allow_html=True
        )
    with col_nav_btn:
        if st.button("Reset Video", use_container_width=True):
            st.session_state.results = None
            st.session_state.chat_history = []
            st.rerun()
            
    st.markdown("<div style='height: 5px;'></div>", unsafe_allow_html=True)
    
    # Two-Column Dashboard Layout
    col_doc, col_workspace = st.columns([5, 5])
    
    with col_doc:
        st.markdown("<h3 style='margin-bottom: 15px;'>📄 Document Reader</h3>", unsafe_allow_html=True)
        
        # Display transcript in Notion style
        st.markdown(
            f"""
            <div style='background-color: #18181B; border: 1px solid #27272A; border-radius: 12px; padding: 24px; max-height: 650px; overflow-y: auto; font-size: 0.95rem; line-height: 1.7; color: #FAFAFA; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);'>
                <h2 style='margin-top: 0; margin-bottom: 20px; color: #F5A623; font-size: 1.4rem; border-bottom: 1px solid rgba(39, 39, 42, 0.6); padding-bottom: 12px;'>{res['title']}</h2>
                <div style='white-space: pre-wrap;'>{res['transcript']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_workspace:
        st.markdown("<h3 style='margin-bottom: 15px;'>⚡ Workspace Console</h3>", unsafe_allow_html=True)
        
        tabs = st.tabs(["📋 Summary", "✅ Action Items", "🔑 Decisions", "❓ Questions", "💬 Chat with Video"])
        
        with tabs[0]:
            st.markdown("#### Executive Summary")
            st.markdown(res["summary"])
            
        with tabs[1]:
            st.markdown("#### Action Items")
            st.markdown(res["action_items"])
            
        with tabs[2]:
            st.markdown("#### Key Decisions")
            st.markdown(res["key_decisions"])
            
        with tabs[3]:
            st.markdown("#### Open & Unresolved Questions")
            st.markdown(res["open_questions"])
            
        with tabs[4]:
            st.markdown("#### Chatbot Assistant")
            
            # Message history container
            chat_container = st.container()
            with chat_container:
                if not st.session_state.chat_history:
                    st.info("Ask any questions about the meeting or video above. The assistant will answer based only on the transcript.")
                for message in st.session_state.chat_history:
                    with st.chat_message(message["role"]):
                        st.markdown(message["content"])
            
            # Chat Input Form
            if prompt := st.chat_input("Ask a question about this meeting..."):
                # Append user query
                st.session_state.chat_history.append({"role": "user", "content": prompt})
                
                # Fetch RAG Response
                with st.spinner("Generating answer..."):
                    try:
                        chain = get_custom_rag_chain()
                        answer = chain.invoke(prompt)
                    except Exception as e:
                        answer = f"Could not retrieve answer: {str(e)}"
                
                # Append assistant query
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
                st.rerun()
