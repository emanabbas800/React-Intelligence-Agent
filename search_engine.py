import os
import re
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from duckduckgo_search import DDGS
import wikipedia
import arxiv
import requests
from datetime import datetime

# Load environment variables
load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="Eman's ReAct Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    /* Main background gradient */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Title styling */
    .main-title {
        text-align: center;
        color: white;
        font-size: 3rem;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        margin-bottom: 1rem;
        padding: 1rem;
        background: rgba(255,255,255,0.1);
        border-radius: 15px;
        backdrop-filter: blur(10px);
    }
    
    /* Subtitle styling */
    .subtitle {
        text-align: center;
        color: #f0f0f0;
        font-size: 1.2rem;
        margin-bottom: 0.5rem;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: rgba(255,255,255,0.95);
    }
    
    /* FORCE Remove Black Background */
.streamlit-expanderHeader,
div.streamlit-expanderHeader,
[class*="expanderHeader"],
.st-emotion-cache-1h9usn1,
.st-emotion-cache-p5msec,
details summary {
    background: transparent !important;
    background-color: transparent !important;
}

.streamlit-expanderContent,
div.streamlit-expanderContent,
[class*="expanderContent"],
[data-testid="stExpanderDetails"] {
    background: transparent !important;
    background-color: transparent !important;
}
            
            
    
/* COMPLETE FIX header- All black areas removed */
html, body {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    margin: 0 !important;
    padding: 0 !important;
}

/* All Streamlit containers */
[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
[data-testid="stToolbar"],

.main,
header,
footer {
    background: transparent !important;
}

/* Force gradient on everything */
.stApp, .stApp > header, .stApp > footer {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
}

/* Streamlit footer specific */
footer {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
}

footer > div {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
}

/* Bottom area fix */
.main > div:last-child {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
}

/* Viewport fix */
#root {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
}

/* iframe fix (if any) */
iframe {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
}  
            


/* EXACT FOOTER FIX - Fixed background */
html {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    background-attachment: fixed !important;
}

.stBottom,
.st-emotion-cache-1p2n2i4,
.e1td4qo62,
section > div.stBottom {
    background: transparent !important;  /* ⬅️ Just transparent */
}

.stBottom > div,
.stBottom > div > div {
    background: transparent !important;
}

 
    
    /* Chat message styling */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.95) !important; 
        border-radius: 15px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
            
      /* Default chat message text black */
.stChatMessage {
    color: #000000 !important;
}

.stChatMessage p,
.stChatMessage div {
    color: #000000 !important;
}

/* Final answer box override - text white */
.final-answer-box,
.final-answer-box * {
    color: white !important;
}

.final-answer-box .answer-content,
.final-answer-box h3,
.final-answer-box .timestamp {
    color: white !important;
}

/* Links blue for visibility */
.stChatMessage a {
    color: #0066cc !important;
}
            
   /* Chat Icons - Gradient background SQUARE */
.stChatMessage [data-testid="chatAvatarIcon"] {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    border-radius: 10px !important;  /* ⬅️ ROUNDED SQUARE */
    padding: 0.5rem !important;
}

[data-testid="stChatMessageAvatarUser"],
[data-testid="stChatMessageAvatarAssistant"] {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    border-radius: 10px !important;  /* ⬅️ ROUNDED SQUARE */
}

.stChatMessage > div:first-child {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    border-radius: 10px !important;  /* ⬅️ ROUNDED SQUARE */
    padding: 0.3rem !important;
}
    
    /* Tool badge styling */
    .tool-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        margin: 0.2rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: bold;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Stats box */
    .stats-box {
        background: rgba(200,180,255,0.9);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Clear chat button styling */
    .clear-chat-btn {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5253 100%);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        cursor: pointer;
        width: 100%;
        font-weight: bold;
        margin-top: 1rem;
    }
    .clear-chat-btn:hover {
        background: linear-gradient(135deg, #ee5253 0%, #ff6b6b 100%);
    }
    
    /* Final Answer Box Styling - Single box */
    .final-answer-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        border-left: 5px solid #ffd700;
        animation: slideIn 0.5s ease-in-out;
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .final-answer-box h3 {
        margin: 0 0 1rem 0;
        color: white;
        font-size: 1.3rem;
        border-bottom: 2px solid rgba(255,255,255,0.3);
        padding-bottom: 0.5rem;
    }
    
    .final-answer-box .answer-content {
        font-size: 1.1rem;
        line-height: 1.6;
        color: white;
    }
    
    .final-answer-box .timestamp {
        margin-top: 1rem;
        font-size: 0.8rem;
        opacity: 0.8;
        text-align: right;
        color: white;
    }
    
    /* Reasoning step header styling */
    .reasoning-header {
        color: white !important;
        font-weight: bold;
            
    
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state for chat history
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'total_queries' not in st.session_state:
    st.session_state.total_queries = 0

# Title and Description
st.markdown('<h1 class="main-title">🧠 Advanced ReAct Intelligence Agent</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Reasoning + Acting Framework with 5 Powerful Research Tools</p>', unsafe_allow_html=True)

# Sidebar Configuration
st.sidebar.markdown("### ⚙️ Configuration Panel")
st.sidebar.markdown("---")

# API Key Input
api_key = st.sidebar.text_input(
    "🔑 Groq API Key",
    type="password",
    help="Enter your Groq API key or set GROQ_API_KEY in .env file"
) or os.getenv("GROQ_API_KEY", "")

# Model Selection
st.sidebar.markdown("### 🤖 Model Selection")
model_name = st.sidebar.selectbox(
    "Choose AI Model",
    [
        "llama-3.3-70b-versatile",
        "openai/gpt-oss-120b",
        "qwen/qwen3-32b",
        "llama-3.1-8b-instant",
        "meta-llama/llama-4-scout-17b-16e-instruct",
    ],
    index=0,
    help="Select the language model for reasoning"
)

# Model Features Display
model_features = {
    "llama-3.3-70b-versatile": {
        "icon": "🦙",
        "speed": "280 T/S",
        "quality": "⭐⭐⭐⭐⭐",
        "best_for": "Complex Reasoning",
        "context": "131K tokens"
    },
    "openai/gpt-oss-120b": {
        "icon": "🚀",
        "speed": "500 T/S",
        "quality": "⭐⭐⭐⭐⭐",
        "best_for": "Fastest + Smart",
        "context": "131K tokens"
    },
    "meta-llama/llama-4-scout-17b-16e-instruct": {
        "icon": "🔬",
        "speed": "750 T/S",
        "quality": "⭐⭐⭐⭐",
        "best_for": "Latest Technology",
        "context": "131K tokens"
    },
    "qwen/qwen3-32b": {
        "icon": "⚡",
        "speed": "400 T/S",
        "quality": "⭐⭐⭐⭐",
        "best_for": "Balanced Performance",
        "context": "131K tokens"
    },
    "llama-3.1-8b-instant": {
        "icon": "⚡",
        "speed": "560 T/S",
        "quality": "⭐⭐⭐",
        "best_for": "Ultra Fast",
        "context": "131K tokens"
    }
}

# Display selected model features
if model_name in model_features:
    features = model_features[model_name]
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Selected Model Info")
    st.sidebar.markdown(f"""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 1rem; 
                border-radius: 10px; 
                color: white;
                margin: 0.5rem 0;'>
        <h3 style='margin:0; font-size: 1.1rem;'>{features['icon']} {model_name.split('/')[-1]}</h3>
        <hr style='margin: 0.5rem 0; border-color: rgba(255,255,255,0.3);'>
        <p style='margin: 0.3rem 0;'><b>⚡ Speed:</b> {features['speed']}</p>
        <p style='margin: 0.3rem 0;'><b>💎 Quality:</b> {features['quality']}</p>
        <p style='margin: 0.3rem 0;'><b>🎯 Best For:</b> {features['best_for']}</p>
        <p style='margin: 0.3rem 0;'><b>📝 Context:</b> {features['context']}</p>
    </div>
    """, unsafe_allow_html=True)

st.sidebar.markdown("---")
# Reasoning Steps
st.sidebar.markdown("### 🔄 Reasoning Configuration")
max_steps = st.sidebar.slider(
    "Maximum Reasoning Steps",
    min_value=1,
    max_value=10,
    value=5,
    help="Maximum number of reasoning iterations"
)

# Temperature Control
temperature = st.sidebar.slider(
    "Model Temperature",
    min_value=0.0,
    max_value=1.0,
    value=0.2,
    step=0.1,
    help="Controls randomness in responses (lower = more focused)"
)

st.sidebar.markdown("---")
# Tool Selection
st.sidebar.markdown("### 🛠️ Available Tools")
st.sidebar.markdown("""
<div class="tool-badge">🌐 Web Search</div>
<div class="tool-badge">📚 Wikipedia</div>
<div class="tool-badge">📄 ArXiv Papers</div>
<div class="tool-badge">📰 News API</div>
<div class="tool-badge">🧮 Calculator</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Session Statistics")
st.sidebar.metric("Total Queries", st.session_state.total_queries)

# Clear Chat History Button
if st.sidebar.button("🗑️ Clear Chat History", use_container_width=True):
    st.session_state.messages = []
    st.session_state.total_queries = 0
    st.rerun()

st.sidebar.markdown("---")

# Information Section
with st.sidebar.expander("ℹ️ About ReAct Framework"):
    st.markdown("""
    **ReAct** combines **Reasoning** and **Acting**:
    
    1. **Think**: Agent analyzes the problem
    2. **Act**: Agent selects and uses tools
    3. **Observe**: Agent processes results
    4. **Conclude**: Agent provides final answer
    
    This iterative process allows for complex reasoning and multi-step problem solving.
    """)

# Main Content Area
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    st.markdown("""
    <div class="stats-box">
    <h3 style="text-align: center; color: #667eea;">How It Works</h3>
    <p style="text-align: center;">
    The agent uses a sophisticated reasoning loop to break down complex questions,
    intelligently select appropriate tools, and synthesize information from multiple sources
    to provide comprehensive answers.
    </p>
    </div>
    """, unsafe_allow_html=True)

# Tool Functions
def tool_web_search(query: str, max_results: int = 5) -> str:
    """Search the web using DuckDuckGo"""
    try:
        with DDGS() as ddg:
            results = ddg.text(query, region="wt-wt", max_results=max_results)
            lines = []
            for idx, r in enumerate(results, 1):
                title = r.get("title", "No title")
                link = r.get("href", "")
                body = r.get("body", "")
                lines.append(f"{idx}. **{title}**\n   🔗 {link}\n   {body}\n")
            return "\n".join(lines) if lines else "No results found."
    except Exception as e:
        return f"Web search error: {str(e)}"

def tool_wikipedia(query: str, sentences: int = 3) -> str:
    """Search Wikipedia for information"""
    try:
        wikipedia.set_lang("en")
        pages = wikipedia.search(query, results=1)
        if not pages:
            return "No Wikipedia page found."
        
        page = wikipedia.page(pages[0], auto_suggest=False)
        summary = wikipedia.summary(pages[0], sentences=sentences)
        
        return f"📚 **Wikipedia: {page.title}**\n🔗 {page.url}\n\n{summary}"
    except wikipedia.exceptions.DisambiguationError as e:
        return f"Wikipedia: Multiple results found. Please be more specific. Options: {', '.join(e.options[:5])}"
    except Exception as e:
        return f"Wikipedia error: {str(e)}"

def tool_arxiv(query: str) -> str:
    """Search ArXiv for research papers"""
    try:
        search = arxiv.Search(
            query=query,
            max_results=2,
            sort_by=arxiv.SortCriterion.Relevance
        )
        results = list(search.results())
        
        if not results:
            return "No ArXiv papers found."
        
        output = []
        for idx, paper in enumerate(results, 1):
            snippet = (paper.summary or "").replace("\n", " ")[:350]
            authors = ", ".join([a.name for a in paper.authors[:3]])
            output.append(
                f"{idx}. **{paper.title}**\n"
                f"   👥 Authors: {authors}\n"
                f"   📅 Published: {paper.published.strftime('%Y-%m-%d')}\n"
                f"   🔗 {paper.entry_id}\n"
                f"   📝 {snippet}...\n"
            )
        
        return "📄 **ArXiv Research Papers:**\n\n" + "\n".join(output)
    except Exception as e:
        return f"ArXiv error: {str(e)}"

def tool_news_search(query: str) -> str:
    """Search for recent news articles"""
    try:
        with DDGS() as ddg:
            results = ddg.news(query, max_results=5)
            lines = []
            for idx, r in enumerate(results, 1):
                title = r.get("title", "No title")
                source = r.get("source", "Unknown")
                date = r.get("date", "")
                url = r.get("url", "")
                body = r.get("body", "")
                
                lines.append(
                    f"{idx}. **{title}**\n"
                    f"   📰 Source: {source}\n"
                    f"   📅 Date: {date}\n"
                    f"   🔗 {url}\n"
                    f"   {body}\n"
                )
            return "📰 **Recent News:**\n\n" + "\n".join(lines) if lines else "No news found."
    except Exception as e:
        return f"News search error: {str(e)}"

def tool_calculator(expression: str) -> str:
    """Perform mathematical calculations"""
    try:
        allowed_chars = set("0123456789+-*/(). ")
        if not all(c in allowed_chars for c in expression):
            return "Invalid characters in mathematical expression."
        
        result = eval(expression, {"__builtins__": {}}, {})
        return f"🧮 **Calculation Result:**\n{expression} = {result}"
    except Exception as e:
        return f"Calculator error: {str(e)}"

# Enhanced System Prompt
SYSTEM_PROMPT = """You are an advanced AI research assistant with access to 5 powerful tools. Your goal is to answer user questions through systematic reasoning and intelligent tool usage.

**Available Tools:**
1. **WebSearch** - Search the internet for current information, facts, and general knowledge
2. **Wikipedia** - Access detailed encyclopedia articles on any topic
3. **ArXiv** - Find and read scientific research papers and academic publications
4. **NewsSearch** - Get the latest news articles and current events
5. **Calculator** - Perform mathematical calculations and solve numerical problems

**Reasoning Framework (ReAct):**

You must follow this exact format for each reasoning step:

**Thought:** Analyze what information you need and which tool would be most appropriate.

**Action:** Choose ONE tool from: WebSearch, Wikipedia, ArXiv, NewsSearch, or Calculator

**Action Input:** Provide the specific query or input for the chosen tool.

After each action, you will receive an **Observation** with the tool's result.

**Important Guidelines:**
- Use multiple tools if needed to gather comprehensive information
- Combine information from different sources for better answers
- Think step-by-step and be systematic in your approach
- For calculations, use the Calculator tool
- For current events, prefer NewsSearch or WebSearch
- For academic topics, use Wikipedia or ArXiv
- When you have enough information, conclude with a clear answer

**When you're ready to answer, write:**
Final Answer: [Your comprehensive, well-structured answer based on all observations]

Remember: Think carefully, choose the right tools, and provide accurate, helpful answers.
"""

# Regular expressions for parsing
ACTION_RE = re.compile(r"^Action:\s*(WebSearch|Wikipedia|ArXiv|NewsSearch|Calculator)", re.I | re.M)
INPUT_RE = re.compile(r"^Action Input:\s*(.+)", re.I | re.M)

def advanced_react_agent(client, model: str, question: str, max_iterations: int = 5, temp: float = 0.2):
    """
    Run the ReAct reasoning loop with enhanced tool integration
    """
    transcript = [f"🔍 **User Question:** {question}\n"]
    observation = None
    
    reasoning_steps = []  # Store reasoning steps for display
    
    for step in range(1, max_iterations + 1):
        # Build conversation context
        context = SYSTEM_PROMPT + "\n\n" + "\n".join(transcript)
        
        if observation:
            context += f"\n\n**Observation:** {observation}\n"
        
        # Call the LLM
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": context}
                ],
                temperature=temp,
                max_tokens=1024
            )
            
            text = response.choices[0].message.content or ""
            reasoning_steps.append(text)  # Store step
            
            # Display reasoning step with custom header
            with st.expander(f"🔍 AI Reasoning Process"):
                st.markdown(f'<div style="color: white;">{text}</div>', unsafe_allow_html=True)
            
            # Check for final answer
            if "Final Answer:" in text:
                final_answer = text.split("Final Answer:", 1)[1].strip()
                return final_answer
            
            # Parse action and input
            action_match = ACTION_RE.search(text)
            input_match = INPUT_RE.search(text)
            
            if not action_match or not input_match:
                return "❌ Could not determine the next step. Please try rephrasing your question."
            
            action = action_match.group(1).strip()
            action_input = input_match.group(1).strip()
            
            # Execute the chosen tool
            if action.lower() == "websearch":
                observation = tool_web_search(action_input)
            elif action.lower() == "wikipedia":
                observation = tool_wikipedia(action_input)
            elif action.lower() == "arxiv":
                observation = tool_arxiv(action_input)
            elif action.lower() == "newssearch":
                observation = tool_news_search(action_input)
            elif action.lower() == "calculator":
                observation = tool_calculator(action_input)
            else:
                observation = f"❌ Unknown tool: {action}"
            
            # Update transcript
            transcript.append(f"**Thought:** I will use {action}.")
            transcript.append(f"**Action:** {action}")
            transcript.append(f"**Action Input:** {action_input}")
            transcript.append(f"**Observation:** {observation}\n")
            
        except Exception as e:
            return f"❌ Error during reasoning: {str(e)}"
    
    # If max steps reached, ask for summary
    try:
        summary_response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "Summarize the research findings clearly and concisely in English. Provide the best possible answer based on available information."
                },
                {"role": "user", "content": "\n".join(transcript)}
            ],
            temperature=temp,
            max_tokens=800
        )
        
        return summary_response.choices[0].message.content
        
    except Exception as e:
        return f"❌ Error generating summary: {str(e)}"

# Function to display final answer in a single box
def display_final_answer_box(answer):
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Clean the answer - remove any extra boxes if present
    clean_answer = answer.replace('<div class="final-answer-box">', '').replace('</div>', '')
    
    st.markdown(f"""
    <div class="final-answer-box">
        <h3>📋 Final Answer</h3>
        <div class="answer-content">{clean_answer}</div>
        <div class="timestamp">⏰ Answered at {current_time}</div>
    </div>
    """, unsafe_allow_html=True)

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="👤" if message["role"] == "user" else "🧠"):
        if message["role"] == "assistant":
            # Display assistant messages in the styled box (single box)
            display_final_answer_box(message["content"])
        else:
            st.markdown(message["content"])

# Chat Interface
st.markdown("---")
st.markdown('<div class="chat-input-section">', unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center; color: white; margin: 0 0 0.5rem 0;'>💬 Ask Your Question</h3>", unsafe_allow_html=True)

query = st.chat_input("Type your question here... (e.g., 'What are the latest developments in quantum computing?')")

if query:
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": query})
    
    # Display user message
    with st.chat_message("user", avatar="👤"):
        st.write(query)
    
    # Check API key
    if not api_key:
        st.error("⚠️ Please provide your Groq API key in the sidebar or set it in your .env file")
    else:
        # Initialize Groq client
        client = Groq(api_key=api_key)
        
        # Show thinking indicator
        with st.chat_message("assistant", avatar="🧠"):
            with st.spinner("🔄 Thinking and researching..."):
                answer = advanced_react_agent(
                    client=client,
                    model=model_name,
                    question=query,
                    max_iterations=max_steps,
                    temp=temperature
                )
            
            # Display final answer in a single box
            display_final_answer_box(answer)
            
            # Add assistant message to history
            st.session_state.messages.append({"role": "assistant", "content": answer})
            st.session_state.total_queries += 1

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: white; padding: 1rem;'>
    <p>👩‍💻 Developed by <strong>Eman Abbas</strong></p>
    <p>Powered by Groq AI • Built with Streamlit</p>
    <p style='font-size: 0.8rem;'>💡 Tip: Ask complex questions that require multiple sources of information for best results</p>
</div>
""", unsafe_allow_html=True)