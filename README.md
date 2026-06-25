# UET University Assistant — Full-Stack App

A FastAPI backend + Streamlit frontend around a LangChain ReAct agent with two tools —
RAG over UET's Rules & Regulations PDF, and a fee calculator — guarded by input/PII checks,
traced via LangSmith, with per-session conversation memory.

## Demo
![UET University Assistant UI](docs/streamlit_ui_screenshot.png)


## Tech Stack
- LangChain (ReAct agent, RAG, buffer memory)
- Groq (free, hosted Llama 3.1 8B Instant)
- FAISS (vector store)
- HuggingFace sentence-transformers (local embeddings)
- FastAPI (backend API)
- Streamlit (frontend UI)
- LangSmith (tracing)

## Project Structure
```
uet_assistant/
├── backend/
│   ├── main.py          # FastAPI app - /chat and /health endpoints
│   ├── agent.py          # builds LLM, tools, prompt, per-session AgentExecutor
│   ├── tools.py           # RAG tool + fee calculator tool
│   ├── rag.py             # PDF loading, chunking, embeddings, vector store
│   ├── guardrails.py       # input safety check + PII redaction
│   └── config.py          # env vars, CORS settings
├── frontend/
│   └── streamlit_app.py   # chat UI + sidebar fee calculator
├── .streamlit/
│   └── config.toml        # Streamlit color theme
├── .env.example
├── requirements.txt
└── README.md
```

## Setup
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill in your real `GROQ_API_KEY` and `LANGCHAIN_API_KEY`
3. Place your UET PDF in the `backend/` folder (or set `PDF_PATH` in `.env` to its location)
4. Start the backend: `cd backend && uvicorn main:app --reload --port 8000`
5. In a second terminal, start the frontend: `cd frontend && streamlit run streamlit_app.py`
6. Open the URL Streamlit prints (usually `http://localhost:8501`)

## API Endpoints
| Method | Path | Body | Description |
|---|---|---|---|
| GET | `/health` | – | Health check |
| POST | `/chat` | `{"session_id": str, "message": str}` | Send a message, get the agent's reply |

## Notes
- Each browser session gets its own conversation memory (keyed by a UUID generated client-side
  in `streamlit_app.py`). This matters because the original notebook only ever had one user —
  a real web app needs to keep different visitors' conversations separate.
- The vector store and embeddings model are built once when the backend starts, not on every request.
- Guardrails (`guardrails.py`) run before a message reaches the agent or gets traced to LangSmith.
- `fee_calculator` numbers come straight from the PDF's fee tables; the 5% advance-tax note assumes
  a tax non-filer per the Finance Act 2020 clause — verify with the university for an official figure.
