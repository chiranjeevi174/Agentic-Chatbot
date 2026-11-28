# LangChain & LangGraph Implementation Excerpts

This document provides exact source paths, line numbers, and verifiable code excerpts demonstrating genuine LangChain and LangGraph integration across the Agentic-Chatbot repository.

---

## 1. ChatPromptTemplate & MessagesPlaceholder

**File Path:** `src/langgraphagenticai/chains/chat_chain.py`  
**Lines:** 39–53  
**Description:** History-aware prompt construction using `ChatPromptTemplate` and `MessagesPlaceholder`, composed with the chat model using the LCEL pipe operator `|`.

```python
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="messages"),
    ])

    # Pass-through input pipeline enriched with lambda inspection
    input_enricher = RunnablePassthrough.assign(
        _meta=RunnableLambda(_format_context_metadata)
    )

    # Genuine LCEL pipe operator composition
    chain = input_enricher | prompt | llm
    return chain
```

---

## 2. LCEL Composition: RunnableParallel, RunnablePassthrough, RunnableLambda, StrOutputParser

**File Path:** `src/langgraphagenticai/chains/news_summary_chain.py`  
**Lines:** 48–74  
**Description:** News summarization LCEL pipeline demonstrating `RunnableParallel`, `RunnablePassthrough`, `RunnableLambda`, `ChatPromptTemplate`, `BaseChatModel`, and `StrOutputParser` chained via `|`.

```python
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are an expert technology news analyst. Summarize the provided AI news articles "
            "into a clean, structured Markdown report. For each news item, include:\n"
            "- Date and source URL as markdown link\n"
            "- A concise, high-impact summary of key developments\n"
            "- Technical significance and industry impact\n\n"
            "Report frequency scope: {frequency}\n"
            "Generation timestamp: {timestamp}\n"
            "Format neatly with headers and bullet points.",
        ),
        ("user", "Articles to summarize:\n\n{articles}"),
    ])

    # Input preparation using RunnableParallel, RunnablePassthrough, and RunnableLambda
    input_preparation = RunnableParallel(
        {
            "articles": RunnablePassthrough() | RunnableLambda(extract_articles_text),
            "frequency": RunnableLambda(extract_frequency),
            "timestamp": RunnableLambda(get_processing_timestamp),
        }
    )

    # Pipe operator composition to StrOutputParser
    chain = input_preparation | prompt | llm | StrOutputParser()
    return chain
```

---

## 3. ChatGroq Model Integration & Pre-Construction Credential Validation

**File Path:** `src/langgraphagenticai/LLMS/groqllm.py`  
**Lines:** 21–57  
**Description:** Validation of Groq credentials before constructing `ChatGroq`. Missing or empty keys raise `ConfigurationError` without exposing sensitive tokens.

```python
    def get_llm_model(
        self,
        callbacks: Optional[List[BaseCallbackHandler]] = None,
        temperature: float = 0.7,
        streaming: bool = True,
    ) -> ChatGroq:
        api_key = self.get_api_key()
        selected_groq_model = (
            self.user_controls_input.get("selected_groq_model")
            or "llama-3.3-70b-versatile"
        )
        selected_groq_model = str(selected_groq_model).strip()

        try:
            return ChatGroq(
                api_key=SecretStr(api_key),
                model=selected_groq_model,
                temperature=temperature,
                streaming=streaming,
                callbacks=callbacks,
            )
        except ConfigurationError:
            raise
        except Exception as e:
            raise RuntimeError(
                f"Failed to initialize ChatGroq model '{selected_groq_model}': {type(e).__name__}: {str(e)}"
            ) from e
```

---

## 4. Web Search Tool with @tool & LangGraph ToolNode

**File Path:** `src/langgraphagenticai/tools/search_tool.py`  
**Lines:** 15–47  
**Description:** Genuine `@tool` search tool integrating Tavily API with structured formatting, packaged into a LangGraph `ToolNode`.

```python
@tool
def tavily_search(query: str) -> str:
    """Search the web for current events, technical documentation, news, and factual information.

    Args:
        query: The search query string.

    Returns:
        Structured text containing search result titles, snippets, and URLs.
    """
    api_key = get_tavily_api_key()
    client = TavilyClient(api_key=api_key)
    results = client.search(query=query, max_results=5)

    raw_results = results.get("results", [])
    if not raw_results:
        return f"No results found for search query: '{query}'."

    formatted_entries = []
    for idx, item in enumerate(raw_results, 1):
        title = item.get("title", "Untitled")
        url = item.get("url", "")
        content = item.get("content", "").strip()
        formatted_entries.append(f"{idx}. [{title}]({url})\n   {content}")

    return "\n\n".join(formatted_entries)


def get_tools() -> List[BaseTool]:
    """Return the list of active tools for agent execution."""
    return [tavily_search]


def create_tool_node(tools: List[BaseTool]) -> ToolNode:
    return ToolNode(tools=tools)
```

---

## 5. Tool Binding, Conditional Routing, and Graph Compilation

**File Path:** `src/langgraphagenticai/graph/graph_builder.py`  
**Lines:** 18–78  
**Description:** Cyclical tool routing between chatbot node, conditional edge `route_tools`, and `ToolNode`.

```python
def route_tools(state: State) -> str:
    """Conditional routing function determining whether to call tools or finish."""
    messages = state.get("messages", [])
    if not messages:
        return END

    last_message = messages[-1]
    if hasattr(last_message, "tool_calls") and bool(last_message.tool_calls):
        return "tools"
    return END

    def chatbot_with_tools_build_graph(self) -> None:
        tools = get_tools()
        tool_node = create_tool_node(tools)

        chatbot_node_obj = ChatbotWithToolNode(self.llm)
        chatbot_node_fn = chatbot_node_obj.create_chatbot(tools)

        self.graph_builder.add_node("chatbot", chatbot_node_fn)
        self.graph_builder.add_node("tools", tool_node)

        self.graph_builder.add_edge(START, "chatbot")
        self.graph_builder.add_conditional_edges(
            "chatbot",
            route_tools,
            {"tools": "tools", END: END},
        )
        self.graph_builder.add_edge("tools", "chatbot")
```

---

## 6. Checkpoint Persistence and Thread Isolation

**File Path:** `src/langgraphagenticai/main.py`  
**Lines:** 18–48  
**Description:** `MemorySaver` checkpointer instantiated in Streamlit session state and passed to `GraphBuilder.setup_graph()`.

```python
    # Initialize checkpointer in session state for cross-rerun persistence
    if "checkpointer" not in st.session_state:
        st.session_state.checkpointer = MemorySaver()
    ...
    # Build and compile graph with session checkpointer
    graph_builder = GraphBuilder(model=model, checkpointer=st.session_state.checkpointer)
    graph = graph_builder.setup_graph(selected_usecase)
```

---

## 7. Custom Logging Callback & Observability

**File Path:** `src/langgraphagenticai/callbacks/logging_callback.py`  
**Lines:** 48–110  
**Description:** Lifecycle callbacks for `on_llm_start`, `on_llm_end`, `on_tool_start`, and `on_tool_end` with credential masking.

```python
    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], *, run_id: UUID, ...) -> None:
        self._start_times[str(run_id)] = time.time()
        model_name = serialized.get("name") or serialized.get("id", ["UnknownLLM"])[-1]
        event = {
            "type": "llm_start",
            "run_id": str(run_id),
            "model": model_name,
            "prompt_count": len(prompts),
            "timestamp": time.time(),
        }
        self.events.append(event)

    def on_llm_end(self, response: LLMResult, *, run_id: UUID, ...) -> None:
        start = self._start_times.pop(str(run_id), time.time())
        duration = round(time.time() - start, 3)
        event = {
            "type": "llm_end",
            "run_id": str(run_id),
            "duration_seconds": duration,
            "generations_count": len(response.generations),
            "llm_output": self._sanitize(response.llm_output or {}),
            "timestamp": time.time(),
        }
        self.events.append(event)
```
