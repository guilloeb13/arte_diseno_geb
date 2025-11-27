"""
AOD Router
API endpoints for operational design operations
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from loguru import logger
from typing import List

from ..db.database import get_db
from ..db.models import OperationalDesign, Report
from ..core.loop_manager import OODALoopManager
from ..core.task_router import TaskRouter
from .schemas import (
    OperationalDesignCreate,
    OperationalDesignResponse,
    OFDAnalysisRequest,
    OFDAnalysisResponse,
    ProblemConstructionRequest,
    ProblemConstructionResponse,
    PMESIIAnalysisRequest,
    PMESIIAnalysisResponse,
    CoGAnalysisRequest,
    CoGAnalysisResponse,
    COAGenerationRequest,
    COAResponse,
    OODAObserveRequest,
    OODAOrientRequest,
    OODADecideRequest,
    OODAActRequest,
    FullDesignProcessRequest,
    FullDesignProcessResponse,
    ReportResponse
)

router = APIRouter()


@router.post("/design/create", response_model=OperationalDesignResponse)
async def create_operational_design(
    design: OperationalDesignCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new operational design session
    """
    try:
        loop_manager = OODALoopManager(db)
        design_record = loop_manager.create_operational_design(
            name=design.name,
            description=design.description,
            domain=design.domain
        )

        logger.info(f"Created operational design: {design_record.id}")
        return design_record

    except Exception as e:
        logger.error(f"Failed to create operational design: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ofd", response_model=OFDAnalysisResponse)
async def analyze_ofd(
    request: OFDAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze Objetivo Final Deseado (OFD)
    """
    try:
        task_router = TaskRouter()
        ofd_agent = task_router.get_agent('ofd')

        result = ofd_agent.analyze_ofd(
            ofd_text=request.ofd_text,
            domain=request.domain,
            context=request.context
        )

        logger.info("OFD analysis completed")
        return result

    except Exception as e:
        logger.error(f"OFD analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/problem", response_model=ProblemConstructionResponse)
async def construct_problem(
    request: ProblemConstructionRequest,
    db: Session = Depends(get_db)
):
    """
    Construct operational problem
    """
    try:
        task_router = TaskRouter()
        problem_agent = task_router.get_agent('problem')

        result = problem_agent.construct_problem(
            ofd=request.ofd,
            current_situation=request.current_situation,
            domain=request.domain
        )

        logger.info("Problem construction completed")
        return result

    except Exception as e:
        logger.error(f"Problem construction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pmesii", response_model=PMESIIAnalysisResponse)
async def analyze_pmesii(
    request: PMESIIAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    Conduct PMESII-PT analysis
    """
    try:
        task_router = TaskRouter()
        pmesii_agent = task_router.get_agent('pmesii')

        result = pmesii_agent.analyze_environment(
            area_of_operations=request.area_of_operations,
            domain=request.domain,
            timeframe=request.timeframe
        )

        logger.info("PMESII analysis completed")
        return result

    except Exception as e:
        logger.error(f"PMESII analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cog", response_model=CoGAnalysisResponse)
async def analyze_cog(
    request: CoGAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze Center of Gravity (Eikmeier method)
    """
    try:
        task_router = TaskRouter()
        cog_agent = task_router.get_agent('cog')

        result = cog_agent.analyze_cog(
            actor_name=request.actor_name,
            actor_data=request.actor_data,
            objective=request.objective,
            domain=request.domain
        )

        logger.info("CoG analysis completed")
        return result

    except Exception as e:
        logger.error(f"CoG analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cog/details/{design_id}")
async def get_cog_details(
    design_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed CoG analysis for a design
    """
    try:
        design = db.query(OperationalDesign).filter(
            OperationalDesign.id == design_id
        ).first()

        if not design:
            raise HTTPException(status_code=404, detail="Design not found")

        if not design.cog:
            raise HTTPException(status_code=404, detail="CoG analysis not found for this design")

        cog = design.cog

        return {
            "friendly_cog": cog.friendly_cog,
            "friendly_critical_capabilities": cog.friendly_critical_capabilities,
            "friendly_critical_requirements": cog.friendly_critical_requirements,
            "friendly_critical_vulnerabilities": cog.friendly_critical_vulnerabilities,
            "adversary_cog": cog.adversary_cog,
            "adversary_critical_capabilities": cog.adversary_critical_capabilities,
            "adversary_critical_requirements": cog.adversary_critical_requirements,
            "adversary_critical_vulnerabilities": cog.adversary_critical_vulnerabilities,
            "critical_nodes": cog.critical_nodes,
            "critical_functions": cog.critical_functions
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get CoG details: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/coa", response_model=List[COAResponse])
async def generate_coas(
    request: COAGenerationRequest,
    db: Session = Depends(get_db)
):
    """
    Generate Courses of Action
    """
    try:
        task_router = TaskRouter()
        coa_agent = task_router.get_agent('coa')

        result = coa_agent.generate_coas(
            ofd=request.ofd,
            problem_statement=request.problem_statement,
            cog_analysis=request.cog_analysis,
            operational_context=request.operational_context,
            num_coas=request.num_coas
        )

        logger.info(f"Generated {len(result)} COAs")
        return result

    except Exception as e:
        logger.error(f"COA generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ooda/observe")
async def ooda_observe(
    request: OODAObserveRequest,
    db: Session = Depends(get_db)
):
    """
    OODA Loop - OBSERVE phase
    """
    try:
        task_router = TaskRouter()
        ooda_agent = task_router.get_agent('ooda')

        result = ooda_agent.observe(
            intelligence_reports=request.intelligence_reports,
            sensor_data=request.sensor_data,
            situation_reports=request.situation_reports
        )

        logger.info("OODA OBSERVE completed")
        return result

    except Exception as e:
        logger.error(f"OODA OBSERVE failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ooda/orient")
async def ooda_orient(
    request: OODAOrientRequest,
    db: Session = Depends(get_db)
):
    """
    OODA Loop - ORIENT phase
    """
    try:
        task_router = TaskRouter()
        ooda_agent = task_router.get_agent('ooda')

        result = ooda_agent.orient(
            observations=request.observations,
            pmesii_analysis=request.pmesii_analysis,
            cog_analysis=request.cog_analysis
        )

        logger.info("OODA ORIENT completed")
        return result

    except Exception as e:
        logger.error(f"OODA ORIENT failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ooda/decide")
async def ooda_decide(
    request: OODADecideRequest,
    db: Session = Depends(get_db)
):
    """
    OODA Loop - DECIDE phase
    """
    try:
        task_router = TaskRouter()
        ooda_agent = task_router.get_agent('ooda')

        result = ooda_agent.decide(
            orientation=request.orientation,
            available_coas=request.available_coas,
            decision_criteria=request.decision_criteria
        )

        logger.info("OODA DECIDE completed")
        return result

    except Exception as e:
        logger.error(f"OODA DECIDE failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ooda/act")
async def ooda_act(
    request: OODAActRequest,
    db: Session = Depends(get_db)
):
    """
    OODA Loop - ACT phase
    """
    try:
        task_router = TaskRouter()
        ooda_agent = task_router.get_agent('ooda')

        result = ooda_agent.act(
            decision=request.decision,
            execution_context=request.execution_context
        )

        logger.info("OODA ACT completed")
        return result

    except Exception as e:
        logger.error(f"OODA ACT failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/full-design", response_model=FullDesignProcessResponse)
async def execute_full_design_process(
    request: FullDesignProcessRequest,
    db: Session = Depends(get_db)
):
    """
    Execute complete operational design process from OFD to COA selection
    """
    try:
        loop_manager = OODALoopManager(db)

        result = loop_manager.execute_full_design_process(
            design_id=request.design_id,
            ofd_text=request.ofd_text,
            current_situation=request.current_situation,
            area_of_operations=request.area_of_operations,
            mission=request.mission,
            num_coas=request.num_coas
        )

        logger.info(f"Full design process completed for design {request.design_id}")

        return {
            "design_id": request.design_id,
            "ofd": result.get('ofd', {}),
            "problem": result.get('problem', {}),
            "pmesii": result.get('pmesii', {}),
            "cog_friendly": result.get('cog_friendly'),
            "cog_adversary": result.get('cog_adversary'),
            "coas": result.get('coas', []),
            "coa_comparison": result.get('coa_comparison', {}),
            "report": result.get('report', '')
        }

    except Exception as e:
        logger.error(f"Full design process failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report/{design_id}", response_model=List[ReportResponse])
async def get_reports(
    design_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all reports for an operational design
    """
    try:
        reports = db.query(Report).filter(
            Report.design_id == design_id
        ).all()

        if not reports:
            raise HTTPException(status_code=404, detail="No reports found for this design")

        logger.info(f"Retrieved {len(reports)} reports for design {design_id}")
        return reports

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get reports: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/actors/{design_id}")
async def get_actors(
    design_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all actors for an operational design
    """
    try:
        design = db.query(OperationalDesign).filter(
            OperationalDesign.id == design_id
        ).first()

        if not design:
            raise HTTPException(status_code=404, detail="Design not found")

        actors = design.actors

        result = [
            {
                "id": actor.id,
                "name": actor.name,
                "actor_type": actor.actor_type,
                "interests": actor.interests,
                "capabilities": actor.capabilities,
                "limitations": actor.limitations,
                "tensions": actor.tensions,
                "harmonies": actor.harmonies
            }
            for actor in actors
        ]

        logger.info(f"Retrieved {len(result)} actors for design {design_id}")
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get actors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/designs", response_model=List[OperationalDesignResponse])
async def list_designs(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """
    List all operational designs
    """
    try:
        designs = db.query(OperationalDesign).offset(skip).limit(limit).all()
        logger.info(f"Retrieved {len(designs)} designs")
        return designs

    except Exception as e:
        logger.error(f"Failed to list designs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/design/{design_id}", response_model=OperationalDesignResponse)
async def get_design(
    design_id: int,
    db: Session = Depends(get_db)
):
    """
    Get specific operational design
    """
    try:
        design = db.query(OperationalDesign).filter(
            OperationalDesign.id == design_id
        ).first()

        if not design:
            raise HTTPException(status_code=404, detail="Design not found")

        logger.info(f"Retrieved design {design_id}")
        return design

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get design: {e}")
        raise HTTPException(status_code=500, detail=str(e))
