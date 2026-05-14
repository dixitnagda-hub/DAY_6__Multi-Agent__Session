import asyncio
from core.llm_service import LLMService
from core.token_optimizer import TokenOptimizer
from tracks.track_c.agent import TrackCOrchestrator

async def test_track_c():
    llm = LLMService()
    optimizer = TokenOptimizer()
    
    # You can change this code snippet to test different QA scenarios
    test_code = """
def process_data(data):
    # Potential Bug: ZeroDivisionError if len(data) is 0
    # Potential Bug: List mutation while iterating
    for item in data:
        if item < 0:
            data.remove(item)
    
    average = sum(data) / len(data)
    return average

print(process_data([10, -5, 20, 0]))
print(process_data([]))
"""

    orchestrator = TrackCOrchestrator(llm, optimizer)
    print(f"=== TESTING TRACK C: AUTOMATED QA ===\n")
    
    result = await orchestrator.run(test_code)
    
    print("\n--- RESULTS ---\n")
    print(f"ANALYSIS:\n{result['analysis']}\n")
    print(f"BUGS FOUND:\n{result['bugs']}\n")
    print(f"FIXED CODE:\n{result['fixes']}\n")
    print(f"GENERATED TESTS:\n{result['tests']}\n")

if __name__ == "__main__":
    asyncio.run(test_track_c())
