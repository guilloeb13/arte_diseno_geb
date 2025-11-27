"""
Center of Gravity Agent (Centro de Gravedad)
Based on Eikmeier methodology
Identifies critical capabilities, requirements, and vulnerabilities
"""

from typing import Dict, Any, Optional, List
from loguru import logger
from sqlalchemy.orm import Session

from ..ai.ollama_client import get_ollama_client
from ..db.models import CenterOfGravity


class CoGAgent:
    """
    Agent for Center of Gravity analysis using Eikmeier method
    """

    def __init__(self, model: str = "llama3"):
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("CoGAgent initialized")

    def analyze_cog(
        self,
        actor_name: str,
        actor_data: Dict[str, Any],
        objective: str,
        domain: str = "military"
    ) -> Dict[str, Any]:
        """
        Conduct Center of Gravity analysis for an actor using Eikmeier method

        Args:
            actor_name: Name of actor being analyzed
            actor_data: Actor information
            objective: What the actor wants to achieve
            domain: Operational domain

        Returns:
            Complete CoG analysis
        """
        logger.info(f"Analyzing Center of Gravity for: {actor_name}")

        system_prompt = """You are an expert in Center of Gravity analysis using the Eikmeier methodology.

The Eikmeier method defines:
- CENTER of GRAVITY (CoG): The source of power that provides moral or physical strength, freedom of action, or will to act
- CRITICAL CAPABILITIES (CC): Primary abilities which merit the CoG to be identified as such
- CRITICAL REQUIREMENTS (CR): Essential conditions, resources, and means for a critical capability to function
- CRITICAL VULNERABILITIES (CV): Critical requirements that are vulnerable to attack or influence
- CRITICAL FACTORS (CF): Specific elements within critical requirements

Apply rigorous doctrinal analysis."""

        prompt = f"""
Análisis del Centro de Gravedad (Método Eikmeier):

ACTOR: {actor_name}
OBJETIVO DEL ACTOR: {objective}
DATOS DEL ACTOR: {actor_data}
DOMINIO: {domain}

Realiza análisis completo del Centro de Gravedad:

1. CENTRO DE GRAVEDAD (CoG):
   - Identifica la fuente primaria de poder del actor
   - ¿Qué le da fortaleza moral o física?
   - ¿Qué le proporciona libertad de acción?
   - ¿Qué genera su voluntad de actuar?

   El CoG debe ser:
   - Una característica, capacidad o localidad
   - La fuente de poder que si se elimina/neutraliza, degrada seriamente la capacidad del actor

2. CAPACIDADES CRÍTICAS (CC):
   - Identifica las capacidades primarias del CoG
   - ¿Qué puede hacer el CoG?
   - Funciones críticas que el CoG realiza
   - Por qué estas capacidades son críticas para el objetivo del actor

3. REQUISITOS CRÍTICOS (CR):
   - Para cada Capacidad Crítica, identifica:
   - Condiciones esenciales necesarias
   - Recursos esenciales necesarios
   - Medios esenciales necesarios
   - Sin estos requisitos, la CC no puede funcionar

4. VULNERABILIDADES CRÍTICAS (CV):
   - De los Requisitos Críticos, identifica cuáles son:
   - Deficientes o vulnerables
   - Accesibles para ataque/influencia
   - Si se ataca/neutraliza, la CC se degrada significativamente

5. NODOS CRÍTICOS:
   - Elementos específicos dentro de los CR
   - Instalaciones, recursos, personas clave
   - Sistemas de comando y control
   - Líneas de comunicación

6. FUNCIONES CRÍTICAS:
   - Procesos o actividades esenciales
   - Relaciones causa-efecto
   - Cadenas de dependencia

Proporciona análisis estructurado y detallado con justificación doctrinal.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        result = {
            "actor": actor_name,
            "objective": objective,
            "center_of_gravity": {
                "identification": response.get("centro_gravedad", {}).get("identificacion", ""),
                "justification": response.get("centro_gravedad", {}).get("justificacion", ""),
                "type": response.get("centro_gravedad", {}).get("tipo", "")  # moral/physical/both
            },
            "critical_capabilities": [],
            "critical_requirements": [],
            "critical_vulnerabilities": [],
            "critical_nodes": [],
            "critical_functions": []
        }

        # Parse critical capabilities
        for cc in response.get("capacidades_criticas", []):
            result["critical_capabilities"].append({
                "capability": cc.get("capacidad", ""),
                "description": cc.get("descripcion", ""),
                "importance": cc.get("importancia", ""),
                "cc_id": cc.get("id", "")
            })

        # Parse critical requirements
        for cr in response.get("requisitos_criticos", []):
            result["critical_requirements"].append({
                "requirement": cr.get("requisito", ""),
                "description": cr.get("descripcion", ""),
                "supports_cc": cr.get("apoya_cc", ""),  # Which CC does this support
                "type": cr.get("tipo", ""),  # condition/resource/means
                "cr_id": cr.get("id", "")
            })

        # Parse critical vulnerabilities
        for cv in response.get("vulnerabilidades_criticas", []):
            result["critical_vulnerabilities"].append({
                "vulnerability": cv.get("vulnerabilidad", ""),
                "description": cv.get("descripcion", ""),
                "related_cr": cv.get("cr_relacionado", ""),
                "exploitability": cv.get("explotabilidad", ""),  # high/medium/low
                "impact_if_exploited": cv.get("impacto", ""),
                "cv_id": cv.get("id", "")
            })

        # Parse critical nodes
        for node in response.get("nodos_criticos", []):
            result["critical_nodes"].append({
                "node": node.get("nodo", ""),
                "description": node.get("descripcion", ""),
                "node_type": node.get("tipo", ""),  # facility/system/person/organization
                "related_cr": node.get("cr_relacionado", ""),
                "location": node.get("ubicacion", ""),
                "node_id": node.get("id", "")
            })

        # Parse critical functions
        for func in response.get("funciones_criticas", []):
            result["critical_functions"].append({
                "function": func.get("funcion", ""),
                "description": func.get("descripcion", ""),
                "inputs": func.get("entradas", []),
                "outputs": func.get("salidas", []),
                "dependencies": func.get("dependencias", [])
            })

        logger.info(f"CoG analysis completed for {actor_name}")
        return result

    def generate_cog_diagram(
        self,
        cog_data: Dict[str, Any]
    ) -> str:
        """
        Generate text diagram of CoG analysis

        Args:
            cog_data: CoG analysis results

        Returns:
            Diagram as text
        """
        diagram = f"# CENTER OF GRAVITY ANALYSIS\n"
        diagram += f"## Actor: {cog_data['actor']}\n\n"

        diagram += f"### CENTER OF GRAVITY\n"
        diagram += f"{cog_data['center_of_gravity']['identification']}\n"
        diagram += f"*{cog_data['center_of_gravity']['justification']}*\n\n"

        diagram += f"### CRITICAL CAPABILITIES (CC)\n"
        for cc in cog_data['critical_capabilities']:
            diagram += f"- **[{cc['cc_id']}]** {cc['capability']}\n"
            diagram += f"  {cc['description']}\n\n"

        diagram += f"### CRITICAL REQUIREMENTS (CR)\n"
        for cr in cog_data['critical_requirements']:
            diagram += f"- **[{cr['cr_id']}]** {cr['requirement']} (supports: {cr['supports_cc']})\n"
            diagram += f"  Type: {cr['type']}\n"
            diagram += f"  {cr['description']}\n\n"

        diagram += f"### CRITICAL VULNERABILITIES (CV)\n"
        for cv in cog_data['critical_vulnerabilities']:
            diagram += f"- **[{cv['cv_id']}]** {cv['vulnerability']} ⚠️\n"
            diagram += f"  Related CR: {cv['related_cr']}\n"
            diagram += f"  Exploitability: {cv['exploitability']}\n"
            diagram += f"  Impact: {cv['impact_if_exploited']}\n\n"

        diagram += f"### CRITICAL NODES\n"
        for node in cog_data['critical_nodes']:
            diagram += f"- **[{node['node_id']}]** {node['node']} ({node['node_type']})\n"
            diagram += f"  {node['description']}\n"
            if node.get('location'):
                diagram += f"  Location: {node['location']}\n"
            diagram += f"\n"

        return diagram

    def compare_friendly_adversary_cog(
        self,
        friendly_cog: Dict[str, Any],
        adversary_cog: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Compare friendly and adversary Centers of Gravity

        Args:
            friendly_cog: Friendly CoG analysis
            adversary_cog: Adversary CoG analysis

        Returns:
            Comparative analysis
        """
        system_prompt = """You are an expert in comparative strategic analysis.
Compare the Centers of Gravity of friendly and adversary forces to identify:
- Relative strengths and weaknesses
- Opportunities for exploitation
- Protection priorities
- Strategic mismatches"""

        prompt = f"""
Compara los Centros de Gravedad:

AMIGO/PROPIO:
CoG: {friendly_cog['center_of_gravity']['identification']}
CVs: {[cv['vulnerability'] for cv in friendly_cog['critical_vulnerabilities']]}

ADVERSARIO:
CoG: {adversary_cog['center_of_gravity']['identification']}
CVs: {[cv['vulnerability'] for cv in adversary_cog['critical_vulnerabilities']]}

Analiza:

1. BALANCE ESTRATÉGICO:
   - Ventajas relativas
   - Desventajas relativas
   - Simetría/asimetría de capacidades

2. OPORTUNIDADES OFENSIVAS:
   - CVs adversarias más explotables
   - Capacidades propias que pueden explotar CVs adversarias
   - Secuencias de ataque recomendadas

3. PRIORIDADES DEFENSIVAS:
   - CVs propias más críticas
   - CVs propias más vulnerables a ataque adversario
   - Medidas de protección recomendadas

4. ASIMETRÍAS ESTRATÉGICAS:
   - Diferencias fundamentales entre CoGs
   - Enfoques estratégicos diferentes
   - Oportunidades para estrategias indirectas

5. RECOMENDACIONES:
   - Dónde enfocar esfuerzos ofensivos
   - Qué proteger prioritariamente
   - Estrategias de desgaste vs decisivas

Proporciona análisis comparativo detallado.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return {
            "strategic_balance": response.get("balance_estrategico", {}),
            "offensive_opportunities": response.get("oportunidades_ofensivas", []),
            "defensive_priorities": response.get("prioridades_defensivas", []),
            "strategic_asymmetries": response.get("asimetrias_estrategicas", []),
            "recommendations": response.get("recomendaciones", [])
        }

    def identify_decisive_points(
        self,
        cog_data: Dict[str, Any],
        operational_context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Identify decisive points based on CoG analysis

        Args:
            cog_data: CoG analysis
            operational_context: Operational situation

        Returns:
            List of decisive points
        """
        system_prompt = """You are an expert in operational art and decisive points.
Decisive points are geographic locations, key events, or enabling systems that allow
forces to gain a marked advantage over an adversary or contribute materially to achieving success.

Identify decisive points that:
- Enable access to critical vulnerabilities
- Provide significant operational advantage
- Are achievable with available resources
- Have cascading effects on adversary capabilities"""

        cvs = [cv['vulnerability'] for cv in cog_data['critical_vulnerabilities']]
        nodes = [n['node'] for n in cog_data['critical_nodes']]

        prompt = f"""
Identifica Puntos Decisivos basado en el análisis de CoG:

VULNERABILIDADES CRÍTICAS:
{cvs}

NODOS CRÍTICOS:
{nodes}

CONTEXTO OPERACIONAL:
{operational_context}

Para cada punto decisivo identifica:

1. IDENTIFICACIÓN:
   - Descripción del punto decisivo
   - Tipo (geográfico/temporal/funcional)
   - Relación con CVs y nodos críticos

2. VALOR OPERACIONAL:
   - Por qué es decisivo
   - Ventaja que proporciona su control/neutralización
   - Efectos en cascada

3. FACTIBILIDAD:
   - Accesibilidad
   - Recursos requeridos
   - Riesgos
   - Probabilidad de éxito

4. SECUENCIACIÓN:
   - Orden de prioridad
   - Dependencias con otros puntos
   - Sincronización requerida

Proporciona lista priorizada de puntos decisivos.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return response.get("puntos_decisivos", [])

    def save_to_db(
        self,
        db: Session,
        design_id: int,
        friendly_cog: Dict[str, Any],
        adversary_cog: Optional[Dict[str, Any]] = None
    ) -> CenterOfGravity:
        """
        Save CoG analysis to database

        Args:
            db: Database session
            design_id: Operational design ID
            friendly_cog: Friendly CoG analysis
            adversary_cog: Optional adversary CoG analysis

        Returns:
            Created CenterOfGravity record
        """
        import json

        cog = CenterOfGravity(
            design_id=design_id,
            friendly_cog=friendly_cog['center_of_gravity']['identification'],
            friendly_critical_capabilities=[cc['capability'] for cc in friendly_cog['critical_capabilities']],
            friendly_critical_requirements=[cr['requirement'] for cr in friendly_cog['critical_requirements']],
            friendly_critical_vulnerabilities=[cv['vulnerability'] for cv in friendly_cog['critical_vulnerabilities']],
            critical_nodes=[n['node'] for n in friendly_cog.get('critical_nodes', [])],
            critical_functions=[f['function'] for f in friendly_cog.get('critical_functions', [])]
        )

        if adversary_cog:
            cog.adversary_cog = adversary_cog['center_of_gravity']['identification']
            cog.adversary_critical_capabilities = [cc['capability'] for cc in adversary_cog['critical_capabilities']]
            cog.adversary_critical_requirements = [cr['requirement'] for cr in adversary_cog['critical_requirements']]
            cog.adversary_critical_vulnerabilities = [cv['vulnerability'] for cv in adversary_cog['critical_vulnerabilities']]

        db.add(cog)
        db.commit()
        db.refresh(cog)

        logger.info(f"CoG analysis saved to database: ID {cog.id}")
        return cog
