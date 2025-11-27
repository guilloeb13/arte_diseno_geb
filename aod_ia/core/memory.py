"""
Memory System
Maintains tactical and strategic memory across OODA cycles
Stores operational context and lessons learned
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from loguru import logger
import json


class OperationalMemory:
    """
    Memory system for operational design context
    """

    def __init__(self):
        """
        Initialize operational memory
        """
        self.strategic_memory = {}  # Long-term strategic context
        self.tactical_memory = []   # Tactical observations and decisions
        self.lessons_learned = []   # Lessons from operations
        self.assumptions = {}       # Tracked assumptions and their validation
        logger.info("OperationalMemory initialized")

    def store_strategic_context(
        self,
        key: str,
        value: Any,
        source: str = "user"
    ) -> None:
        """
        Store strategic context information

        Args:
            key: Context key
            value: Context value
            source: Source of information
        """
        self.strategic_memory[key] = {
            'value': value,
            'source': source,
            'timestamp': datetime.utcnow().isoformat()
        }
        logger.debug(f"Stored strategic context: {key}")

    def get_strategic_context(self, key: str) -> Optional[Any]:
        """
        Retrieve strategic context

        Args:
            key: Context key

        Returns:
            Context value or None
        """
        context = self.strategic_memory.get(key)
        return context['value'] if context else None

    def store_tactical_observation(
        self,
        observation: Dict[str, Any],
        cycle_number: int
    ) -> None:
        """
        Store tactical observation from OODA cycle

        Args:
            observation: Observation data
            cycle_number: OODA cycle number
        """
        self.tactical_memory.append({
            'cycle': cycle_number,
            'timestamp': datetime.utcnow().isoformat(),
            'observation': observation
        })
        logger.debug(f"Stored tactical observation from cycle {cycle_number}")

    def get_recent_observations(self, num_cycles: int = 3) -> List[Dict[str, Any]]:
        """
        Get recent tactical observations

        Args:
            num_cycles: Number of recent cycles to retrieve

        Returns:
            List of recent observations
        """
        return self.tactical_memory[-num_cycles:] if self.tactical_memory else []

    def add_lesson_learned(
        self,
        lesson: str,
        context: str,
        category: str = "general"
    ) -> None:
        """
        Add lesson learned

        Args:
            lesson: Lesson description
            context: Context in which lesson was learned
            category: Lesson category
        """
        self.lessons_learned.append({
            'lesson': lesson,
            'context': context,
            'category': category,
            'timestamp': datetime.utcnow().isoformat()
        })
        logger.info(f"Lesson learned added: {category}")

    def get_lessons_by_category(self, category: str) -> List[Dict[str, Any]]:
        """
        Get lessons learned by category

        Args:
            category: Lesson category

        Returns:
            List of lessons
        """
        return [l for l in self.lessons_learned if l['category'] == category]

    def track_assumption(
        self,
        assumption: str,
        assumption_id: str,
        initial_confidence: float = 0.5
    ) -> None:
        """
        Track an operational assumption

        Args:
            assumption: Assumption text
            assumption_id: Unique ID for assumption
            initial_confidence: Initial confidence level (0-1)
        """
        self.assumptions[assumption_id] = {
            'assumption': assumption,
            'confidence': initial_confidence,
            'validation_history': [],
            'created_at': datetime.utcnow().isoformat(),
            'status': 'unvalidated'
        }
        logger.debug(f"Tracking assumption: {assumption_id}")

    def update_assumption(
        self,
        assumption_id: str,
        validation: str,
        new_confidence: float,
        evidence: str
    ) -> None:
        """
        Update assumption based on new evidence

        Args:
            assumption_id: Assumption ID
            validation: Validation result (confirmed/contradicted/uncertain)
            new_confidence: Updated confidence level
            evidence: Supporting evidence
        """
        if assumption_id not in self.assumptions:
            logger.warning(f"Assumption {assumption_id} not found")
            return

        self.assumptions[assumption_id]['validation_history'].append({
            'validation': validation,
            'confidence': new_confidence,
            'evidence': evidence,
            'timestamp': datetime.utcnow().isoformat()
        })

        self.assumptions[assumption_id]['confidence'] = new_confidence
        self.assumptions[assumption_id]['status'] = validation

        logger.info(f"Updated assumption {assumption_id}: {validation}")

    def get_unvalidated_assumptions(self) -> List[Dict[str, Any]]:
        """
        Get assumptions that need validation

        Returns:
            List of unvalidated assumptions
        """
        return [
            {'id': k, **v}
            for k, v in self.assumptions.items()
            if v['status'] == 'unvalidated'
        ]

    def get_contradicted_assumptions(self) -> List[Dict[str, Any]]:
        """
        Get assumptions that have been contradicted

        Returns:
            List of contradicted assumptions
        """
        return [
            {'id': k, **v}
            for k, v in self.assumptions.items()
            if v['status'] == 'contradicted'
        ]

    def search_memory(self, query: str) -> List[Dict[str, Any]]:
        """
        Search memory for relevant information

        Args:
            query: Search query

        Returns:
            Relevant memory items
        """
        results = []

        # Search strategic memory
        for key, value in self.strategic_memory.items():
            if query.lower() in str(value).lower():
                results.append({
                    'type': 'strategic',
                    'key': key,
                    'value': value
                })

        # Search tactical memory
        for obs in self.tactical_memory:
            if query.lower() in str(obs).lower():
                results.append({
                    'type': 'tactical',
                    'data': obs
                })

        # Search lessons learned
        for lesson in self.lessons_learned:
            if query.lower() in lesson['lesson'].lower() or query.lower() in lesson['context'].lower():
                results.append({
                    'type': 'lesson',
                    'data': lesson
                })

        logger.debug(f"Memory search for '{query}' returned {len(results)} results")
        return results

    def export_memory(self) -> str:
        """
        Export memory to JSON string

        Returns:
            JSON string of memory
        """
        memory_export = {
            'strategic_memory': self.strategic_memory,
            'tactical_memory': self.tactical_memory,
            'lessons_learned': self.lessons_learned,
            'assumptions': self.assumptions,
            'export_timestamp': datetime.utcnow().isoformat()
        }

        return json.dumps(memory_export, indent=2, ensure_ascii=False)

    def import_memory(self, memory_json: str) -> None:
        """
        Import memory from JSON string

        Args:
            memory_json: JSON string of memory
        """
        try:
            memory_data = json.loads(memory_json)

            self.strategic_memory = memory_data.get('strategic_memory', {})
            self.tactical_memory = memory_data.get('tactical_memory', [])
            self.lessons_learned = memory_data.get('lessons_learned', [])
            self.assumptions = memory_data.get('assumptions', {})

            logger.info("Memory imported successfully")
        except Exception as e:
            logger.error(f"Failed to import memory: {e}")
            raise

    def clear_tactical_memory(self) -> None:
        """
        Clear tactical memory (keep strategic)
        """
        self.tactical_memory = []
        logger.info("Tactical memory cleared")

    def get_summary(self) -> Dict[str, Any]:
        """
        Get memory summary statistics

        Returns:
            Summary statistics
        """
        return {
            'strategic_items': len(self.strategic_memory),
            'tactical_observations': len(self.tactical_memory),
            'lessons_learned': len(self.lessons_learned),
            'assumptions_tracked': len(self.assumptions),
            'unvalidated_assumptions': len(self.get_unvalidated_assumptions()),
            'contradicted_assumptions': len(self.get_contradicted_assumptions())
        }
