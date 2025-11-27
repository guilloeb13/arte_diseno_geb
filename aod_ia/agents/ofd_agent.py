"""
OFD Agent - Objetivo Final Deseado (Desired End State)
Validates and refines the ultimate operational objective
Applies FAA criteria (Factible, Aceptable, Adecuado)
"""

from typing import Dict, Any, Optional
from loguru import logger
from sqlalchemy.orm import Session

from ..ai.ollama_client import get_ollama_client
from ..db.models import OFD, OperationalDesign


class OFDAgent:
    """
    Agent responsible for defining and validating the Desired End State
    """

    def __init__(self, model: str = "llama3"):
        """
        Initialize OFD Agent

        Args:
            model: Ollama model to use
        """
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("OFDAgent initialized")

    def analyze_ofd(
        self,
        ofd_text: str,
        domain: str = "military",
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analyze and validate an OFD statement

        Args:
            ofd_text: Original OFD text
            domain: operational domain (military, business, aviation, security)
            context: Additional contextual information

        Returns:
            Analysis results with FAA validation
        """
        logger.info(f"Analyzing OFD for domain: {domain}")

        system_prompt = f"""You are a military operational design expert specializing in {domain} operations.
Your task is to analyze an Objetivo Final Deseado (Desired End State) and validate it against doctrinal criteria.

Apply the FAA criteria:
- FACTIBLE (Feasible): Can it be achieved with available resources and within constraints?
- ACEPTABLE (Acceptable): Are the costs and risks acceptable relative to the expected outcome?
- ADECUADO (Adequate): Does it fully resolve the problem and achieve strategic aims?

Provide detailed analysis in Spanish for military doctrine compatibility."""

        prompt = f"""
Analiza el siguiente Objetivo Final Deseado (OFD):

"{ofd_text}"

Dominio: {domain}

Realiza un análisis doctrinal completo según los criterios FAA:

1. FACTIBILIDAD:
   - ¿Es alcanzable con los recursos disponibles?
   - ¿Los plazos son realistas?
   - ¿Las capacidades requeridas están disponibles?

2. ACEPTABILIDAD:
   - ¿Los costos son proporcionales al resultado esperado?
   - ¿Los riesgos son manejables?
   - ¿Las bajas/pérdidas esperadas son aceptables?

3. ADECUACIÓN:
   - ¿Resuelve completamente el problema operacional?
   - ¿Alcanza los objetivos estratégicos superiores?
   - ¿Es suficientemente específico y medible?

Proporciona también una VERSIÓN REFINADA del OFD que mejore su formulación doctrinal.
"""

        if context:
            prompt += f"\n\nContexto adicional:\n{context}"

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        # Parse response
        result = {
            "original_ofd": ofd_text,
            "domain": domain,
            "feasibility": {
                "assessment": response.get("factibilidad", {}).get("evaluacion", "unknown"),
                "analysis": response.get("factibilidad", {}).get("analisis", ""),
                "score": response.get("factibilidad", {}).get("puntuacion", 0)
            },
            "acceptability": {
                "assessment": response.get("aceptabilidad", {}).get("evaluacion", "unknown"),
                "analysis": response.get("aceptabilidad", {}).get("analisis", ""),
                "score": response.get("aceptabilidad", {}).get("puntuacion", 0)
            },
            "adequacy": {
                "assessment": response.get("adecuacion", {}).get("evaluacion", "unknown"),
                "analysis": response.get("adecuacion", {}).get("analisis", ""),
                "score": response.get("adecuacion", {}).get("puntuacion", 0)
            },
            "refined_ofd": response.get("ofd_refinado", ofd_text),
            "recommendations": response.get("recomendaciones", []),
            "overall_validation": response.get("validacion_general", "pending")
        }

        logger.info(f"OFD analysis completed: {result['overall_validation']}")
        return result

    def refine_ofd(
        self,
        ofd_text: str,
        issues: list[str],
        domain: str = "military"
    ) -> str:
        """
        Refine an OFD based on identified issues

        Args:
            ofd_text: Original OFD
            issues: List of issues to address
            domain: Operational domain

        Returns:
            Refined OFD text
        """
        system_prompt = f"""You are an expert in operational design for {domain} operations.
Refine the given OFD to address specific doctrinal deficiencies."""

        issues_str = "\n".join([f"- {issue}" for issue in issues])

        prompt = f"""
Refina el siguiente OFD para corregir estos problemas:

OFD Original: "{ofd_text}"

Problemas identificados:
{issues_str}

Proporciona un OFD mejorado que:
1. Sea específico, medible y alcanzable
2. Cumpla con criterios FAA
3. Use lenguaje doctrinario apropiado
4. Esté orientado a resultados estratégicos

Responde SOLO con el OFD refinado, sin explicaciones adicionales.
"""

        refined = self.ollama.query(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.4
        )

        return refined.strip()

    def save_to_db(
        self,
        db: Session,
        design_id: int,
        analysis_result: Dict[str, Any]
    ) -> OFD:
        """
        Save OFD analysis to database

        Args:
            db: Database session
            design_id: Operational design ID
            analysis_result: Analysis results from analyze_ofd

        Returns:
            Created OFD record
        """
        ofd = OFD(
            design_id=design_id,
            original_text=analysis_result["original_ofd"],
            refined_text=analysis_result["refined_ofd"],
            is_feasible=analysis_result["feasibility"]["assessment"],
            is_acceptable=analysis_result["acceptability"]["assessment"],
            is_adequate=analysis_result["adequacy"]["assessment"],
            feasibility_analysis=analysis_result["feasibility"]["analysis"],
            acceptability_analysis=analysis_result["acceptability"]["analysis"],
            adequacy_analysis=analysis_result["adequacy"]["analysis"]
        )

        db.add(ofd)
        db.commit()
        db.refresh(ofd)

        logger.info(f"OFD saved to database: ID {ofd.id}")
        return ofd

    def validate_for_domain(
        self,
        ofd_text: str,
        domain: str
    ) -> Dict[str, Any]:
        """
        Domain-specific OFD validation

        Args:
            ofd_text: OFD to validate
            domain: Specific domain (military, aviation, business, security)

        Returns:
            Domain-specific validation results
        """
        domain_specific_criteria = {
            "military": [
                "Define operational terrain clearly",
                "Specify force disposition end state",
                "Include adversary neutralization criteria",
                "Address civilian considerations"
            ],
            "aviation": [
                "Define airspace control requirements",
                "Specify safety and security levels",
                "Include traffic flow targets",
                "Address regulatory compliance"
            ],
            "business": [
                "Define market position targets",
                "Specify financial metrics",
                "Include competitive advantage goals",
                "Address stakeholder satisfaction"
            ],
            "security": [
                "Define threat reduction levels",
                "Specify protected assets status",
                "Include response capability targets",
                "Address risk mitigation goals"
            ]
        }

        criteria = domain_specific_criteria.get(domain, domain_specific_criteria["military"])

        system_prompt = f"""You are a {domain} operations expert.
Validate the OFD against domain-specific requirements."""

        criteria_str = "\n".join([f"- {c}" for c in criteria])

        prompt = f"""
Valida el siguiente OFD para operaciones de {domain}:

"{ofd_text}"

Criterios específicos del dominio:
{criteria_str}

Evalúa si el OFD cumple con cada criterio y proporciona retroalimentación específica.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.4
        )

        return {
            "domain": domain,
            "criteria_met": response.get("criterios_cumplidos", []),
            "criteria_missing": response.get("criterios_faltantes", []),
            "domain_score": response.get("puntuacion_dominio", 0),
            "domain_recommendations": response.get("recomendaciones", [])
        }
