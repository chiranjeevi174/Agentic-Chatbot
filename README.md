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
├── src/
│   └── langgraphagenticai/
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
│       │   └── graph_builder.py
│       ├── LLMS/                   # Groq chat model integration
│       │   └── groqllm.py
│       ├── nodes/                  # Workflow nodes
│       │   ├── basic_chatbot_node.py
│       │   ├── chatbot_with_Tool_node.py
│       │   └── ai_news_node.py
│       ├── state/                  # Typed graph state definitions
│       │   └── state.py
│       ├── tools/                  # Web search tools (@tool tavily_search)
│       │   └── search_tool.py
│       └── ui/                     # Streamlit frontend & configuration
│           ├── streamlitui/
│           │   ├── display_result.py
│           │   └── loadui.py
│           ├── uiconfigfile.ini
│           └── uiconfigfile.py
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
│   └── tests_tools.py
├── evidence/                       # Implementation evidence & verification artifacts
│   └── langchain/
│       ├── implementation_excerpts.md
│       ├── test_execution_report.txt
│       ├── linter_report.txt
│       ├── typecheck_report.txt
│       └── traceability_matrix.md
├── app.py                          # Streamlit application entry point
├── pyproject.toml                  # Modern Python project configuration
├── pyrightconfig.json              # Pyright static typing configuration
├── requirements.txt                # Pinned production dependencies
├── requirements.lock               # Frozen environment lockfile
└── LangChain_Implementation_Evidence.pdf # Comprehensive executive evidence report
```

---

## Installation & Setup

### Prerequisites
- Python 3.10+
- (Optional) Groq API Key: [console.groq.com/keys](https://console.groq.com/keys)
- (Optional) Tavily API Key: [app.tavily.com](https://app.tavily.com)

### 1. Clone & Set Up Virtual Environment

```bash
git clone <repo-url>
cd AGENTICCHATBOT

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate   # Windows
# source venv/bin/activate # Linux / macOS
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Variables (Optional)

You can pass credentials directly via the Streamlit UI sidebar, or configure them as environment variables:

```bash
# Windows PowerShell
$env:GROQ_API_KEY="gsk_..."
$env:TAVILY_API_KEY="tvly-..."

# Optional LangSmith Tracing
$env:LANGCHAIN_TRACING_V2="true"
$env:LANGCHAIN_API_KEY="lsv2_..."
$env:LANGCHAIN_PROJECT="Agentic-Chatbot"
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
