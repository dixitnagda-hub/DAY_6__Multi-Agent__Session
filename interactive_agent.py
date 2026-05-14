import asyncio
import sys
from core.llm_service import LLMService
from core.token_optimizer import TokenOptimizer
from tracks.track_a.agent import TrackAOrchestrator
from tracks.track_b.agent import TrackBOrchestrator
from tracks.track_c.agent import TrackCOrchestrator

async def interactive_session():
    llm = LLMService()
    optimizer = TokenOptimizer()
    
    print("========================================")
    print("   MULTI-AGENT INTERACTIVE TERMINAL")
    print("========================================")
    print("Choose a Track to interact with:")
    print("1. [Track A] Customer Support Agent")
    print("2. [Track B] Content Production Agent")
    print("3. [Track C] Automated QA Specialist")
    print("----------------------------------------")
    
    choice = input("Enter choice (1, 2, or 3): ").strip()
    
    if choice == '1':
        orchestrator = TrackAOrchestrator(llm, optimizer)
        track_name = "Customer Support"
    elif choice == '2':
        orchestrator = TrackBOrchestrator(llm, optimizer)
        track_name = "Content Production"
    elif choice == '3':
        orchestrator = TrackCOrchestrator(llm, optimizer)
        track_name = "QA Specialist"
    else:
        print("Invalid choice. Exiting.")
        return

    print(f"\n--- {track_name} Agent is Online ---")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ['exit', 'quit']:
            print("Goodbye!")
            break
        
        if not user_input:
            continue
            
        print(f"\n{track_name} is processing...")
        
        # We use the 'run' method of the chosen orchestrator
        # Note: These orchestrators are currently scripted for specific flows.
        # For a truly 'interactive' chat, we call the execute_step directly.
        
        response = await orchestrator.execute_step(
            agent_name=f"{track_name} Interactive Agent",
            task="Respond to the user's query based on your specialized domain knowledge.",
            context=user_input
        )
        
        print(f"\nAgent: {response}\n")

if __name__ == "__main__":
    try:
        asyncio.run(interactive_session())
    except KeyboardInterrupt:
        print("\nSession ended.")
