"""
Task Router
Routes analysis tasks to appropriate specialized agents
Manages agent coordination and sequencing
"""

from typing import Dict, Any, Optional, List
from loguru import logger

from ..agents.ofd_agent import OFDAgent
from ..agents.problem_agent import ProblemAgent
from ..agents.pmesii_agent import PMESIIAgent
from ..agents.mettc_agent import METTCAgent
from ..agents.actors_agent import ActorsAgent
from ..agents.cog_agent import CoGAgent
from ..agents.vulnerabilities_agent import VulnerabilitiesAgent
from ..agents.coa_agent import COAAgent
from ..agents.wargaming_agent import WargamingAgent
from ..agents.ooda_agent import OODAAgent
from ..agents.report_agent import ReportAgent


class TaskRouter:
    """
    Routes tasks to appropriate agents based on task type
    """

    def __init__(self, model: str = "llama3"):
        """
        Initialize Task Router

        Args:
            model: Ollama model for agents
        """
        self.model = model
        self.agents = {
            'ofd': OFDAgent(model),
            'problem': ProblemAgent(model),
            'pmesii': PMESIIAgent(model),
            'mettc': METTCAgent(model),
            'actors': ActorsAgent(model),
            'cog': CoGAgent(model),
            'vulnerabilities': VulnerabilitiesAgent(model),
            'coa': COAAgent(model),
            'wargaming': WargamingAgent(model),
            'ooda': OODAAgent(model),
            'report': ReportAgent(model)
        }
        logger.info("TaskRouter initialized with all agents")

    def route_task(
        self,
        task_type: str,
        task_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Route task to appropriate agent

        Args:
            task_type: Type of task (ofd, problem, pmesii, etc.)
            task_data: Task parameters

        Returns:
            Task result
        """
        logger.info(f"Routing task: {task_type}")

        if task_type not in self.agents:
            raise ValueError(f"Unknown task type: {task_type}")

        agent = self.agents[task_type]

        # Route to appropriate method based on task type
        if task_type == 'ofd':
            return agent.analyze_ofd(**task_data)

        elif task_type == 'problem':
            return agent.construct_problem(**task_data)

        elif task_type == 'pmesii':
            return agent.analyze_environment(**task_data)

        elif task_type == 'mettc':
            return agent.analyze_mettc(**task_data)

        elif task_type == 'actors':
            return agent.identify_actors(**task_data)

        elif task_type == 'cog':
            return agent.analyze_cog(**task_data)

        elif task_type == 'coa':
            return agent.generate_coas(**task_data)

        elif task_type == 'wargaming':
            return agent.wargame_coa(**task_data)

        elif task_type == 'ooda':
            return agent.observe(**task_data)

        elif task_type == 'report':
            return agent.generate_full_operational_design(**task_data)

        else:
            raise ValueError(f"No routing logic for task type: {task_type}")

    def get_agent(self, agent_type: str):
        """
        Get specific agent instance

        Args:
            agent_type: Agent type

        Returns:
            Agent instance
        """
        if agent_type not in self.agents:
            raise ValueError(f"Unknown agent type: {agent_type}")

        return self.agents[agent_type]

    def get_task_dependencies(self, task_type: str) -> List[str]:
        """
        Get task dependencies (what must be completed before this task)

        Args:
            task_type: Task type

        Returns:
            List of prerequisite task types
        """
        dependencies = {
            'ofd': [],
            'problem': ['ofd'],
            'pmesii': [],
            'mettc': [],
            'actors': ['pmesii'],
            'cog': ['actors'],
            'coa': ['ofd', 'problem', 'cog'],
            'wargaming': ['coa'],
            'ooda': ['pmesii', 'cog', 'coa'],
            'report': ['ofd', 'problem', 'pmesii', 'actors', 'cog', 'coa']
        }

        return dependencies.get(task_type, [])

    def validate_task_sequence(self, task_sequence: List[str]) -> bool:
        """
        Validate that task sequence respects dependencies

        Args:
            task_sequence: Ordered list of tasks

        Returns:
            True if valid sequence
        """
        completed = set()

        for task in task_sequence:
            dependencies = self.get_task_dependencies(task)

            for dep in dependencies:
                if dep not in completed:
                    logger.error(f"Task {task} depends on {dep} which hasn't been completed")
                    return False

            completed.add(task)

        logger.info("Task sequence is valid")
        return True
