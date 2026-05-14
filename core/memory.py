"""
ACIS Phase 3 - Hierarchical Memory Architecture

Provides structured memory layers for long-running LLM agents:
  - ImmutableMemory:   Stable long-term facts (preferences, constraints)
  - ActiveTaskState:   Current objective and constraints
  - WorkingMemory:     Recent exchanges (last N messages, auto-pruned)
  - EpisodicMemory:    Meaningful historical events (decisions, failures)
  - ArchivedSummaries: Hierarchical compressed history
"""
import hashlib
import time
from typing import List, Dict, Any, Optional


class ImmutableMemory:
    """
    Stores stable long-term facts that rarely change.
    Examples: preferred frameworks, coding style, project goals.
    These are NEVER compressed and always injected into context.
    """
    def __init__(self):
        self._facts: List[str] = []

    def add_fact(self, fact: str):
        if fact and fact not in self._facts:
            self._facts.append(fact)

    def remove_fact(self, fact: str):
        self._facts = [f for f in self._facts if f != fact]

    def get_all(self) -> List[str]:
        return list(self._facts)

    def serialize(self) -> str:
        if not self._facts:
            return ""
        return "Immutable Facts:\n" + "\n".join(f"- {f}" for f in self._facts)

    def __len__(self):
        return len(self._facts)


class ActiveTaskState:
    """
    Represents the current working objective.
    Highest retrieval priority. Updated continuously.
    """
    def __init__(self):
        self.goal: str = ""
        self.constraints: List[str] = []
        self.pending_tasks: List[str] = []
        self.open_questions: List[str] = []

    def set_goal(self, goal: str):
        self.goal = goal

    def add_constraint(self, constraint: str):
        if constraint and constraint not in self.constraints:
            self.constraints.append(constraint)

    def add_task(self, task: str):
        if task and task not in self.pending_tasks:
            self.pending_tasks.append(task)

    def complete_task(self, task: str):
        self.pending_tasks = [t for t in self.pending_tasks if t != task]

    def add_question(self, question: str):
        if question and question not in self.open_questions:
            self.open_questions.append(question)

    def resolve_question(self, question: str):
        self.open_questions = [q for q in self.open_questions if q != question]

    def serialize(self) -> str:
        parts = []
        if self.goal:
            parts.append(f"Current Goal: {self.goal}")
        if self.constraints:
            parts.append("Constraints:\n" + "\n".join(f"- {c}" for c in self.constraints))
        if self.pending_tasks:
            parts.append("Pending Tasks:\n" + "\n".join(f"- {t}" for t in self.pending_tasks))
        if self.open_questions:
            parts.append("Open Questions:\n" + "\n".join(f"- {q}" for q in self.open_questions))
        return "\n".join(parts) if parts else ""

    def is_active(self) -> bool:
        return bool(self.goal)


class WorkingMemory:
    """
    Short-term conversational context.
    Contains recent exchanges, auto-pruned to a configurable window.
    Recency-sensitive and partially compressible.
    """
    def __init__(self, max_messages: int = 10):
        self.max_messages = max_messages
        self._messages: List[Dict[str, str]] = []

    def add_message(self, role: str, content: str):
        self._messages.append({"role": role, "content": content})
        # Auto-prune: keep only the last N messages
        if len(self._messages) > self.max_messages:
            self._messages = self._messages[-self.max_messages:]

    def get_messages(self) -> List[Dict[str, str]]:
        return list(self._messages)

    def get_overflow(self) -> List[Dict[str, str]]:
        """Returns messages that were pruned (useful for archiving)."""
        if len(self._messages) <= self.max_messages:
            return []
        return self._messages[:-self.max_messages]

    def clear(self):
        self._messages = []

    def serialize(self) -> str:
        if not self._messages:
            return ""
        lines = [f"{m['role']}: {m['content']}" for m in self._messages]
        return "Recent Context:\n" + "\n".join(lines)

    def __len__(self):
        return len(self._messages)


class EpisodicMemory:
    """
    Stores meaningful historical events: decisions, failures, fixes.
    Retrieval-driven and semantically indexed by event type.
    """
    def __init__(self):
        self._episodes: List[Dict[str, Any]] = []

    def record_event(self, event_type: str, description: str, metadata: Optional[Dict] = None):
        """
        event_type: one of 'decision', 'failure', 'fix', 'discovery', 'preference'
        """
        episode = {
            "type": event_type,
            "description": description,
            "timestamp": time.time(),
            "metadata": metadata or {}
        }
        self._episodes.append(episode)

    def get_by_type(self, event_type: str) -> List[Dict[str, Any]]:
        return [e for e in self._episodes if e["type"] == event_type]

    def get_recent(self, n: int = 5) -> List[Dict[str, Any]]:
        return self._episodes[-n:]

    def get_all(self) -> List[Dict[str, Any]]:
        return list(self._episodes)

    def serialize(self) -> str:
        if not self._episodes:
            return ""
        lines = []
        for ep in self._episodes:
            lines.append(f"[{ep['type'].upper()}] {ep['description']}")
        return "Key Events:\n" + "\n".join(lines)

    def __len__(self):
        return len(self._episodes)


class ArchivedSummaries:
    """
    Hierarchical compressed history.
    Messages -> Chunk Summaries -> Session Summaries -> Meta Summaries
    Controlled information decay with scalable long-session memory.
    """
    def __init__(self, chunk_size: int = 10):
        self.chunk_size = chunk_size
        self._chunk_summaries: List[str] = []
        self._session_summary: str = ""
        self._meta_summary: str = ""

    async def archive_messages(self, messages: List[Dict[str, str]], llm_service):
        """
        Takes a batch of messages and compresses them into a chunk summary.
        When enough chunks accumulate, rolls them up into a session summary.
        """
        if not messages:
            return

        context_str = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
        prompt = (
            "Compress the following conversation chunk into a dense summary.\n"
            "PRESERVATION CONTRACT - You MUST preserve:\n"
            "- Technical decisions made\n"
            "- Filenames and APIs mentioned\n"
            "- Unresolved issues\n"
            "- Constraints established\n\n"
            f"Conversation:\n{context_str}"
        )

        try:
            chunk_summary = await llm_service.get_response(
                prompt=prompt,
                system_prompt="You are a context archival system. Produce dense, fact-preserving summaries.",
                model="google/gemini-2.0-flash-lite-preview-02-05"
            )
            self._chunk_summaries.append(chunk_summary)
        except Exception:
            # Fallback: just store a truncated version
            self._chunk_summaries.append(context_str[:200] + "...")

        # Roll up chunks into session summary when we have enough
        if len(self._chunk_summaries) >= 5:
            await self._roll_up_session(llm_service)

    async def _roll_up_session(self, llm_service):
        """Compress chunk summaries into a single session summary."""
        combined = "\n---\n".join(self._chunk_summaries)
        prompt = (
            "Merge the following chunk summaries into one cohesive session summary.\n"
            "Preserve all technical decisions, constraints, and unresolved issues.\n"
            "Remove redundancy.\n\n"
            f"Chunks:\n{combined}"
        )

        try:
            session = await llm_service.get_response(
                prompt=prompt,
                system_prompt="You are a hierarchical summarization system.",
                model="google/gemini-2.0-flash-lite-preview-02-05"
            )
            # Old session summary becomes part of meta-summary
            if self._session_summary:
                self._meta_summary += "\n" + self._session_summary
            self._session_summary = session
            self._chunk_summaries = []  # Reset chunks
        except Exception:
            pass

    def serialize(self) -> str:
        parts = []
        if self._meta_summary:
            parts.append(f"Historical Context:\n{self._meta_summary}")
        if self._session_summary:
            parts.append(f"Session Summary:\n{self._session_summary}")
        if self._chunk_summaries:
            parts.append("Recent Chunks:\n" + "\n---\n".join(self._chunk_summaries))
        return "\n\n".join(parts) if parts else ""

    @property
    def depth(self) -> int:
        """How many layers of summarization exist."""
        d = 0
        if self._chunk_summaries: d += 1
        if self._session_summary: d += 1
        if self._meta_summary: d += 1
        return d


class CompressionCache:
    """
    Stateful compression cache.
    Avoids re-summarizing identical context by hashing input.
    """
    def __init__(self, max_entries: int = 100):
        self.max_entries = max_entries
        self._cache: Dict[str, str] = {}
        self._hits = 0
        self._misses = 0

    def _hash(self, text: str) -> str:
        return hashlib.md5(text.encode()).hexdigest()

    def get(self, text: str) -> Optional[str]:
        key = self._hash(text)
        result = self._cache.get(key)
        if result:
            self._hits += 1
        else:
            self._misses += 1
        return result

    def put(self, text: str, compressed: str):
        key = self._hash(text)
        self._cache[key] = compressed
        # Evict oldest if over capacity
        if len(self._cache) > self.max_entries:
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]

    @property
    def hit_rate(self) -> float:
        total = self._hits + self._misses
        return self._hits / total if total > 0 else 0.0

    def __str__(self):
        return f"Cache: {len(self._cache)} entries | Hit Rate: {self.hit_rate:.1%}"


class ConversationContext:
    """
    Top-level context container that unifies all memory layers.

    ConversationContext
      +-- ImmutableMemory       (stable facts)
      +-- ActiveTaskState       (current objective)
      +-- WorkingMemory         (recent exchanges)
      +-- EpisodicMemory        (decisions, failures, fixes)
      +-- ArchivedSummaries     (hierarchical compressed history)
      +-- CompressionCache      (avoid redundant summarization)
    """
    def __init__(self, working_memory_size: int = 10):
        self.immutable = ImmutableMemory()
        self.task_state = ActiveTaskState()
        self.working = WorkingMemory(max_messages=working_memory_size)
        self.episodic = EpisodicMemory()
        self.archived = ArchivedSummaries()
        self.cache = CompressionCache()

    def add_message(self, role: str, content: str):
        """Add a message to working memory."""
        self.working.add_message(role, content)

    async def flush_to_archive(self, llm_service):
        """
        Move overflow messages from working memory into archived summaries.
        Call this periodically to prevent working memory from growing unbounded.
        """
        overflow = self.working.get_overflow()
        if overflow:
            await self.archived.archive_messages(overflow, llm_service)

    def build_prompt_context(self) -> str:
        """
        Assemble all memory layers into a single context string
        for injection into the LLM prompt. Priority order:
          1. Active Task State   (highest priority)
          2. Immutable Facts
          3. Episodic Events
          4. Working Memory      (recent exchanges)
          5. Archived Summaries  (lowest priority, most compressed)
        """
        sections = []

        task_ctx = self.task_state.serialize()
        if task_ctx:
            sections.append(task_ctx)

        immutable_ctx = self.immutable.serialize()
        if immutable_ctx:
            sections.append(immutable_ctx)

        episodic_ctx = self.episodic.serialize()
        if episodic_ctx:
            sections.append(episodic_ctx)

        working_ctx = self.working.serialize()
        if working_ctx:
            sections.append(working_ctx)

        archived_ctx = self.archived.serialize()
        if archived_ctx:
            sections.append(archived_ctx)

        return "\n\n".join(sections)

    def stats(self) -> Dict[str, Any]:
        return {
            "immutable_facts": len(self.immutable),
            "task_active": self.task_state.is_active(),
            "working_messages": len(self.working),
            "episodes": len(self.episodic),
            "archive_depth": self.archived.depth,
            "cache": str(self.cache),
        }
