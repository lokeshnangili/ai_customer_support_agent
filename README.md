# AI Customer Support Agent

A support agent for a demo online shop. It tracks orders, answers policy questions and cancels orders only after human approval.

## Features
- Order lookup from a SQLite database using LLM tool calling
- RAG over shop policies with ChromaDB
- Conversation memory with LangGraph
- Human approval before cancelling an order
- FastAPI backend and Streamlit chat UI
- Runs with Docker Compose

## Tech stack
Python, FastAPI, LangGraph, ChromaDB, SQLite, Streamlit, Docker, Groq API (openai/gpt-oss-120b)

## Architecture
```
Streamlit -> FastAPI -> LangGraph agent -> SQLite (orders)
                                        -> ChromaDB (policies)
```

## How to run
1. Install Docker Desktop.
2. Create a `.env` file containing `GROQ_API_KEY=your_key`
3. Run `docker compose up --build`
4. Open http://localhost:8501

## Try asking
- Where is my order 101?
- Can I return my shoes?
- Please cancel my order 103.

## Limitations
This is a learning demo with sample data. It has no login, everyone shares one conversation, and chat memory is lost on restart.
**Live demo:** https://aicustomersupportagent-n2m2udz5a72ejbsaefyrtv.streamlit.app