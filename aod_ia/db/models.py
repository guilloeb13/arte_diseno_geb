"""
Database Models for AOD-IA System
Stores operational design artifacts, OODA loop data, and doctrinal analysis
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship, declarative_base
import enum

Base = declarative_base()


class OperationStatus(str, enum.Enum):
    """Operation lifecycle status"""
    INITIATED = "initiated"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class OperationalDesign(Base):
    """
    Main operational design session
    Tracks the entire design process from OFD to COAs
    """
    __tablename__ = "operational_designs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    domain = Column(String(100))  # military, business, aviation, security
    status = Column(String(50), default=OperationStatus.INITIATED.value)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    ofd = relationship("OFD", back_populates="design", uselist=False)
    problem = relationship("OperationalProblem", back_populates="design", uselist=False)
    pmesii = relationship("PMESII", back_populates="design", uselist=False)
    mettc = relationship("METTC", back_populates="design", uselist=False)
    actors = relationship("Actor", back_populates="design")
    cog = relationship("CenterOfGravity", back_populates="design", uselist=False)
    coas = relationship("COA", back_populates="design")
    ooda_cycles = relationship("OODACycle", back_populates="design")


class OFD(Base):
    """
    Objetivo Final Deseado (Desired End State)
    The ultimate objective of the operation
    """
    __tablename__ = "ofd"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("operational_designs.id"))

    original_text = Column(Text, nullable=False)
    refined_text = Column(Text, nullable=True)

    # FAA Criteria (Factible, Aceptable, Adecuado)
    is_feasible = Column(String(10))  # yes/no/partial
    is_acceptable = Column(String(10))
    is_adequate = Column(String(10))

    feasibility_analysis = Column(Text)
    acceptability_analysis = Column(Text)
    adequacy_analysis = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    design = relationship("OperationalDesign", back_populates="ofd")


class OperationalProblem(Base):
    """
    Problema Operacional
    Defines the operational problem based on CAVII doctrine
    """
    __tablename__ = "operational_problems"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("operational_designs.id"))

    problem_statement = Column(Text, nullable=False)
    problem_frame = Column(Text)  # Marco del problema

    # CAVII Framework elements
    current_state = Column(Text)
    desired_state = Column(Text)
    strategic_tension = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)

    design = relationship("OperationalDesign", back_populates="problem")


class PMESII(Base):
    """
    PMESII-PT Analysis
    Political, Military, Economic, Social, Information, Infrastructure, Physical Environment, Time
    """
    __tablename__ = "pmesii"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("operational_designs.id"))

    political = Column(JSON)  # Stores detailed political analysis
    military = Column(JSON)
    economic = Column(JSON)
    social = Column(JSON)
    information = Column(JSON)
    infrastructure = Column(JSON)
    physical_environment = Column(JSON)
    time = Column(JSON)

    # For aviation domain
    airspace_analysis = Column(JSON, nullable=True)  # FUA, ATS, NOTAM
    meteorological_risks = Column(JSON, nullable=True)
    air_threats = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    design = relationship("OperationalDesign", back_populates="pmesii")


class METTC(Base):
    """
    METT-TC Analysis
    Mission, Enemy, Terrain/Weather, Troops, Time, Civil considerations
    """
    __tablename__ = "mettc"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("operational_designs.id"))

    mission = Column(JSON)
    enemy = Column(JSON)  # Or adversary/competitor
    terrain_weather = Column(JSON)
    troops_support = Column(JSON)
    time_available = Column(JSON)
    civil_considerations = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)

    design = relationship("OperationalDesign", back_populates="mettc")


class Actor(Base):
    """
    Actors in the operational environment
    Includes interests, tensions, and harmonies
    """
    __tablename__ = "actors"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("operational_designs.id"))

    name = Column(String(255), nullable=False)
    actor_type = Column(String(100))  # friendly, adversary, neutral, competitor

    interests = Column(JSON)
    capabilities = Column(JSON)
    limitations = Column(JSON)

    # Relations with other actors
    tensions = Column(JSON)  # List of tensions with other actors
    harmonies = Column(JSON)  # List of harmonies/alignments

    created_at = Column(DateTime, default=datetime.utcnow)

    design = relationship("OperationalDesign", back_populates="actors")


class CenterOfGravity(Base):
    """
    Centro de Gravedad (Center of Gravity) - Eikmeier Method
    Critical capabilities, requirements, and vulnerabilities
    """
    __tablename__ = "center_of_gravity"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("operational_designs.id"))

    # For own forces
    friendly_cog = Column(String(500))
    friendly_critical_capabilities = Column(JSON)
    friendly_critical_requirements = Column(JSON)
    friendly_critical_vulnerabilities = Column(JSON)

    # For adversary/competitor
    adversary_cog = Column(String(500))
    adversary_critical_capabilities = Column(JSON)
    adversary_critical_requirements = Column(JSON)
    adversary_critical_vulnerabilities = Column(JSON)

    # Eikmeier analysis
    critical_nodes = Column(JSON)
    critical_functions = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)

    design = relationship("OperationalDesign", back_populates="cog")


class COA(Base):
    """
    Course of Action (Línea de Acción)
    Evaluated operational approaches
    """
    __tablename__ = "coas"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("operational_designs.id"))

    name = Column(String(255), nullable=False)
    description = Column(Text)

    # COA Type
    coa_type = Column(String(100))  # direct, indirect, sequential, parallel

    # LOE (Lines of Effort)
    lines_of_effort = Column(JSON)

    # Effects
    direct_effects = Column(JSON)
    indirect_effects = Column(JSON)

    # Evaluation criteria
    advantages = Column(JSON)
    disadvantages = Column(JSON)
    required_resources = Column(JSON)
    risks = Column(JSON)

    # Scores
    feasibility_score = Column(Float, nullable=True)
    acceptability_score = Column(Float, nullable=True)
    suitability_score = Column(Float, nullable=True)
    overall_score = Column(Float, nullable=True)

    # Wargaming results
    wargaming_results = Column(JSON, nullable=True)

    selected = Column(String(10), default="no")  # yes/no

    created_at = Column(DateTime, default=datetime.utcnow)

    design = relationship("OperationalDesign", back_populates="coas")


class OODACycle(Base):
    """
    OODA Loop Cycle Instance
    Observe-Orient-Decide-Act iterations
    """
    __tablename__ = "ooda_cycles"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("operational_designs.id"))

    cycle_number = Column(Integer, default=1)

    # Observe
    observations = Column(JSON)
    environmental_data = Column(JSON)

    # Orient
    orientation_analysis = Column(JSON)
    mental_models = Column(JSON)

    # Decide
    decision_criteria = Column(JSON)
    selected_coa = Column(String(255), nullable=True)
    decision_rationale = Column(Text)

    # Act
    actions_taken = Column(JSON)
    execution_plan = Column(JSON)

    timestamp = Column(DateTime, default=datetime.utcnow)

    design = relationship("OperationalDesign", back_populates="ooda_cycles")


class Report(Base):
    """
    Generated doctrinal reports
    """
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("operational_designs.id"))

    report_type = Column(String(100))  # full_design, cog_analysis, coa_comparison, etc.
    title = Column(String(500))
    content = Column(Text)  # Markdown formatted
    format = Column(String(50), default="markdown")  # markdown, pdf, json

    generated_at = Column(DateTime, default=datetime.utcnow)
