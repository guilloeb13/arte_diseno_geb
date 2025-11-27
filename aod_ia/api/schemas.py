"""
Pydantic Schemas for API Request/Response
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


# Operational Design Schemas
class OperationalDesignCreate(BaseModel):
    name: str = Field(..., description="Name of the operational design")
    description: str = Field(..., description="Description of the design")
    domain: str = Field(default="military", description="Operational domain")


class OperationalDesignResponse(BaseModel):
    id: int
    name: str
    description: str
    domain: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# OFD Schemas
class OFDAnalysisRequest(BaseModel):
    ofd_text: str = Field(..., description="Objetivo Final Deseado text")
    domain: str = Field(default="military", description="Operational domain")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")


class OFDAnalysisResponse(BaseModel):
    original_ofd: str
    refined_ofd: str
    feasibility: Dict[str, Any]
    acceptability: Dict[str, Any]
    adequacy: Dict[str, Any]
    overall_validation: str


# Problem Schemas
class ProblemConstructionRequest(BaseModel):
    ofd: str = Field(..., description="Objetivo Final Deseado")
    current_situation: str = Field(..., description="Current operational situation")
    domain: str = Field(default="military")


class ProblemConstructionResponse(BaseModel):
    problem_statement: str
    current_state: str
    desired_state: str
    strategic_tension: Dict[str, Any]
    problem_frame: Dict[str, Any]


# PMESII Schemas
class PMESIIAnalysisRequest(BaseModel):
    area_of_operations: str = Field(..., description="Area of operations description")
    domain: str = Field(default="military")
    timeframe: str = Field(default="current", description="Analysis timeframe")


class PMESIIAnalysisResponse(BaseModel):
    political: Dict[str, Any]
    military: Dict[str, Any]
    economic: Dict[str, Any]
    social: Dict[str, Any]
    information: Dict[str, Any]
    infrastructure: Dict[str, Any]
    physical_environment: Dict[str, Any]
    time: Dict[str, Any]


# CoG Schemas
class CoGAnalysisRequest(BaseModel):
    actor_name: str = Field(..., description="Name of actor to analyze")
    actor_data: Dict[str, Any] = Field(..., description="Actor information")
    objective: str = Field(..., description="Actor's objective")
    domain: str = Field(default="military")


class CoGAnalysisResponse(BaseModel):
    actor: str
    center_of_gravity: Dict[str, Any]
    critical_capabilities: List[Dict[str, Any]]
    critical_requirements: List[Dict[str, Any]]
    critical_vulnerabilities: List[Dict[str, Any]]
    critical_nodes: List[Dict[str, Any]]


# COA Schemas
class COAGenerationRequest(BaseModel):
    ofd: str = Field(..., description="Objetivo Final Deseado")
    problem_statement: str = Field(..., description="Operational problem")
    cog_analysis: Dict[str, Any] = Field(..., description="CoG analysis")
    operational_context: Dict[str, Any] = Field(..., description="Operational context")
    num_coas: int = Field(default=3, description="Number of COAs to generate")


class COAResponse(BaseModel):
    name: str
    concept: str
    coa_type: str
    lines_of_effort: List[Any]
    direct_effects: List[Any]
    indirect_effects: List[Any]
    feasibility_score: Optional[float] = None
    acceptability_score: Optional[float] = None
    suitability_score: Optional[float] = None
    overall_score: Optional[float] = None


# OODA Schemas
class OODAObserveRequest(BaseModel):
    intelligence_reports: List[str] = Field(..., description="Intelligence reports")
    sensor_data: Dict[str, Any] = Field(..., description="Sensor/ISR data")
    situation_reports: List[str] = Field(..., description="SITREPs")


class OODAOrientRequest(BaseModel):
    observations: Dict[str, Any] = Field(..., description="Observations from OBSERVE phase")
    pmesii_analysis: Dict[str, Any] = Field(..., description="PMESII analysis")
    cog_analysis: Dict[str, Any] = Field(..., description="CoG analysis")


class OODADecideRequest(BaseModel):
    orientation: Dict[str, Any] = Field(..., description="Orientation analysis")
    available_coas: List[Dict[str, Any]] = Field(..., description="Available COAs")
    decision_criteria: Dict[str, Any] = Field(..., description="Decision criteria")


class OODAActRequest(BaseModel):
    decision: Dict[str, Any] = Field(..., description="Decision from DECIDE phase")
    execution_context: Dict[str, Any] = Field(..., description="Execution context")


# Full Design Process Schema
class FullDesignProcessRequest(BaseModel):
    design_id: int = Field(..., description="Operational design ID")
    ofd_text: str = Field(..., description="Objetivo Final Deseado")
    current_situation: str = Field(..., description="Current situation")
    area_of_operations: str = Field(..., description="Area of operations")
    mission: str = Field(..., description="Mission statement")
    num_coas: int = Field(default=3, description="Number of COAs to generate")


class FullDesignProcessResponse(BaseModel):
    design_id: int
    ofd: Dict[str, Any]
    problem: Dict[str, Any]
    pmesii: Dict[str, Any]
    cog_friendly: Optional[Dict[str, Any]] = None
    cog_adversary: Optional[Dict[str, Any]] = None
    coas: List[Dict[str, Any]]
    coa_comparison: Dict[str, Any]
    report: str


# Report Schema
class ReportResponse(BaseModel):
    id: int
    report_type: str
    title: str
    content: str
    format: str
    generated_at: datetime

    class Config:
        from_attributes = True


# Health Schema
class HealthResponse(BaseModel):
    status: str
    timestamp: str
    database: str
    ollama: str
