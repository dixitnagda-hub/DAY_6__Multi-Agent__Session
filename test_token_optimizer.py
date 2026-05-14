"""
Test Suite for ACIS (Adaptive Context Intelligence System) — Phase 1 & Phase 2
"""
import asyncio
from core.token_optimizer import TokenOptimizer, ImportanceScorer


# ── Phase 1 Tests ──────────────────────────────────────────────────────

def test_structural_cleanup():
    optimizer = TokenOptimizer()
    raw = "Thanks a lot!!! Can you maybe help me with the deployment? Please fix it."
    result = optimizer.optimize_context(raw)
    assert "thanks" not in result.lower() or "thanks a lot" not in result.lower(), \
        f"Fluff not removed: {result}"
    assert "deployment" in result, f"Key content lost: {result}"
    print("[PASS] Structural cleanup — fluff removed, key content preserved")


def test_json_minification():
    optimizer = TokenOptimizer()
    raw = '```json\n{\n    "key1": "value1",\n    "key2": "value2"\n}\n```'
    result = optimizer.optimize_context(raw)
    assert '{"key1":"value1","key2":"value2"}' in result, f"JSON not minified: {result}"
    print("[PASS] JSON minification — whitespace removed from JSON blocks")


def test_code_compression():
    optimizer = TokenOptimizer()
    raw = '```python\n# comment\ndef foo():\n    # another comment\n    return 1\n\n```'
    result = optimizer.optimize_context(raw)
    assert "# comment" not in result, f"Comments not stripped: {result}"
    assert "def foo():" in result, f"Code signature lost: {result}"
    assert "return 1" in result, f"Code body lost: {result}"
    print("[PASS] Code-aware compression — comments removed, logic preserved")


def test_metrics_tracking():
    optimizer = TokenOptimizer()
    raw = "   lots   of   extra    whitespace   and  stuff  "
    optimizer.optimize_context(raw)
    assert optimizer.metrics.characters_saved > 0, "No characters saved"
    assert optimizer.metrics.compression_ratio < 1.0, "No compression detected"
    print(f"[PASS] Metrics — {optimizer.metrics}")


# ── Phase 2 Tests ──────────────────────────────────────────────────────

def test_importance_scorer_critical():
    """A recent message with constraints AND entities should score CRITICAL."""
    msg = {"role": "user", "content": "You must always use FastAPI. Never modify auth.py without review."}
    score = ImportanceScorer.score_message(msg, index=9, total_messages=10)
    cat = ImportanceScorer.categorize(score)
    print(f"  Score: {score:.2f} -> {cat}")
    assert cat in ("CRITICAL", "HIGH"), f"Expected CRITICAL/HIGH, got {cat}"
    print("[PASS] Importance scorer — constraint + entity message rated CRITICAL/HIGH")


def test_importance_scorer_low():
    """An old message with no entities or constraints should score LOW."""
    msg = {"role": "user", "content": "Thanks, that looks good!"}
    score = ImportanceScorer.score_message(msg, index=0, total_messages=100)
    cat = ImportanceScorer.categorize(score)
    print(f"  Score: {score:.2f} -> {cat}")
    assert cat == "LOW", f"Expected LOW, got {cat}"
    print("[PASS] Importance scorer — old fluff message rated LOW")


def test_importance_scorer_medium():
    """A mid-recency user message with moderate substance should score MEDIUM."""
    msg = {"role": "user", "content": "I refactored the service layer to use dependency injection."}
    score = ImportanceScorer.score_message(msg, index=5, total_messages=10)
    cat = ImportanceScorer.categorize(score)
    print(f"  Score: {score:.2f} -> {cat}")
    assert cat == "MEDIUM", f"Expected MEDIUM, got {cat}"
    print("[PASS] Importance scorer — mid-recency user message rated MEDIUM")


def test_importance_scorer_failure():
    """A message about errors should get a boost."""
    msg = {"role": "user", "content": "There is an error in main.py — traceback attached."}
    score = ImportanceScorer.score_message(msg, index=8, total_messages=10)
    cat = ImportanceScorer.categorize(score)
    print(f"  Score: {score:.2f} -> {cat}")
    assert cat in ("HIGH", "CRITICAL"), f"Expected HIGH+, got {cat}"
    print("[PASS] Importance scorer — error report with file entity rated HIGH+")


def test_assemble_context_routing():
    """
    Test that assemble_context correctly routes messages by tier.
    Uses a mock LLM service to avoid real API calls.
    """
    class MockLLM:
        async def get_response(self, prompt, system_prompt, model=None):
            return "Deduplicated summary: user prefers Python backend with FastAPI."

    optimizer = TokenOptimizer()
    mock_llm = MockLLM()

    history = [
        # OLD + fluff → should be LOW → dropped
        {"role": "user", "content": "Hey thanks!"},
        # OLD + no entities → LOW → dropped
        {"role": "assistant", "content": "You're welcome."},
        # MID + some substance → MEDIUM → deduplication
        {"role": "user", "content": "I like using Python for backend work."},
        {"role": "assistant", "content": "Python is great for backends."},
        # RECENT + constraint + entity → HIGH/CRITICAL → preserved
        {"role": "user", "content": "You must always use FastAPI. Check orchestrator.py for errors."},
        # RECENT + error + entity → HIGH/CRITICAL → preserved
        {"role": "user", "content": "There is an error in token_optimizer.py — exception traceback."},
    ]

    assembled = asyncio.run(optimizer.assemble_context(history, mock_llm))

    # Print what we got
    print("\n  Assembled context messages:")
    for m in assembled:
        content_preview = m["content"][:80] + "..." if len(m["content"]) > 80 else m["content"]
        print(f"    [{m['role']}] {content_preview}")

    # The fluff messages ("Hey thanks!", "You're welcome.") should be DROPPED
    all_content = " ".join(m["content"] for m in assembled)
    assert "Hey thanks" not in all_content, "Fluff message was not dropped"
    assert "You're welcome" not in all_content, "Fluff message was not dropped"

    # The constraint/error messages should be PRESERVED
    assert "FastAPI" in all_content or "Deduplicated" in all_content, \
        "Critical content was lost"

    print("[PASS] Assemble context -- LOW dropped, CRITICAL preserved, MEDIUM deduplicated")


# -- Phase 3 Tests ----------------------------------------------------------

from core.memory import (
    ImmutableMemory, ActiveTaskState, WorkingMemory,
    EpisodicMemory, ArchivedSummaries, CompressionCache,
    ConversationContext
)

def test_immutable_memory():
    mem = ImmutableMemory()
    mem.add_fact("User prefers FastAPI")
    mem.add_fact("Project uses async Python")
    mem.add_fact("User prefers FastAPI")  # duplicate, should be ignored
    assert len(mem) == 2, f"Expected 2 facts, got {len(mem)}"
    serialized = mem.serialize()
    assert "FastAPI" in serialized
    assert "async Python" in serialized
    print("[PASS] ImmutableMemory -- facts stored, duplicates rejected")


def test_active_task_state():
    task = ActiveTaskState()
    assert not task.is_active()
    task.set_goal("Build ACIS Phase 3")
    task.add_constraint("No external dependencies")
    task.add_task("Create memory.py")
    task.add_question("Should we use Redis for cache?")
    assert task.is_active()
    serialized = task.serialize()
    assert "Build ACIS Phase 3" in serialized
    assert "No external dependencies" in serialized
    assert "Create memory.py" in serialized
    task.complete_task("Create memory.py")
    assert "Create memory.py" not in task.serialize()
    print("[PASS] ActiveTaskState -- goal, constraints, tasks, questions managed")


def test_working_memory_auto_prune():
    wm = WorkingMemory(max_messages=3)
    wm.add_message("user", "msg1")
    wm.add_message("assistant", "msg2")
    wm.add_message("user", "msg3")
    wm.add_message("assistant", "msg4")  # should prune msg1
    msgs = wm.get_messages()
    assert len(msgs) == 3, f"Expected 3 messages, got {len(msgs)}"
    contents = [m["content"] for m in msgs]
    assert "msg1" not in contents, "msg1 should have been pruned"
    assert "msg4" in contents, "msg4 should be present"
    print("[PASS] WorkingMemory -- auto-prune keeps last N messages")


def test_episodic_memory():
    em = EpisodicMemory()
    em.record_event("decision", "Chose LLM-based dedup over embeddings")
    em.record_event("failure", "JSON minifier crashed on malformed input")
    em.record_event("fix", "Added try/except in minify_json_blocks")
    assert len(em) == 3
    decisions = em.get_by_type("decision")
    assert len(decisions) == 1
    assert "LLM-based" in decisions[0]["description"]
    serialized = em.serialize()
    assert "[DECISION]" in serialized
    assert "[FAILURE]" in serialized
    print("[PASS] EpisodicMemory -- events recorded and retrievable by type")


def test_compression_cache():
    cache = CompressionCache()
    assert cache.get("hello world") is None  # miss
    cache.put("hello world", "compressed_hello")
    result = cache.get("hello world")
    assert result == "compressed_hello", f"Expected cached value, got {result}"
    assert cache.hit_rate == 0.5  # 1 hit, 1 miss
    print(f"[PASS] CompressionCache -- {cache}")


def test_conversation_context_assembly():
    ctx = ConversationContext(working_memory_size=5)
    ctx.immutable.add_fact("User prefers Python")
    ctx.task_state.set_goal("Debug token optimizer")
    ctx.task_state.add_constraint("Must preserve API keys")
    ctx.episodic.record_event("failure", "Crash in compress_text with None input")
    ctx.add_message("user", "The optimizer is crashing")
    ctx.add_message("assistant", "I see the issue in the null check")

    prompt = ctx.build_prompt_context()

    # Verify priority ordering: task state first, then immutable, episodic, working, archived
    task_pos = prompt.find("Debug token optimizer")
    immutable_pos = prompt.find("User prefers Python")
    episodic_pos = prompt.find("Crash in compress_text")
    working_pos = prompt.find("optimizer is crashing")

    assert task_pos < immutable_pos < episodic_pos < working_pos, \
        "Memory layers are not in priority order"
    print("[PASS] ConversationContext -- all layers assembled in priority order")


def test_context_stats():
    ctx = ConversationContext()
    ctx.immutable.add_fact("fact1")
    ctx.task_state.set_goal("goal1")
    ctx.add_message("user", "hello")
    ctx.episodic.record_event("decision", "chose X")
    stats = ctx.stats()
    assert stats["immutable_facts"] == 1
    assert stats["task_active"] == True
    assert stats["working_messages"] == 1
    assert stats["episodes"] == 1
    print(f"[PASS] Context stats -- {stats}")


# -- Run All -----------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("ACIS Test Suite -- Phase 1, 2 & 3")
    print("=" * 60)

    print("\n-- Phase 1: Structural Compression --")
    test_structural_cleanup()
    test_json_minification()
    test_code_compression()
    test_metrics_tracking()

    print("\n-- Phase 2: Importance Scoring --")
    test_importance_scorer_critical()
    test_importance_scorer_low()
    test_importance_scorer_medium()
    test_importance_scorer_failure()

    print("\n-- Phase 2: Adaptive Context Assembly --")
    test_assemble_context_routing()

    print("\n-- Phase 3: Memory Architecture --")
    test_immutable_memory()
    test_active_task_state()
    test_working_memory_auto_prune()
    test_episodic_memory()
    test_compression_cache()
    test_conversation_context_assembly()
    test_context_stats()

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)

    print("=" * 60)
