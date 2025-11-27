"""
OODA Loop Manager
Orchestrates the complete operational design process
Manages workflow from OFD to final COA selection
"""

from typing import Dict, Any, Optional, List
from loguru import logger
from sqlalchemy.orm import Session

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
from ..db.models import OperationalDesign, OperationStatus


class OODALoopManager:
    """
    Central orchestrator for the AOD-IA system
    Manages the complete operational design workflow
    """

    def __init__(self, db: Session, model: str = "llama3"):
        """
        Initialize OODA Loop Manager

        Args:
            db: Database session
            model: Ollama model to use
        """
        self.db = db
        self.model = model

        # Initialize all agents
        self.ofd_agent = OFDAgent(model)
        self.problem_agent = ProblemAgent(model)
        self.pmesii_agent = PMESIIAgent(model)
        self.mettc_agent = METTCAgent(model)
        self.actors_agent = ActorsAgent(model)
        self.cog_agent = CoGAgent(model)
        self.vuln_agent = VulnerabilitiesAgent(model)
        self.coa_agent = COAAgent(model)
        self.wargaming_agent = WargamingAgent(model)
        self.ooda_agent = OODAAgent(model)
        self.report_agent = ReportAgent(model)

        logger.info("OODALoopManager initialized with all agents")

    def create_operational_design(
        self,
        name: str,
        description: str,
        domain: str = "military"
    ) -> OperationalDesign:
        """
        Create new operational design session

        Args:
            name: Design name
            description: Design description
            domain: Operational domain

        Returns:
            Created OperationalDesign record
        """
        design = OperationalDesign(
            name=name,
            description=description,
            domain=domain,
            status=OperationStatus.INITIATED.value
        )

        self.db.add(design)
        self.db.commit()
        self.db.refresh(design)

        logger.info(f"Created operational design: {design.id} - {name}")
        return design

    def execute_full_design_process(
        self,
        design_id: int,
        ofd_text: str,
        current_situation: str,
        area_of_operations: str,
        mission: str,
        num_coas: int = 3
    ) -> Dict[str, Any]:
        """
        Execute complete operational design process

        Args:
            design_id: Operational design ID
            ofd_text: Objetivo Final Deseado text
            current_situation: Current situation description
            area_of_operations: AO description
            mission: Mission statement
            num_coas: Number of COAs to generate

        Returns:
            Complete design results
        """
        logger.info(f"Executing full design process for design {design_id}")

        design = self.db.query(OperationalDesign).filter(
            OperationalDesign.id == design_id
        ).first()

        if not design:
            raise ValueError(f"Design {design_id} not found")

        design.status = OperationStatus.IN_PROGRESS.value
        self.db.commit()

        results = {}

        # Step 1: OFD Analysis
        logger.info("Step 1: Analyzing OFD")
        ofd_analysis = self.ofd_agent.analyze_ofd(
            ofd_text=ofd_text,
            domain=design.domain
        )
        ofd_record = self.ofd_agent.save_to_db(self.db, design_id, ofd_analysis)
        results['ofd'] = ofd_analysis

        # Step 2: Operational Problem
        logger.info("Step 2: Constructing operational problem")
        problem_analysis = self.problem_agent.construct_problem(
            ofd=ofd_analysis['refined_ofd'],
            current_situation=current_situation,
            domain=design.domain
        )
        problem_record = self.problem_agent.save_to_db(self.db, design_id, problem_analysis)
        results['problem'] = problem_analysis

        # Step 3: PMESII Analysis
        logger.info("Step 3: Conducting PMESII analysis")
        pmesii_analysis = self.pmesii_agent.analyze_environment(
            area_of_operations=area_of_operations,
            domain=design.domain
        )
        pmesii_record = self.pmesii_agent.save_to_db(self.db, design_id, pmesii_analysis)
        results['pmesii'] = pmesii_analysis

        # Step 4: METT-TC Analysis
        logger.info("Step 4: Conducting METT-TC analysis")
        mettc_analysis = self.mettc_agent.analyze_mettc(
            mission=mission,
            area_of_operations=area_of_operations,
            domain=design.domain
        )
        mettc_record = self.mettc_agent.save_to_db(self.db, design_id, mettc_analysis)
        results['mettc'] = mettc_analysis

        # Step 5: Actors Analysis
        logger.info("Step 5: Identifying actors")
        actors_list = self.actors_agent.identify_actors(
            operational_context=current_situation,
            domain=design.domain
        )
        tensions_harmonies = self.actors_agent.analyze_tensions_harmonies(actors_list)
        actors_records = self.actors_agent.save_actors_to_db(
            self.db, design_id, actors_list, tensions_harmonies
        )
        results['actors'] = actors_list
        results['tensions_harmonies'] = tensions_harmonies

        # Step 6: Center of Gravity Analysis
        logger.info("Step 6: Analyzing Center of Gravity")

        # Find friendly and adversary actors
        friendly_actor = next((a for a in actors_list if a.get('tipo') == 'friendly'), None)
        adversary_actor = next((a for a in actors_list if a.get('tipo') == 'adversary'), None)

        friendly_cog = None
        adversary_cog = None

        if friendly_actor:
            friendly_cog = self.cog_agent.analyze_cog(
                actor_name=friendly_actor.get('nombre', 'Friendly Forces'),
                actor_data=friendly_actor,
                objective=ofd_analysis['refined_ofd'],
                domain=design.domain
            )

        if adversary_actor:
            adversary_cog = self.cog_agent.analyze_cog(
                actor_name=adversary_actor.get('nombre', 'Adversary Forces'),
                actor_data=adversary_actor,
                objective=adversary_actor.get('intereses', {}).get('primarios', ['Unknown'])[0],
                domain=design.domain
            )

        if friendly_cog and adversary_cog:
            cog_record = self.cog_agent.save_to_db(self.db, design_id, friendly_cog, adversary_cog)
            results['cog_friendly'] = friendly_cog
            results['cog_adversary'] = adversary_cog

        # Step 7: Generate COAs
        logger.info("Step 7: Generating COAs")
        operational_context = {
            'pmesii': pmesii_analysis,
            'mettc': mettc_analysis,
            'actors': actors_list
        }

        coas = self.coa_agent.generate_coas(
            ofd=ofd_analysis['refined_ofd'],
            problem_statement=problem_analysis['problem_statement'],
            cog_analysis=adversary_cog if adversary_cog else {},
            operational_context=operational_context,
            num_coas=num_coas
        )
        results['coas'] = coas

        # Step 8: Evaluate COAs
        logger.info("Step 8: Evaluating COAs")
        coa_evaluations = []
        for coa in coas:
            evaluation = self.coa_agent.evaluate_coa(
                coa=coa,
                ofd=ofd_analysis['refined_ofd'],
                constraints=problem_analysis.get('problem_frame', {}).get('boundaries', []),
                available_resources=mettc_analysis.get('troops_support', {})
            )
            coa_evaluations.append(evaluation)

        results['coa_evaluations'] = coa_evaluations

        # Step 9: Compare COAs
        logger.info("Step 9: Comparing COAs")
        coa_comparison = self.coa_agent.compare_coas(coa_evaluations)
        results['coa_comparison'] = coa_comparison

        # Step 10: Save COAs to DB
        coa_records = self.coa_agent.save_coas_to_db(
            self.db, design_id, coas, coa_evaluations
        )

        # Mark selected COA
        selected_coa_name = coa_comparison.get('recommended_coa', '')
        for coa_record in coa_records:
            if coa_record.name == selected_coa_name:
                coa_record.selected = "yes"
        self.db.commit()

        # Step 11: Generate Reports
        logger.info("Step 11: Generating reports")
        full_report = self.report_agent.generate_full_operational_design(
            ofd_data=ofd_analysis,
            problem_data=problem_analysis,
            pmesii_data=pmesii_analysis,
            actors_data=actors_list,
            cog_data={'friendly_cog': friendly_cog, 'adversary_cog': adversary_cog} if friendly_cog and adversary_cog else {},
            coas_data=coas,
            selected_coa=selected_coa_name,
            domain=design.domain
        )

        report_record = self.report_agent.save_report_to_db(
            self.db,
            design_id,
            "full_operational_design",
            f"Diseño Operacional - {design.name}",
            full_report
        )

        results['report'] = full_report

        # Mark design as completed
        design.status = OperationStatus.COMPLETED.value
        self.db.commit()

        logger.info(f"Full design process completed for design {design_id}")
        return results

    def execute_ooda_cycle(
        self,
        design_id: int,
        cycle_number: int,
        intelligence_reports: List[str],
        sensor_data: Dict[str, Any],
        situation_reports: List[str]
    ) -> Dict[str, Any]:
        """
        Execute single OODA cycle for ongoing operations

        Args:
            design_id: Operational design ID
            cycle_number: Cycle number
            intelligence_reports: Intel reports
            sensor_data: Sensor/ISR data
            situation_reports: SITREPs

        Returns:
            OODA cycle results
        """
        logger.info(f"Executing OODA cycle {cycle_number} for design {design_id}")

        # Get design and its components
        design = self.db.query(OperationalDesign).filter(
            OperationalDesign.id == design_id
        ).first()

        if not design:
            raise ValueError(f"Design {design_id} not found")

        # Get PMESII and CoG for orientation
        pmesii = design.pmesii
        cog = design.cog
        coas = design.coas

        pmesii_dict = {
            'political': pmesii.political if pmesii else {},
            'military': pmesii.military if pmesii else {},
            'economic': pmesii.economic if pmesii else {},
        }

        cog_dict = {
            'adversary_cog': cog.adversary_cog if cog else '',
            'critical_vulnerabilities': cog.adversary_critical_vulnerabilities if cog else []
        }

        coas_list = [
            {
                'name': coa.name,
                'concept': coa.description,
                'overall_score': coa.overall_score,
                'feasibility_score': coa.feasibility_score,
                'risks': coa.risks
            }
            for coa in coas
        ]

        # Execute complete OODA cycle
        cycle_record = self.ooda_agent.complete_ooda_cycle(
            db=self.db,
            design_id=design_id,
            cycle_number=cycle_number,
            intelligence_reports=intelligence_reports,
            sensor_data=sensor_data,
            situation_reports=situation_reports,
            pmesii_analysis=pmesii_dict,
            cog_analysis=cog_dict,
            available_coas=coas_list,
            decision_criteria={'feasibility': 0.33, 'acceptability': 0.33, 'suitability': 0.34},
            execution_context={}
        )

        return {
            'cycle_number': cycle_number,
            'observations': cycle_record.observations,
            'orientation': cycle_record.orientation_analysis,
            'decision': {
                'selected_coa': cycle_record.selected_coa,
                'rationale': cycle_record.decision_rationale
            },
            'actions': cycle_record.actions_taken
        }
