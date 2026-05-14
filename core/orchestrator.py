from typing import List, Dict, Any
from core.llm_service import LLMService
from core.token_optimizer import TokenOptimizer
from core.memory import ConversationContext

class BaseOrchestrator:
    """
    Base class for track-specific orchestrators.
    Integrates with ACIS Phase 3 for hierarchical memory management.
    """
    def __init__(self, llm_service: LLMService, token_optimizer: TokenOptimizer):
        self.llm = llm_service
        self.optimizer = token_optimizer
        self.state = {}
        self.history = []
        self.context = ConversationContext(working_memory_size=10)

    def update_state(self, key: str, value: Any):
        self.state[key] = value

    def get_state(self, key: str):
        return self.state.get(key)

    async def execute_step(self, agent_name: str, task: str, context: str = ""):
        """
        Executes a single step using the specified agent profile.
        Uses Phase 1 structural compression on the immediate context,
        Phase 2 adaptive assembly on overflow history,
        and Phase 3 hierarchical memory for prompt construction.
        """
        # Phase 1: Structural compression on immediate context
        optimized_context = self.optimizer.compress_text(context)

        # Phase 3: Add the user context into working memory
        if optimized_context:
            self.context.working.add_message("user", optimized_context)

        # Phase 3: Flush overflow to archive periodically
        if len(self.context.working) >= self.context.working.max_messages:
            await self.context.flush_to_archive(self.llm)

        # Phase 3: Build prompt from hierarchical memory layers
        memory_context = self.context.build_prompt_context()

        # Combine memory context with the immediate prompt
        full_prompt = memory_context + "\n\n" + optimized_context if memory_context else optimized_context

        system_prompt = f"You are the {agent_name}. Your task: {task}"
        response = await self.llm.get_response(full_prompt, system_prompt)

        # Store response in working memory and history
        self.context.working.add_message("assistant", response[:500])  # Truncate long responses
        self.history.append({"agent": agent_name, "output": response})
        return response
