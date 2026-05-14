import re
import json
from typing import List, Dict, Any

class OptimizationMetrics:
    def __init__(self):
        self.original_length = 0
        self.compressed_length = 0

    @property
    def compression_ratio(self) -> float:
        if self.original_length == 0:
            return 1.0
        return self.compressed_length / self.original_length

    @property
    def characters_saved(self) -> int:
        return self.original_length - self.compressed_length

    def __str__(self):
        return f"Compression Ratio: {self.compression_ratio:.2f} | Chars Saved: {self.characters_saved}"

class ImportanceScorer:
    """
    Evaluates informational importance of messages using multi-factor scoring.
    """
    @staticmethod
    def score_message(message: Dict[str, str], index: int, total_messages: int) -> float:
        content = message.get("content", "")
        role = message.get("role", "user")
        
        score = 0.0
        
        # 1. Recency Score (up to 0.4)
        if total_messages > 0:
            recency = index / total_messages
            score += recency * 0.4
            
        # 2. Constraint Density (up to 0.3)
        constraint_keywords = r'(?i)\b(must|require|never|always|priority|constraint)\b'
        if re.search(constraint_keywords, content):
            score += 0.3
            
        # 3. Entity Richness (up to 0.2)
        # Matches typical filenames, classes, APIs
        entity_patterns = r'(\b[A-Z][a-zA-Z]+[A-Z][a-zA-Z]+\b|\b[\w-]+\.(py|js|ts|json|md)\b|\bAPI\b)'
        if len(re.findall(entity_patterns, content)) > 0:
            score += 0.2
            
        # 4. Failure Relevance (up to 0.2)
        failure_keywords = r'(?i)\b(error|exception|traceback|fail|failed|bug)\b'
        if re.search(failure_keywords, content):
            score += 0.2

        # 5. User Ownership (up to 0.1)
        # User messages carry more intent weight than assistant responses
        if role == "user":
            score += 0.1
            
        return min(score, 1.0)

    @staticmethod
    def categorize(score: float) -> str:
        if score > 0.8: return "CRITICAL"
        if score >= 0.6: return "HIGH"
        if score >= 0.3: return "MEDIUM"
        return "LOW"

class TokenOptimizer:
    """
    Adaptive Context Intelligence System (ACIS) - Phase 2
    Handles structural, semantic, and adaptive context compression.
    """

    def __init__(self):
        self.metrics = OptimizationMetrics()
        self.scorer = ImportanceScorer()

    def compress_text(self, text: str) -> str:
        """Backward compatibility for legacy calls"""
        return self.optimize_context(text)

    def optimize_context(self, text: str) -> str:
        """
        Runs the full Phase 1 compression pipeline (Structural).
        """
        if not text:
            return ""

        self.metrics.original_length += len(text)
        text = self._compress_code_blocks(text)
        text = self._minify_json_blocks(text)
        text = self._structural_cleanup(text)
        self.metrics.compressed_length += len(text)
        return text

    async def assemble_context(self, history: List[Dict[str, str]], llm_service) -> List[Dict[str, str]]:
        """
        Phase 2: Adaptive Context Assembly
        Routes messages based on importance scores.
        """
        if not history:
            return []

        assembled_history = []
        medium_messages = []
        total_msgs = len(history)

        for i, msg in enumerate(history):
            score = self.scorer.score_message(msg, i, total_msgs)
            category = self.scorer.categorize(score)

            if category == "CRITICAL":
                assembled_history.append(msg)
            elif category == "HIGH":
                optimized_content = self.optimize_context(msg.get("content", ""))
                assembled_history.append({"role": msg.get("role"), "content": optimized_content})
            elif category == "MEDIUM":
                medium_messages.append(f"{msg.get('role')}: {msg.get('content')}")
            else:
                # LOW: Archive / Drop
                continue

        # Semantic Deduplication for MEDIUM messages
        if medium_messages:
            deduped = await self._semantic_deduplicate(medium_messages, llm_service)
            if deduped:
                assembled_history.append({"role": "system", "content": f"Archived Context Summary:\n{deduped}"})

        return assembled_history

    async def _semantic_deduplicate(self, messages: List[str], llm_service) -> str:
        """
        Phase 2 - Semantic Deduplication via LLM
        """
        combined = "\n".join(messages)
        prompt = (
            "You are a semantic deduplication engine. Compress the following messages into a single, highly dense summary. "
            "Remove repeated meanings and conversational fluff. Retain all canonical facts and decisions.\n\n"
            f"Messages:\n{combined}"
        )
        
        try:
            summary = await llm_service.get_response(
                prompt=prompt, 
                system_prompt="You are an expert context compression system.",
                model="google/gemini-2.0-flash-lite-preview-02-05" 
            )
            return summary
        except Exception:
            # Fallback to simple join if LLM fails
            return " ".join([self.optimize_context(m) for m in messages])

    def _structural_cleanup(self, text: str) -> str:
        fluff_patterns = [r'(?i)\b(please|thanks a lot|thank you|can you maybe help me with)\b[!?.]*']
        for pattern in fluff_patterns:
            text = re.sub(pattern, '', text)
        lines = text.split('\n')
        cleaned_lines = [re.sub(r'[ \t]+', ' ', line).strip() for line in lines]
        text = '\n'.join(cleaned_lines)
        return re.sub(r'\n{3,}', '\n\n', text).strip()

    def _minify_json_blocks(self, text: str) -> str:
        def minify_match(match):
            try:
                parsed = json.loads(match.group(1))
                return "```json\n" + json.dumps(parsed, separators=(',', ':')) + "\n```"
            except json.JSONDecodeError:
                return match.group(0)
        return re.sub(r'```json\s*(.*?)\s*```', minify_match, text, flags=re.DOTALL)

    def _compress_code_blocks(self, text: str) -> str:
        def compress_python(match):
            lines = match.group(1).split('\n')
            cleaned = [line for line in lines if not line.lstrip().startswith('#') and line.strip()]
            return "```python\n" + '\n'.join(cleaned) + "\n```"
        return re.sub(r'```python\s*(.*?)\s*```', compress_python, text, flags=re.DOTALL)
