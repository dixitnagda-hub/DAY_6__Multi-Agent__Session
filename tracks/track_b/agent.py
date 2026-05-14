from core.orchestrator import BaseOrchestrator

class TrackBOrchestrator(BaseOrchestrator):
    """
    Orchestrator for Track B: Content Production.
    """
    
    async def run(self, topic: str):
        print(f"--- Starting Track B for Topic: {topic} ---")
        
        # 1. Editor Agent
        brief = await self.execute_step(
            agent_name="Editor Agent",
            task="Create a detailed content brief (outline) for a blog post on the given topic.",
            context=topic
        )
        self.update_state("brief", brief)
        print(f"Brief Created.")

        # 2. Writer Agent
        article = await self.execute_step(
            agent_name="Writer Agent",
            task="Generate a full 500-word blog post based on the provided brief.",
            context=brief
        )
        self.update_state("article", article)
        print(f"Article Generated.")

        # 3. Reviewer Agent
        review = await self.execute_step(
            agent_name="Reviewer Agent",
            task="Review the article for tone, grammar, and SEO. Suggest fixes if needed.",
            context=article
        )
        self.update_state("review", review)
        print(f"Review Completed.")

        # 4. Publisher Agent
        publish_status = await self.execute_step(
            agent_name="Publisher Agent",
            task="Format the final content for publishing and mark as 'READY TO PUBLISH'.",
            context=f"Article: {article}\nReview: {review}"
        )
        self.update_state("publish_status", publish_status)
        print(f"Publisher Check: {publish_status}")

        return {
            "brief": self.get_state("brief"),
            "article": self.get_state("article"),
            "publish_status": self.get_state("publish_status")
        }
