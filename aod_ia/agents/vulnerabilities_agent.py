"""
Vulnerabilities and Nodes Agent
Detailed analysis of critical vulnerabilities and critical nodes
Works in conjunction with CoG Agent
"""

from typing import Dict, Any, Optional, List
from loguru import logger

from ..ai.ollama_client import get_ollama_client


class VulnerabilitiesAgent:
    """
    Agent for detailed vulnerability and node analysis
    """

    def __init__(self, model: str = "llama3"):
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("VulnerabilitiesAgent initialized")

    def analyze_vulnerability_exploitation(
        self,
        vulnerability: Dict[str, Any],
        friendly_capabilities: List[str],
        operational_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze how to exploit a critical vulnerability

        Args:
            vulnerability: Critical vulnerability data
            friendly_capabilities: Available friendly capabilities
            operational_context: Operational situation

        Returns:
            Exploitation analysis
        """
        logger.info(f"Analyzing exploitation of: {vulnerability.get('vulnerability', '')}")

        system_prompt = """You are an expert in operational planning and targeting.
Analyze how to exploit a critical vulnerability effectively:
- Methods of exploitation
- Required capabilities
- Timing and sequencing
- Expected effects
- Risks and countermeasures"""

        prompt = f"""
Analiza cómo explotar esta Vulnerabilidad Crítica:

VULNERABILIDAD:
{vulnerability}

CAPACIDADES PROPIAS DISPONIBLES:
{friendly_capabilities}

CONTEXTO OPERACIONAL:
{operational_context}

Desarrolla:

1. MÉTODOS DE EXPLOTACIÓN:
   - Formas directas de atacar la vulnerabilidad
   - Formas indirectas de atacar la vulnerabilidad
   - Métodos cinéticos vs no-cinéticos
   - Acciones de información/influencia

2. CAPACIDADES REQUERIDAS:
   - Capacidades esenciales para la explotación
   - Capacidades habilitadoras
   - Brechas de capacidad (si existen)

3. SECUENCIACIÓN Y SINCRONIZACIÓN:
   - Mejor momento para explotar
   - Condiciones previas necesarias
   - Acciones preparatorias
   - Duración de la ventana de oportunidad

4. EFECTOS ESPERADOS:
   - Efectos de primer orden
   - Efectos de segundo orden
   - Efectos de tercer orden
   - Impacto en el CoG adversario

5. RIESGOS Y CONTRAMEDIDAS:
   - Riesgos de la acción
   - Contramedidas adversarias probables
   - Mitigación de riesgos
   - Planes de contingencia

6. INDICADORES DE ÉXITO:
   - Cómo medir si la explotación fue exitosa
   - Indicadores observables
   - Criterios de reevaluación

Proporciona plan de explotación detallado.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return {
            "vulnerability_id": vulnerability.get("cv_id", ""),
            "exploitation_methods": response.get("metodos_explotacion", []),
            "required_capabilities": response.get("capacidades_requeridas", []),
            "sequencing": response.get("secuenciacion", {}),
            "expected_effects": response.get("efectos_esperados", {}),
            "risks": response.get("riesgos", []),
            "success_indicators": response.get("indicadores_exito", []),
            "feasibility_score": response.get("puntuacion_factibilidad", 0),
            "impact_score": response.get("puntuacion_impacto", 0)
        }

    def analyze_node_targeting(
        self,
        node: Dict[str, Any],
        targeting_options: List[str],
        constraints: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze targeting options for a critical node

        Args:
            node: Critical node data
            targeting_options: Available targeting methods
            constraints: Operational/legal constraints

        Returns:
            Targeting analysis
        """
        system_prompt = """You are a targeting expert familiar with joint targeting doctrine.
Analyze critical nodes for targeting following the targeting cycle:
- Decide (commander's guidance)
- Detect (find the target)
- Deliver (engage the target)
- Assess (evaluate effects)

Consider legal, ethical, and operational constraints."""

        prompt = f"""
Análisis de targeting para Nodo Crítico:

NODO:
{node}

OPCIONES DE TARGETING DISPONIBLES:
{targeting_options}

RESTRICCIONES:
{constraints}

Desarrolla análisis de targeting:

1. CARACTERIZACIÓN DEL OBJETIVO:
   - Tipo de objetivo
   - Valor del objetivo
   - Protección/defensa del objetivo
   - Sensibilidad (legal/política)

2. DETECCIÓN Y LOCALIZACIÓN:
   - Métodos de detección
   - Precisión de localización requerida
   - ISR (Intelligence, Surveillance, Reconnaissance) necesario
   - Actualización de información

3. OPCIONES DE ENGAGEMENT:
   - Sistemas de armas apropiados
   - Métodos letales vs no-letales
   - Efectos cinéticos vs no-cinéticos
   - Acciones de información

4. ANÁLISIS DE EFECTOS:
   - Efecto deseado (destruir/degradar/neutralizar/influenciar)
   - Nivel de daño requerido
   - Daños colaterales potenciales
   - Reversibilidad de efectos

5. RESTRICCIONES Y ROE:
   - Restricciones legales (DIH, derecho internacional)
   - Reglas de Enfrentamiento (ROE)
   - Consideraciones éticas
   - Aprobación requerida

6. VALORACIÓN DE DAÑO DE BATALLA (BDA):
   - Cómo se evaluará el éxito
   - Indicadores de efectividad
   - Re-strike requirements

7. PRIORIZACIÓN:
   - Prioridad del objetivo (1-5)
   - Urgencia (inmediata/programada)
   - Valor vs riesgo

Proporciona análisis completo de targeting.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return {
            "node_id": node.get("node_id", ""),
            "target_characterization": response.get("caracterizacion", {}),
            "detection_methods": response.get("deteccion", []),
            "engagement_options": response.get("opciones_engagement", []),
            "desired_effect": response.get("efecto_deseado", ""),
            "constraints_analysis": response.get("analisis_restricciones", {}),
            "bda_plan": response.get("plan_bda", {}),
            "priority": response.get("prioridad", 3),
            "recommended_option": response.get("opcion_recomendada", {})
        }

    def generate_attack_guidance_matrix(
        self,
        critical_vulnerabilities: List[Dict[str, Any]],
        critical_nodes: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate Attack Guidance Matrix (AGM)

        Args:
            critical_vulnerabilities: List of CVs
            critical_nodes: List of critical nodes

        Returns:
            Attack Guidance Matrix
        """
        logger.info("Generating Attack Guidance Matrix")

        system_prompt = """You are an expert in operational planning and targeting.
Create an Attack Guidance Matrix that prioritizes targets and guides targeting efforts."""

        cvs_summary = "\n".join([
            f"- {cv.get('cv_id', '')}: {cv.get('vulnerability', '')} (Exploitability: {cv.get('exploitability', '')})"
            for cv in critical_vulnerabilities
        ])

        nodes_summary = "\n".join([
            f"- {n.get('node_id', '')}: {n.get('node', '')} (Type: {n.get('node_type', '')})"
            for n in critical_nodes
        ])

        prompt = f"""
Genera una Attack Guidance Matrix (Matriz de Guía de Ataque):

VULNERABILIDADES CRÍTICAS:
{cvs_summary}

NODOS CRÍTICOS:
{nodes_summary}

Para cada objetivo (CV o nodo), proporciona:

1. PRIORIDAD (1=máxima, 5=mínima)
2. EFECTO DESEADO (destruir/degradar/neutralizar/retardar/influenciar)
3. MÉTODOS RECOMENDADOS
4. TIEMPO (cuándo atacar: inmediato/corto plazo/oportunidad)
5. RESTRICCIONES
6. SINCRONIZACIÓN (con qué otros ataques sincronizar)

Organiza los objetivos por prioridad y fase de operación.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return {
            "high_priority_targets": response.get("objetivos_alta_prioridad", []),
            "medium_priority_targets": response.get("objetivos_media_prioridad", []),
            "low_priority_targets": response.get("objetivos_baja_prioridad", []),
            "phase_1_targets": response.get("objetivos_fase_1", []),
            "phase_2_targets": response.get("objetivos_fase_2", []),
            "phase_3_targets": response.get("objetivos_fase_3", []),
            "synchronization_requirements": response.get("requisitos_sincronizacion", [])
        }

    def assess_vulnerability_protection(
        self,
        friendly_vulnerability: Dict[str, Any],
        adversary_capabilities: List[str]
    ) -> Dict[str, Any]:
        """
        Assess how to protect a friendly critical vulnerability

        Args:
            friendly_vulnerability: Friendly CV to protect
            adversary_capabilities: Known adversary capabilities

        Returns:
            Protection assessment
        """
        system_prompt = """You are an expert in force protection and defensive operations.
Analyze how to protect critical vulnerabilities from adversary exploitation."""

        prompt = f"""
Análisis de protección de Vulnerabilidad Crítica propia:

VULNERABILIDAD PROPIA:
{friendly_vulnerability}

CAPACIDADES ADVERSARIAS:
{adversary_capabilities}

Desarrolla plan de protección:

1. AMENAZAS A LA VULNERABILIDAD:
   - Formas en que el adversario podría explotarla
   - Capacidades adversarias relevantes
   - Indicios de intención adversaria

2. MEDIDAS DE PROTECCIÓN:
   - Medidas físicas
   - Medidas procedimentales
   - Medidas técnicas
   - Redundancia y respaldo

3. PRIORIDAD DE PROTECCIÓN:
   - Criticidad de la vulnerabilidad
   - Viabilidad de protección
   - Recursos requeridos
   - Prioridad relativa (alta/media/baja)

4. DETECCIÓN TEMPRANA:
   - Indicadores de ataque inminente
   - Sistemas de alerta temprana
   - Inteligencia requerida

5. RESPUESTA A ATAQUES:
   - Planes de contingencia
   - Recuperación rápida
   - Planes de continuidad

6. DECEPCIÓN:
   - Formas de ocultar la vulnerabilidad
   - Señuelos y engaños
   - Desinformación

Proporciona plan integral de protección.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return {
            "vulnerability_id": friendly_vulnerability.get("cv_id", ""),
            "threats": response.get("amenazas", []),
            "protection_measures": response.get("medidas_proteccion", []),
            "priority": response.get("prioridad", ""),
            "early_warning": response.get("alerta_temprana", {}),
            "response_plans": response.get("planes_respuesta", []),
            "deception_options": response.get("opciones_decepcion", []),
            "resource_requirements": response.get("recursos_requeridos", [])
        }
