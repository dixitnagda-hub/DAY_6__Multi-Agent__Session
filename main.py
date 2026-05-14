import asyncio
from core.llm_service import LLMService
from core.token_optimizer import TokenOptimizer
from tracks.track_a.agent import TrackAOrchestrator
from tracks.track_b.agent import TrackBOrchestrator
from tracks.track_c.agent import TrackCOrchestrator

async def main():
    # Initialize Core Services
    llm = LLMService()
    optimizer = TokenOptimizer()

    # Define Sample Inputs
    ticket_text = "I was charged twice for my subscription this month. Please refund the extra $20. My account ID is 12345."
    content_topic = "The Future of Multi-Agent AI Systems in Enterprise"
    source_code = """
def calculate_sum(a, b):
    # Bug: This should return sum but might fail if inputs are strings
    return a + b

print(calculate_sum(5, '10'))
"""

    # Initialize Orchestrators
    track_a = TrackAOrchestrator(llm, optimizer)
    track_b = TrackBOrchestrator(llm, optimizer)
    track_c = TrackCOrchestrator(llm, optimizer)

    print("=== EXECUTING ALL TRACKS IN PARALLEL ===\n")

    # Execute all tracks parallely
    results = await asyncio.gather(
        track_a.run(ticket_text),
        track_b.run(content_topic),
        track_c.run(source_code)
    )

    print("\n=== ALL TRACKS COMPLETED ===\n")
    
    # Display simplified summary
    print(f"Track A Result: {results[0]['category']} - {results[0]['escalation'][:50]}...")
    print(f"Track B Result: Brief and Article Generated.")
    print(f"Track C Result: {results[2]['bugs'][:100]}...")

if __name__ == "__main__":
    asyncio.run(main())
