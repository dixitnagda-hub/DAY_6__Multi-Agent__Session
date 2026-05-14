from core.orchestrator import BaseOrchestrator

class TrackCOrchestrator(BaseOrchestrator):
    """
    Orchestrator for Track C: Automated QA Pipeline.
    """
    
    async def run(self, source_code: str):
        print(f"--- Starting Track C for QA ---")
        
        # 1. Code Reader Agent
        analysis = await self.execute_step(
            agent_name="Code Reader Agent",
            task="Analyze the following source code and explain its functionality concisely.",
            context=source_code
        )
        self.update_state("analysis", analysis)
        print(f"Code Analysis Done.")

        # 2. Bug Finder Agent
        bugs = await self.execute_step(
            agent_name="Bug Finder Agent",
            task="Identify potential bugs, security flaws, or performance issues in the code.",
            context=source_code
        )
        self.update_state("bugs", bugs)
        print(f"Bugs Identified.")

        # 3. Fix Writer Agent
        fixes = await self.execute_step(
            agent_name="Fix Writer Agent",
            task="Provide the corrected version of the code that fixes the identified bugs.",
            context=f"Code: {source_code}\nBugs: {bugs}"
        )
        self.update_state("fixes", fixes)
        print(f"Fixes Generated.")

        # 4. Test Generator Agent
        tests = await self.execute_step(
            agent_name="Test Generator Agent",
            task="Generate a set of unit tests (using pytest) to verify the fixes.",
            context=fixes
        )
        self.update_state("tests", tests)
        print(f"Tests Generated.")

        return {
            "analysis": self.get_state("analysis"),
            "bugs": self.get_state("bugs"),
            "fixes": self.get_state("fixes"),
            "tests": self.get_state("tests")
        }
