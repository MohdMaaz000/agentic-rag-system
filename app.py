"""Streamlit web UI for Agentic RAG"""
import os
import sqlite3
import uuid
import logging
from pathlib import Path
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# Import agent
from importlib.util import spec_from_file_location, module_from_spec
spec = spec_from_file_location("production_no_rg", Path("6-production-no-ripgrep.py"))
production_no_rg = module_from_spec(spec)
spec.loader.exec_module(production_no_rg)

agent = production_no_rg.agent
UsageLimits = production_no_rg.UsageLimits

logger = logging.getLogger(__name__)

# ──── Database ────
DB_PATH = Path("conversations.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY,
            session_id TEXT,
            role TEXT,
            content TEXT,
            created_at TIMESTAMP
        )
    """)
    conn.commit()
    return conn

conn = init_db()

# ──── UI ────
st.set_page_config(page_title="Agentic RAG", layout="wide", initial_sidebar_state="collapsed")

st.markdown("# 🧠 Agentic RAG Portal")
st.markdown("_Ask questions about Nimbus Labs documentation_")

# Session management
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8]

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
with st.container(height=400):
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# Input
if user_input := st.chat_input("Ask about billing, incidents, architecture..."):
    # Save to DB
    conn.execute(
        "INSERT INTO messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
        (st.session_state.session_id, "user", user_input, datetime.now())
    )
    conn.commit()
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Get response
    with st.spinner("Thinking..."):
        try:
            result = agent.run_sync(
                user_input,
                usage_limits=UsageLimits(request_limit=15)
            )
            answer = result.output
            
            # Format with citations
            response = f"**Answer:**\n{answer.answer}\n\n"
            if answer.citations:
                response += "**📚 Sources:**\n"
                for c in answer.citations:
                    response += f"- `{c.file}`:\n  > {c.quote}\n"
            
            # Save to DB
            conn.execute(
                "INSERT INTO messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                (st.session_state.session_id, "assistant", response, datetime.now())
            )
            conn.commit()
            
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()
        except Exception as e:
            st.error(f"Error: {str(e)}")
            logger.exception("Agent error")

# Sidebar
with st.sidebar:
    st.markdown("### 📚 About")
    st.markdown("Agentic RAG system powered by Pydantic-AI")
    st.markdown("No ripgrep dependency — runs anywhere")
    
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.markdown(f"**Session:** {st.session_state.session_id}")
