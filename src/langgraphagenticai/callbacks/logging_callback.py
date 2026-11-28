"""Custom logging callback handler for LangChain and LangGraph operations.

Safely tracks model invocations, chain executions, and tool calls without
exposing sensitive tokens, credentials, or API keys.
"""

import logging
import time
from typing import Any, Dict, List, Optional
from uuid import UUID

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult

logger = logging.getLogger("agentic_chatbot.callbacks")


class AgentLoggingCallbackHandler(BaseCallbackHandler):
    """Custom callback handler to monitor LLM, chain, and tool lifecycles."""

    def __init__(self, verbose: bool = False):
        super().__init__()
        self.verbose = verbose
        self.events: List[Dict[str, Any]] = []
        self._start_times: Dict[str, float] = {}

    def _sanitize(self, value: Any) -> Any:
        """Removes or masks sensitive credential keys from data."""
        if isinstance(value, dict):
            sanitized = {}
            for k, v in value.items():
                if any(sec in str(k).lower() for sec in ["key", "secret", "token", "password", "auth"]):
                    sanitized[k] = "***MASKED***"
                else:
                    sanitized[k] = self._sanitize(v)
            return sanitized
        if isinstance(value, list):
            return [self._sanitize(item) for item in value]
        return str(value)

    def on_llm_start(
        self,
        serialized: Dict[str, Any],
        prompts: List[str],
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Triggered when LLM begins processing."""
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
        if self.verbose:
            logger.info("LLM started: %s (prompts: %d)", model_name, len(prompts))

    def on_llm_end(
        self,
        response: LLMResult,
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        **kwargs: Any,
    ) -> None:
        """Triggered when LLM completes generation."""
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
        if self.verbose:
            logger.info("LLM finished in %ss (generations: %d)", duration, len(response.generations))

    def on_llm_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        **kwargs: Any,
    ) -> None:
        """Triggered when LLM encounters an exception."""
        self._start_times.pop(str(run_id), None)
        event = {
            "type": "llm_error",
            "run_id": str(run_id),
            "error_type": type(error).__name__,
            "error_message": str(error),
            "timestamp": time.time(),
        }
        self.events.append(event)
        logger.error("LLM execution error: %s: %s", type(error).__name__, str(error))

    def on_chain_start(
        self,
        serialized: Dict[str, Any],
        inputs: Dict[str, Any],
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Triggered when chain starts running."""
        self._start_times[str(run_id)] = time.time()
        chain_name = serialized.get("name") or serialized.get("id", ["Chain"])[-1]
        event = {
            "type": "chain_start",
            "run_id": str(run_id),
            "chain_name": chain_name,
            "inputs_keys": list(inputs.keys()) if isinstance(inputs, dict) else [],
            "timestamp": time.time(),
        }
        self.events.append(event)

    def on_chain_end(
        self,
        outputs: Dict[str, Any],
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        **kwargs: Any,
    ) -> None:
        """Triggered when chain successfully completes."""
        start = self._start_times.pop(str(run_id), time.time())
        duration = round(time.time() - start, 3)
        event = {
            "type": "chain_end",
            "run_id": str(run_id),
            "duration_seconds": duration,
            "timestamp": time.time(),
        }
        self.events.append(event)

    def on_tool_start(
        self,
        serialized: Dict[str, Any],
        input_str: str,
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs: Any,
    ) -> None:
        """Triggered when tool invocation begins."""
        self._start_times[str(run_id)] = time.time()
        tool_name = serialized.get("name", "UnknownTool")
        event = {
            "type": "tool_start",
            "run_id": str(run_id),
            "tool": tool_name,
            "input": input_str[:200],
            "timestamp": time.time(),
        }
        self.events.append(event)
        if self.verbose:
            logger.info("Tool started: %s with input: %s", tool_name, input_str[:100])

    def on_tool_end(
        self,
        output: Any,
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        **kwargs: Any,
    ) -> None:
        """Triggered when tool execution finishes."""
        start = self._start_times.pop(str(run_id), time.time())
        duration = round(time.time() - start, 3)
        event = {
            "type": "tool_end",
            "run_id": str(run_id),
            "duration_seconds": duration,
            "output_preview": str(output)[:200],
            "timestamp": time.time(),
        }
        self.events.append(event)
        if self.verbose:
            logger.info("Tool finished in %ss", duration)

    def on_tool_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        parent_run_id: Optional[UUID] = None,
        **kwargs: Any,
    ) -> None:
        """Triggered when tool execution fails."""
        self._start_times.pop(str(run_id), None)
        event = {
            "type": "tool_error",
            "run_id": str(run_id),
            "error_type": type(error).__name__,
            "error_message": str(error),
            "timestamp": time.time(),
        }
        self.events.append(event)
        logger.error("Tool error: %s: %s", type(error).__name__, str(error))

    def get_events(self) -> List[Dict[str, Any]]:
        """Returns the recorded event history."""
        return list(self.events)

    def clear(self) -> None:
        """Clears all recorded events."""
        self.events.clear()
        self._start_times.clear()
