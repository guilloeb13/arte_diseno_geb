"""
PMESII-PT Agent
Political, Military, Economic, Social, Information, Infrastructure, Physical Environment, Time
Comprehensive operational environment analysis
"""

from typing import Dict, Any, Optional, List
from loguru import logger
from sqlalchemy.orm import Session

from ..ai.ollama_client import get_ollama_client
from ..db.models import PMESII


class PMESIIAgent:
    """
    Agent for comprehensive PMESII-PT operational environment analysis
    Supports military, aviation, business, and security domains
    """

    def __init__(self, model: str = "llama3"):
        """
        Initialize PMESII Agent

        Args:
            model: Ollama model to use
        """
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("PMESIIAgent initialized")

    def analyze_environment(
        self,
        area_of_operations: str,
        domain: str = "military",
        timeframe: str = "current",
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive PMESII-PT analysis

        Args:
            area_of_operations: Geographic/operational area description
            domain: Operational domain
            timeframe: Analysis timeframe (current, short-term, long-term)
            context: Additional context

        Returns:
            Complete PMESII-PT analysis
        """
        logger.info(f"Analyzing operational environment for {domain} domain")

        system_prompt = """You are an intelligence analyst and operational environment expert.
Conduct comprehensive PMESII-PT analysis:

- POLITICAL: Governance, power structures, diplomatic relations, policies
- MILITARY: Forces, capabilities, disposition, threats
- ECONOMIC: Systems, resources, trade, infrastructure dependencies
- SOCIAL: Demographics, culture, religion, education, public opinion
- INFORMATION: Media, communications, narratives, cyber domain
- INFRASTRUCTURE: Critical infrastructure, logistics, services
- PHYSICAL ENVIRONMENT: Geography, terrain, climate, natural resources
- TIME: Temporal factors, timelines, windows of opportunity

Provide detailed, actionable intelligence."""

        prompt = f"""
Realiza análisis PMESII-PT completo:

ÁREA DE OPERACIONES:
{area_of_operations}

DOMINIO: {domain}
MARCO TEMPORAL: {timeframe}

Analiza cada dimensión en profundidad:

1. POLÍTICO (Political):
   - Estructuras de gobierno y poder
   - Relaciones diplomáticas e internacionales
   - Políticas relevantes y legislación
   - Actores políticos clave
   - Estabilidad política

2. MILITAR (Military):
   - Fuerzas presentes (propias, aliadas, adversarias)
   - Capacidades militares
   - Disposición de fuerzas
   - Amenazas y riesgos militares
   - Balance de poder

3. ECONÓMICO (Economic):
   - Sistema económico
   - Recursos críticos
   - Comercio y dependencias
   - Infraestructura económica
   - Vulnerabilidades económicas

4. SOCIAL (Social):
   - Demografía y población
   - Cultura y religión
   - Educación y salud
   - Opinión pública
   - Tensiones sociales

5. INFORMACIÓN (Information):
   - Medios de comunicación
   - Narrativas dominantes
   - Dominio cyber
   - Desinformación y propaganda
   - Influencia informacional

6. INFRAESTRUCTURA (Infrastructure):
   - Infraestructura crítica
   - Sistemas de transporte
   - Energía y servicios
   - Dependencias y vulnerabilidades
   - Capacidad logística

7. ENTORNO FÍSICO (Physical Environment):
   - Geografía y terreno
   - Clima y meteorología
   - Recursos naturales
   - Consideraciones ambientales
   - Impacto en operaciones

8. TIEMPO (Time):
   - Factores temporales críticos
   - Ventanas de oportunidad
   - Plazos y restricciones
   - Ritmo operacional
   - Tendencias temporales

Para cada dimensión proporciona:
- Análisis actual
- Tendencias
- Oportunidades
- Amenazas
- Interdependencias con otras dimensiones
"""

        if context:
            prompt += f"\n\nCONTEXTO ADICIONAL:\n{context}"

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        result = {
            "political": {
                "analysis": response.get("politico", {}).get("analisis", ""),
                "key_actors": response.get("politico", {}).get("actores_clave", []),
                "stability": response.get("politico", {}).get("estabilidad", ""),
                "opportunities": response.get("politico", {}).get("oportunidades", []),
                "threats": response.get("politico", {}).get("amenazas", [])
            },
            "military": {
                "analysis": response.get("militar", {}).get("analisis", ""),
                "forces": response.get("militar", {}).get("fuerzas", []),
                "capabilities": response.get("militar", {}).get("capacidades", []),
                "threats": response.get("militar", {}).get("amenazas", []),
                "balance_of_power": response.get("militar", {}).get("balance_poder", "")
            },
            "economic": {
                "analysis": response.get("economico", {}).get("analisis", ""),
                "critical_resources": response.get("economico", {}).get("recursos_criticos", []),
                "dependencies": response.get("economico", {}).get("dependencias", []),
                "vulnerabilities": response.get("economico", {}).get("vulnerabilidades", [])
            },
            "social": {
                "analysis": response.get("social", {}).get("analisis", ""),
                "demographics": response.get("social", {}).get("demografia", {}),
                "cultural_factors": response.get("social", {}).get("factores_culturales", []),
                "public_opinion": response.get("social", {}).get("opinion_publica", ""),
                "tensions": response.get("social", {}).get("tensiones", [])
            },
            "information": {
                "analysis": response.get("informacion", {}).get("analisis", ""),
                "media_landscape": response.get("informacion", {}).get("panorama_medios", []),
                "narratives": response.get("informacion", {}).get("narrativas", []),
                "cyber_domain": response.get("informacion", {}).get("dominio_cyber", {}),
                "influence_operations": response.get("informacion", {}).get("operaciones_influencia", [])
            },
            "infrastructure": {
                "analysis": response.get("infraestructura", {}).get("analisis", ""),
                "critical_infrastructure": response.get("infraestructura", {}).get("infraestructura_critica", []),
                "transportation": response.get("infraestructura", {}).get("transporte", {}),
                "energy": response.get("infraestructura", {}).get("energia", {}),
                "vulnerabilities": response.get("infraestructura", {}).get("vulnerabilidades", [])
            },
            "physical_environment": {
                "analysis": response.get("entorno_fisico", {}).get("analisis", ""),
                "geography": response.get("entorno_fisico", {}).get("geografia", {}),
                "climate": response.get("entorno_fisico", {}).get("clima", {}),
                "natural_resources": response.get("entorno_fisico", {}).get("recursos_naturales", []),
                "operational_impact": response.get("entorno_fisico", {}).get("impacto_operacional", "")
            },
            "time": {
                "analysis": response.get("tiempo", {}).get("analisis", ""),
                "critical_timelines": response.get("tiempo", {}).get("lineas_tiempo_criticas", []),
                "windows_of_opportunity": response.get("tiempo", {}).get("ventanas_oportunidad", []),
                "temporal_constraints": response.get("tiempo", {}).get("restricciones_temporales", []),
                "trends": response.get("tiempo", {}).get("tendencias", [])
            },
            "interdependencies": response.get("interdependencias", []),
            "key_findings": response.get("hallazgos_clave", []),
            "domain": domain,
            "timeframe": timeframe
        }

        logger.info("PMESII-PT analysis completed")
        return result

    def analyze_aviation_specific(
        self,
        area_of_operations: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Aviation-specific PMESII analysis including airspace, ATS, NOTAM

        Args:
            area_of_operations: Airspace/area description
            context: Additional context

        Returns:
            Aviation-specific analysis
        """
        logger.info("Conducting aviation-specific environment analysis")

        system_prompt = """You are an aviation operations and airspace management expert.
Analyze the operational environment for aviation operations including:
- Airspace structure (FIR, TMA, CTR)
- ATS (Air Traffic Services) capabilities
- NOTAM critical information
- Meteorological conditions
- Air threats and risks
- Navigation aids
- Aerodrome infrastructure"""

        prompt = f"""
Análisis específico para operaciones aéreas:

ÁREA DE OPERACIONES:
{area_of_operations}

Analiza:

1. ESTRUCTURA DEL ESPACIO AÉREO:
   - FIR (Flight Information Region)
   - TMA (Terminal Maneuvering Area)
   - CTR (Control Zone)
   - Clasificación del espacio aéreo
   - Restricciones y zonas prohibidas

2. SERVICIOS DE TRÁNSITO AÉREO (ATS):
   - Capacidades ATC
   - Servicios de información de vuelo
   - Servicios de alerta
   - Cobertura radar
   - Comunicaciones

3. NOTAM CRÍTICOS:
   - Restricciones temporales
   - Cierres de aeródromos
   - Zonas peligrosas activas
   - Cambios en ayudas a la navegación
   - Ejercicios militares

4. CONDICIONES METEOROLÓGICAS:
   - Condiciones actuales
   - Pronósticos
   - Fenómenos peligrosos
   - Visibilidad y techos
   - Vientos y turbulencia

5. AMENAZAS AÉREAS:
   - Sistemas antiaéreos
   - Aeronaves hostiles
   - Drones no autorizados
   - Riesgos de colisión
   - Amenazas asimétricas

6. AYUDAS A LA NAVEGACIÓN:
   - VOR/DME/NDB disponibles
   - GNSS/GPS
   - ILS y aproximaciones de precisión
   - Estado operacional

7. INFRAESTRUCTURA AEROPORTUARIA:
   - Aeródromos utilizables
   - Longitudes de pista
   - Servicios de combustible
   - Facilidades de mantenimiento
   - Capacidad de operaciones nocturnas

Proporciona análisis detallado y recomendaciones operacionales.
"""

        if context:
            prompt += f"\n\nCONTEXTO:\n{context}"

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return {
            "airspace_structure": response.get("estructura_espacio_aereo", {}),
            "ats_services": response.get("servicios_ats", {}),
            "notam_critical": response.get("notam_criticos", []),
            "meteorological": response.get("meteorologico", {}),
            "air_threats": response.get("amenazas_aereas", []),
            "navigation_aids": response.get("ayudas_navegacion", []),
            "aerodrome_infrastructure": response.get("infraestructura_aeroportuaria", []),
            "operational_recommendations": response.get("recomendaciones_operacionales", [])
        }

    def identify_critical_factors(
        self,
        pmesii_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Identify critical factors from PMESII analysis

        Args:
            pmesii_data: Complete PMESII analysis

        Returns:
            List of critical factors affecting operations
        """
        system_prompt = """You are an operational analyst expert.
Identify the most critical factors from PMESII analysis that will:
- Significantly impact mission success
- Create opportunities for exploitation
- Pose major threats or risks
- Require immediate attention
- Drive operational decisions"""

        # Compile key findings from all dimensions
        summary = f"""
PMESII Analysis Summary:

Political: {pmesii_data.get('political', {}).get('analysis', '')[:200]}
Military: {pmesii_data.get('military', {}).get('analysis', '')[:200]}
Economic: {pmesii_data.get('economic', {}).get('analysis', '')[:200]}
Social: {pmesii_data.get('social', {}).get('analysis', '')[:200]}
Information: {pmesii_data.get('information', {}).get('analysis', '')[:200]}
Infrastructure: {pmesii_data.get('infrastructure', {}).get('analysis', '')[:200]}
Physical: {pmesii_data.get('physical_environment', {}).get('analysis', '')[:200]}
Time: {pmesii_data.get('time', {}).get('analysis', '')[:200]}
"""

        prompt = f"""
Del siguiente análisis PMESII, identifica los factores críticos:

{summary}

Para cada factor crítico identifica:
1. Dimensión PMESII de origen
2. Descripción del factor
3. Impacto en las operaciones (alto/medio/bajo)
4. Tipo (oportunidad/amenaza/neutral)
5. Urgencia (inmediata/corto plazo/largo plazo)
6. Acciones recomendadas

Prioriza los 10 factores más críticos.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return response.get("factores_criticos", [])

    def save_to_db(
        self,
        db: Session,
        design_id: int,
        pmesii_data: Dict[str, Any],
        aviation_data: Optional[Dict[str, Any]] = None
    ) -> PMESII:
        """
        Save PMESII analysis to database

        Args:
            db: Database session
            design_id: Operational design ID
            pmesii_data: PMESII analysis data
            aviation_data: Optional aviation-specific data

        Returns:
            Created PMESII record
        """
        pmesii = PMESII(
            design_id=design_id,
            political=pmesii_data.get("political", {}),
            military=pmesii_data.get("military", {}),
            economic=pmesii_data.get("economic", {}),
            social=pmesii_data.get("social", {}),
            information=pmesii_data.get("information", {}),
            infrastructure=pmesii_data.get("infrastructure", {}),
            physical_environment=pmesii_data.get("physical_environment", {}),
            time=pmesii_data.get("time", {})
        )

        if aviation_data:
            pmesii.airspace_analysis = aviation_data.get("airspace_structure", {})
            pmesii.meteorological_risks = aviation_data.get("meteorological", {})
            pmesii.air_threats = aviation_data.get("air_threats", [])

        db.add(pmesii)
        db.commit()
        db.refresh(pmesii)

        logger.info(f"PMESII analysis saved to database: ID {pmesii.id}")
        return pmesii
