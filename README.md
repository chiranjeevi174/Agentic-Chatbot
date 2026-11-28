# Agentic-Chatbot — Production LangChain & LangGraph Architecture

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/framework-LangChain%20%7C%20LangGraph-orange.svg)](https://python.langchain.com/)
[![Tests](https://img.shields.io/badge/tests-27%20passed-brightgreen.svg)]()
[![Code Style](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Type Checker](https://img.shields.io/badge/types-pyright-blue.svg)](https://github.com/microsoft/pyright)

A production-grade, stateful conversational agent combining **Streamlit**, **LangChain Expression Language (LCEL)**, **LangGraph cyclical multi-actor graphs**, and **Tavily search** tool invocation.

---

## Architecture Overview

```mermaid
flowchart TD
    User(["User Prompt / Query"]) --> UI["Streamlit UI & Session State"]
    UI --> ThreadMgr["Session Thread Manager & Checkpointer"]
    ThreadMgr --> GB["GraphBuilder: StateGraph"]

    subgraph Workflows ["LangGraph Stateful Workflows"]
        direction TB
        subgraph Basic ["Basic Chatbot"]
            START1(["START"]) --> BNode["BasicChatbotNode<br/>LCEL: ChatPromptTemplate + MessagesPlaceholder + ChatGroq"]
            BNode --> END1(["END"])
        end

        subgraph WebAgent ["Chatbot With Web Agent"]
            START2(["START"]) --> CNode["ChatbotWithToolNode<br/>llm.bind_tools(tavily_search)"]
            CNode --> Router{"route_tools<br/>has tool_calls?"}
            Router -- Yes --> ToolExec["ToolNode<br/>tavily_search tool"]
            ToolExec -- ToolMessage --> CNode
            Router -- No --> END2(["END"])
        end

        subgraph NewsExplorer ["AI News Explorer"]
            START3(["START"]) --> Fetch["fetch_news<br/>Tavily API"]
            Fetch --> Sum["summarize_news<br/>LCEL: RunnableParallel + Prompt + Model + StrOutputParser"]
            Sum --> Save["save_result<br/>Markdown Persistence"]
            Save --> END3(["END"])
        end
    end

    GB --> Workflows
    Workflows --> Output["DisplayResultStreamlit<br/>Message Stream & Expander UI"]
```

---

## Demo & Application Walkthrough

The Streamlit web interface provides an interactive, reactive environment for testing all three agent workflows with built-in statefulness:

### 1. Basic Chatbot Walkthrough
- **Mode Selection:** Select `Basic Chatbot` from the sidebar and pick a Groq model (e.g., `llama-3.3-70b-versatile`).
- **Interaction:** Input conversational prompts. The node constructs a history-aware prompt via `ChatPromptTemplate` and `MessagesPlaceholder`, processes prior exchanges, and streams direct responses.
- **Thread Isolation:** Click **"➕ New Conversation"** in the sidebar at any point to generate a new thread ID, cleanly archiving the active session graph without cross-talk.

### 2. Chatbot With Web (Agentic Tool Calling) Walkthrough
- **Mode Selection:** Select `Chatbot With Web` and provide both Groq and Tavily credentials.
- **Direct Responses:** Prompts that do not require external search (e.g., *"What is recursion?"*) route directly to the model (`route_tools` detects no tool calls) and return an immediate answer.
- **Real-Time Web Search:** Inquiries requiring current knowledge (e.g., *"What were the latest AI announcements this week?"*) trigger `route_tools` &rarr; `ToolNode`. The agent invokes the `@tool tavily_search`, receives a structured `ToolMessage`, synthesizes the findings, and outputs an answer with source citations.
- **Inspect Execution:** Expand the **"🔍 Tool Execution Details"** UI component to review the search query, raw payload, and latency recorded by `AgentLoggingCallbackHandler`.

### 3. AI News Explorer Walkthrough
- **Mode Selection:** Select `AI News Explorer` from the sidebar.
- **Automated Workflow:** Submitting a news prompt initiates the sequential LangGraph pipeline:
  1. `fetch_news`: Queries Tavily for the latest news articles across the specified timeframe.
  2. `summarize_news`: Pipes articles into LCEL `RunnableParallel` with `ChatPromptTemplate` and `StrOutputParser` to generate formatted markdown digests.
  3. `save_result`: Persists the generated brief to `AINews/` (`daily_summary.md`, `weekly_summary.md`, or `monthly_summary.md`).
- **Inspection:** View the rendered markdown report directly in the chat view with source links.

---

## Key Features & Framework Integrations

### 1. LangChain Expression Language (LCEL)
- **ChatPromptTemplate & MessagesPlaceholder**: History-aware prompt structures dynamically injecting system instructions and conversational memory.
- **RunnableParallel & RunnablePassthrough**: Concurrent input pipeline normalization and data passing.
- **RunnableLambda**: Custom callable execution for metadata enrichment and timestamp calculations.
- **StrOutputParser**: Extraction and normalization of structured markdown reports.
- **Pipe Operator (`|`) Composition**: Transparent, declarative runnable composition throughout all nodes and chains.

### 2. Cyclical LangGraph Workflows
- **Stateful Graph Execution**: Typed message state with `add_messages` reducer.
- **Conditional Routing (`route_tools`)**: Dynamically routes between direct responses and the `ToolNode`.
- **Genuine Tool Execution**: Uses `@tool` decorated `tavily_search` without hardcoded mocks.
- **ToolMessage Handling**: Proper `tool_call_id` binding and final answer synthesis.

### 3. Checkpointing & Thread Isolation
- **LangGraph Checkpointing**: Integrated `MemorySaver` checkpointer bound to conversation `thread_id` identifiers.
- **Thread Isolation**: Separate threads maintain isolated message graphs with zero memory leakage.
- **Cross-Rerun History**: Chat history persists across Streamlit reruns. A dedicated **"➕ New Conversation"** button generates a fresh thread identifier and isolates conversational context.

### 4. Callbacks & Observability
- **Custom Logging Callback**: `AgentLoggingCallbackHandler` records LLM latency, token generations, and tool invocations without logging sensitive credentials.
- **Optional LangSmith Integration**: Automatically enables tracing when `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_API_KEY` are provided.

### 5. Security & Credential Validation
- **Strict Pre-Execution Validation**: API keys are validated before model or tool construction, raising informative `ConfigurationError` exceptions.
- **No Secret Leakage**: API keys and tokens are masked (`***XXXX`) in logs and exception strings.

---

## Project Structure

```
AGENTICCHATBOT/
├── .gitignore
├── AINews/                         # Generated AI news digests
│   ├── daily_summary.md
│   ├── monthly_summary.md
│   └── weekly_summary.md
├── evidence/                       # Implementation evidence & audit reports
│   └── langchain/
│       ├── dependency_version_report.txt
│       ├── implementation_excerpts.md
│       ├── pyright_output.txt
│       ├── pytest_output.txt
│       ├── ruff_output.txt
│       ├── terminal_sessions.txt
│       └── traceability_matrix.md
├── scripts/                        # Maintenance & reporting scripts
│   ├── collect_evidence.py
│   └── generate_pdf.py
├── src/
│   ├── __init__.py
│   └── langgraphagenticai/
│       ├── __init__.py
│       ├── main.py
│       ├── LLMS/                   # Groq chat model integration
│       │   ├── __init__.py
│       │   └── groqllm.py
│       ├── callbacks/              # Observability & custom logging callback handler
│       │   ├── __init__.py
│       │   ├── logging_callback.py
│       │   └── observability.py
│       ├── chains/                 # Declarative LCEL chains
│       │   ├── __init__.py
│       │   ├── chat_chain.py       # Conversational LCEL pipeline
│       │   └── news_summary_chain.py # RunnableParallel + StrOutputParser pipeline
│       ├── config/                 # Security, settings & credential validation
│       │   ├── __init__.py
│       │   └── settings.py
│       ├── graph/                  # LangGraph StateGraph builder & conditional router
│       │   ├── __init__.py
│       │   └── graph_builder.py
│       ├── nodes/                  # Workflow nodes
│       │   ├── __init__.py
│       │   ├── ai_news_node.py
│       │   ├── basic_chatbot_node.py
│       │   └── chatbot_with_Tool_node.py
│       ├── state/                  # Typed graph state definitions
│       │   ├── __init__.py
│       │   └── state.py
│       ├── tools/                  # Web search tools (@tool tavily_search)
│       │   ├── __init__.py
│       │   └── search_tool.py
│       └── ui/                     # Streamlit frontend & configuration
│           ├── __init__.py
│           ├── uiconfigfile.ini
│           ├── uiconfigfile.py
│           └── streamlitui/
│               ├── __init__.py
│               ├── display_result.py
│               └── loadui.py
├── tests/                          # 27 deterministic pytest tests (0 paid calls)
│   ├── conftest.py
│   ├── test_checkpoint_isolation.py
│   ├── test_conversation_history.py
│   ├── test_error_handling.py
│   ├── test_lcel_chains.py
│   ├── test_models.py
│   ├── test_prompts.py
│   ├── test_routing.py
│   ├── test_security_config.py
│   ├── test_tool_processing.py
│   └── test_tools.py
├── app.py                          # Streamlit application entry point
├── LangChain_Implementation_Evidence.pdf # Comprehensive executive evidence report
├── pyproject.toml                  # Modern Python project configuration
├── pyrightconfig.json              # Pyright static typing configuration
├── requirements.lock               # Frozen environment lockfile
└── requirements.txt                # Pinned production dependencies
```

---

## Installation & Setup

### Prerequisites
- Python 3.10+
- (For Live Inference) Groq API Key: [console.groq.com/keys](https://console.groq.com/keys)
- (For Web Search & News) Tavily API Key: [app.tavily.com](https://app.tavily.com)

> **Note on API Keys:** The test suite runs 100% deterministically using fake models with zero API dependencies and $0 cost. API credentials are only required for live model interactions in the Streamlit UI or live web browsing. Credentials can be supplied either via environment variables or entered directly in the Streamlit sidebar.

### Windows Installation

```cmd
# 1. Clone the repository
git clone https://github.com/chiranjeevi174/Agentic-Chatbot.git
cd Agentic-Chatbot

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install pinned dependencies
pip install -r requirements.txt
```

### Linux / macOS Installation

```bash
# 1. Clone the repository
git clone https://github.com/chiranjeevi174/Agentic-Chatbot.git
cd Agentic-Chatbot

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install pinned dependencies
pip install -r requirements.txt
```

### API Credentials Configuration

API credentials can be supplied using either of the following two methods:

#### Method A: Streamlit UI Sidebar (Recommended)
Launch the application and enter your API keys directly into the password-masked inputs in the sidebar. Keys remain securely stored in session memory and are never written to disk or printed.

#### Method B: Environment Variables
Alternatively, configure keys in your shell environment prior to launching the application:

**Windows (PowerShell):**
```powershell
$env:GROQ_API_KEY="gsk_..."
$env:TAVILY_API_KEY="tvly-..."

# Optional LangSmith Tracing
$env:LANGCHAIN_TRACING_V2="true"
$env:LANGCHAIN_API_KEY="lsv2_..."
$env:LANGCHAIN_PROJECT="Agentic-Chatbot"
```

**Windows (Command Prompt):**
```cmd
set GROQ_API_KEY=gsk_...
set TAVILY_API_KEY=tvly-...
```

**Linux / macOS (Bash / Zsh):**
```bash
export GROQ_API_KEY="gsk_..."
export TAVILY_API_KEY="tvly-..."

# Optional LangSmith Tracing
export LANGCHAIN_TRACING_V2="true"
export LANGCHAIN_API_KEY="lsv2_..."
export LANGCHAIN_PROJECT="Agentic-Chatbot"
```

---

## Running the Application

Launch the Streamlit app:

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`.

### Use Cases Available in the UI:
1. **Basic Chatbot**: Conversational assistant using LCEL prompt composition and Groq LLM.
2. **Chatbot With Web**: Multi-actor agent that evaluates questions, invokes `tavily_search` via `ToolNode` when external facts are needed, and synthesizes answers with source citations.
3. **AI News Explorer**: Sequential graph pipeline that fetches breaking AI news, generates structured markdown summaries via LCEL `RunnableParallel` & `StrOutputParser`, and saves reports to `./AINews/`.

---

## Quality & Verification

All quality checks and tests can be executed locally without paid API calls:

```bash
# 1. Run deterministic test suite (27 tests)
python -m pytest -v

# 2. Run Ruff linter and code style check
ruff check .

# 3. Run Pyright static type checker
npx pyright
```

---

## Verification Summary

| Category | Target | Result | Status |
|---|---|---|---|
| **Pytest Suite** | 27 tests across 10 modules | 27 passed (100%) | ✅ Verified |
| **Ruff Linter** | All files (`src`, `tests`, `app.py`) | 0 errors | ✅ Verified |
| **Pyright Typing** | Strict basic check across codebase | 0 errors, 0 warnings | ✅ Verified |
| **Checkpoint Isolation** | Multi-thread memory isolation | Zero message leakage | ✅ Verified |
| **Tool Execution** | Tavily search tool + ToolMessage | Full agent loop verified | ✅ Verified |
