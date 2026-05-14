from core.orchestrator import BaseOrchestrator

class TrackAOrchestrator(BaseOrchestrator):
    """
    Orchestrator for Track A: Customer Support.
    """
    
    async def run(self, ticket_text: str):
        print(f"--- Starting Track A for Ticket ---")
        
        # 1. Classifier Agent
        classification = await self.execute_step(
            agent_name="Classifier Agent",
            task="Categorize the ticket as Billing, Technical, or General. Return ONLY the category.",
            context=ticket_text
        )
        self.update_state("category", classification.strip())
        print(f"Classification: {classification}")

        # 2. Responder Agent
        response_draft = await self.execute_step(
            agent_name="Responder Agent",
            task=f"Draft a polite and helpful response for a {self.get_state('category')} issue.",
            context=ticket_text
        )
        self.update_state("draft", response_draft)
        print(f"Response Drafted.")

        # 3. Escalator Agent
        escalation_status = await self.execute_step(
            agent_name="Escalator Agent",
            task="Decide if this issue needs human escalation. Return 'RESOLVED' or 'ESCALATE' with a reason.",
            context=f"Ticket: {ticket_text}\nDraft: {response_draft}"
        )
        self.update_state("escalation", escalation_status)
        print(f"Escalation Check: {escalation_status}")

        return {
            "category": self.get_state("category"),
            "draft": self.get_state("draft"),
            "escalation": self.get_state("escalation")
        }
