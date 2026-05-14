"""
ACIS Token Optimizer Benchmark
Compares token usage WITH vs WITHOUT the optimizer on real LLM calls.
Run:  python benchmark_optimizer.py
"""
import asyncio
from core.llm_service import LLMService
from core.token_optimizer import TokenOptimizer
from core.memory import ConversationContext


# -- Simulated conversation history (deliberately verbose & redundant) --
SAMPLE_HISTORY = [
    {"role": "user", "content": "Thanks a lot!!! Can you please maybe help me with my project?"},
    {"role": "assistant", "content": "You're welcome! Of course, I'd be happy to help you with your project."},
    {"role": "user", "content": "I'm working on a FastAPI backend. I like Python."},
    {"role": "assistant", "content": "Great! Python is a fantastic choice. FastAPI is excellent for building APIs."},
    {"role": "user", "content": "I prefer using Python for backend work. My backend uses FastAPI."},
    {"role": "assistant", "content": "Understood. Python with FastAPI is a solid combination for backend development."},
    {"role": "user", "content": "There is an error in my auth.py file. I'm getting a traceback."},
    {"role": "assistant", "content": "I see. Can you share the traceback from auth.py so I can help debug it?"},
    {"role": "user", "content": "You must always validate JWT tokens. Never skip authentication checks."},
    {"role": "assistant", "content": "Absolutely. JWT validation is critical. I will always ensure auth checks are in place."},
    {"role": "user", "content": """Here is my code:
```python
# Authentication middleware
# TODO: Add rate limiting
def verify_token(token: str):
    # Check if token is valid
    # This is a comment that takes up space
    import jwt
    from fastapi import HTTPException

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
```
"""},
    {"role": "user", "content": """Here is a config:
```json
{
    "database": {
        "host": "localhost",
        "port": 5432,
        "name": "myapp_db"
    },
    "auth": {
        "secret_key": "super-secret",
        "algorithm": "HS256",
        "expiry_minutes": 30
    }
}
```
"""},
]

CURRENT_QUERY = "Now help me fix the auth.py error and add rate limiting to the verify_token function."


async def call_llm_with_token_count(llm: LLMService, prompt: str, label: str):
    """Calls the LLM and estimates token count from character length."""
    # Approximate: 1 token ~ 4 characters for English text
    estimated_tokens = len(prompt) // 4

    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"{'='*60}")
    print(f"  Prompt length:     {len(prompt):,} chars")
    print(f"  Estimated tokens:  ~{estimated_tokens:,} tokens")
    print(f"  Prompt preview:    {prompt[:150]}...")

    response = await llm.get_response(
        prompt=prompt,
        system_prompt="You are a senior Python developer. Be concise."
    )

    print(f"  Response length:   {len(response):,} chars")
    return estimated_tokens, response


async def benchmark():
    llm = LLMService()
    optimizer = TokenOptimizer()

    print("\n" + "#"*60)
    print("#  ACIS TOKEN OPTIMIZER BENCHMARK")
    print("#"*60)

    # ================================================================
    # RUN 1: WITHOUT Optimizer (raw history dumped into prompt)
    # ================================================================
    raw_history = "\n".join(
        [f"{m['role']}: {m['content']}" for m in SAMPLE_HISTORY]
    )
    raw_prompt = f"Conversation history:\n{raw_history}\n\nCurrent request: {CURRENT_QUERY}"

    tokens_raw, _ = await call_llm_with_token_count(llm, raw_prompt, "WITHOUT OPTIMIZER (Raw)")

    # ================================================================
    # RUN 2: WITH Phase 1 Optimizer (structural compression only)
    # ================================================================
    optimized_history = "\n".join(
        [f"{m['role']}: {optimizer.optimize_context(m['content'])}" for m in SAMPLE_HISTORY]
    )
    optimized_prompt = f"Conversation history:\n{optimized_history}\n\nCurrent request: {CURRENT_QUERY}"

    tokens_p1, _ = await call_llm_with_token_count(llm, optimized_prompt, "WITH PHASE 1 (Structural Compression)")

    # ================================================================
    # RUN 3: WITH Phase 2 Optimizer (importance scoring + dedup)
    # ================================================================
    optimizer2 = TokenOptimizer()  # fresh metrics
    assembled = await optimizer2.assemble_context(SAMPLE_HISTORY, llm)
    assembled_str = "\n".join([f"{m['role']}: {m['content']}" for m in assembled])
    assembled_prompt = f"Optimized context:\n{assembled_str}\n\nCurrent request: {CURRENT_QUERY}"

    tokens_p2, _ = await call_llm_with_token_count(llm, assembled_prompt, "WITH PHASE 2 (Importance Scoring + Dedup)")

    # ================================================================
    # RUN 4: WITH Phase 3 Memory Architecture
    # ================================================================
    ctx = ConversationContext(working_memory_size=6)
    ctx.immutable.add_fact("User prefers Python with FastAPI")
    ctx.immutable.add_fact("JWT tokens must always be validated")
    ctx.task_state.set_goal("Fix auth.py error and add rate limiting")
    ctx.task_state.add_constraint("Never skip authentication checks")
    ctx.episodic.record_event("failure", "Error traceback in auth.py")

    # Only recent messages go to working memory
    for msg in SAMPLE_HISTORY[-4:]:
        ctx.add_message(msg["role"], optimizer.optimize_context(msg["content"]))

    memory_prompt = ctx.build_prompt_context() + f"\n\nCurrent request: {CURRENT_QUERY}"

    tokens_p3, _ = await call_llm_with_token_count(llm, memory_prompt, "WITH PHASE 3 (Memory Architecture)")

    # ================================================================
    # COMPARISON TABLE
    # ================================================================
    print("\n\n" + "="*60)
    print("  COMPARISON RESULTS")
    print("="*60)
    print(f"  {'Method':<40} {'~Tokens':>8} {'Savings':>8}")
    print(f"  {'-'*40} {'-'*8} {'-'*8}")
    print(f"  {'Raw (No Optimizer)':<40} {tokens_raw:>8} {'--':>8}")
    print(f"  {'Phase 1 (Structural)':<40} {tokens_p1:>8} {(tokens_raw - tokens_p1):>8}")
    print(f"  {'Phase 2 (Scoring + Dedup)':<40} {tokens_p2:>8} {(tokens_raw - tokens_p2):>8}")
    print(f"  {'Phase 3 (Memory Architecture)':<40} {tokens_p3:>8} {(tokens_raw - tokens_p3):>8}")
    print(f"  {'-'*40} {'-'*8} {'-'*8}")

    if tokens_raw > 0:
        best_savings = tokens_raw - tokens_p3
        pct = (best_savings / tokens_raw) * 100
        print(f"\n  Best savings: ~{best_savings} tokens ({pct:.1f}% reduction)")

    print(f"\n  Phase 1 Metrics: {optimizer.metrics}")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(benchmark())
