"""
Wargaming Agent
Conducts tactical wargaming of COAs
Action-Reaction-Counteraction analysis
"""

from typing import Dict, Any, Optional, List
from loguru import logger

from ..ai.ollama_client import get_ollama_client


class WargamingAgent:
    """
    Agent for wargaming Courses of Action
    Simulates action-reaction-counteraction sequences
    """

    def __init__(self, model: str = "llama3"):
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("WargamingAgent initialized")

    def wargame_coa(
        self,
        coa: Dict[str, Any],
        adversary_capabilities: List[str],
        adversary_ecoa: List[Dict[str, Any]],
        operational_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Wargame a COA against adversary courses of action

        Args:
            coa: Friendly COA to wargame
            adversary_capabilities: Known adversary capabilities
            adversary_ecoa: Enemy Courses of Action
            operational_context: Operational environment

        Returns:
            Wargaming results
        """
        logger.info(f"Wargaming COA: {coa.get('name', '')}")

        system_prompt = """You are an expert in military wargaming and red teaming.
Conduct rigorous wargaming using action-reaction-counteraction methodology:

1. FRIENDLY ACTION: What we do
2. ADVERSARY REACTION: How adversary responds
3. FRIENDLY COUNTERACTION: How we counter their response

Consider:
- Most dangerous adversary COA (MDCOA)
- Most likely adversary COA (MLCOA)
- Branch plans and sequels
- Decision points and triggers"""

        phases = coa.get("phases", [])
        loes = coa.get("lines_of_effort", [])

        prompt = f"""
Wargaming de la Línea de Acción: {coa.get('name', '')}

COA AMIGO:
Fases: {phases}
Líneas de Esfuerzo: {loes}

CAPACIDADES ADVERSARIAS:
{adversary_capabilities}

ECOA ADVERSARIAS:
{adversary_ecoa}

CONTEXTO:
{operational_context}

Realiza wargaming detallado:

Para cada fase de la operación:

1. ACCIÓN AMIGA:
   - ¿Qué hacemos en esta fase?
   - Fuerzas empleadas
   - Efectos buscados
   - Duración estimada

2. REACCIÓN ADVERSARIA (MDCOA - Most Dangerous):
   - ¿Cuál es la respuesta adversaria más peligrosa?
   - Capacidades adversarias empleadas
   - Efectos en nuestras fuerzas
   - Riesgos creados

3. CONTRACCIÓN AMIGA:
   - ¿Cómo contrarrestamos su reacción?
   - Ajustes al plan
   - Reservas empleadas
   - Mitigación de riesgos

4. REACCIÓN ADVERSARIA (MLCOA - Most Likely):
   - ¿Cuál es la respuesta adversaria más probable?
   - Menos peligrosa pero más probable
   - Efectos esperados

5. CONTRACCIÓN AMIGA:
   - Respuesta a MLCOA
   - Diferencias con respuesta a MDCOA

6. PUNTOS DE DECISIÓN:
   - ¿Qué decisiones críticas debe tomar el comandante?
   - ¿Cuándo debe decidir?
   - ¿Qué información necesita?
   - Criterios de decisión

7. RAMAS Y SECUELAS:
   - Plan rama si adversario hace X
   - Plan rama si adversario hace Y
   - Plan secuela para siguiente fase

8. VENTAJAS/DESVENTAJAS REVELADAS:
   - Ventajas del COA reveladas por wargaming
   - Debilidades/vulnerabilidades reveladas
   - Ajustes recomendados al COA

Proporciona análisis exhaustivo de wargaming.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.7
        )

        return {
            "coa_name": coa.get('name', ''),
            "phase_analysis": response.get("analisis_por_fase", []),
            "decision_points": response.get("puntos_decision", []),
            "branches": response.get("ramas", []),
            "sequels": response.get("secuelas", []),
            "revealed_advantages": response.get("ventajas_reveladas", []),
            "revealed_disadvantages": response.get("desventajas_reveladas", []),
            "recommended_adjustments": response.get("ajustes_recomendados", []),
            "overall_assessment": response.get("evaluacion_general", ""),
            "success_probability": response.get("probabilidad_exito", 0)
        }

    def generate_decision_support_template(
        self,
        wargaming_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate Decision Support Template (DST) from wargaming

        Args:
            wargaming_results: Results from wargaming

        Returns:
            Decision Support Template
        """
        logger.info("Generating Decision Support Template")

        system_prompt = """You are an expert in operational planning and decision support.
Create a Decision Support Template that guides commanders through critical decisions."""

        decision_points = wargaming_results.get("decision_points", [])

        prompt = f"""
Genera Decision Support Template basado en wargaming:

PUNTOS DE DECISIÓN IDENTIFICADOS:
{decision_points}

Para cada punto de decisión, proporciona:

1. DECISIÓN REQUERIDA:
   - ¿Qué debe decidir el comandante?
   - Opciones disponibles

2. TRIGGER/DISPARADOR:
   - ¿Qué evento/condición dispara la necesidad de decisión?
   - Indicadores observables

3. MOMENTO DE DECISIÓN:
   - ¿Cuándo debe decidirse? (lead time necesario)
   - Última hora posible para decidir (LTHPD)

4. INFORMACIÓN REQUERIDA:
   - ¿Qué info necesita el comandante para decidir?
   - Fuentes de información
   - IRs (Information Requirements) prioritarios

5. CRITERIOS DE DECISIÓN:
   - Factores a considerar
   - Umbrales cuantitativos
   - Consideraciones cualitativas

6. CURSOS DE ACCIÓN AL DECIDIR:
   - Opción 1: [descripción y consecuencias]
   - Opción 2: [descripción y consecuencias]
   - Opción por defecto si no hay información

7. RIESGOS DE CADA OPCIÓN:
   - Riesgos si elige opción 1
   - Riesgos si elige opción 2
   - Riesgos de no decidir a tiempo

Organiza en matriz clara y usable en operaciones.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return {
            "decision_points": response.get("puntos_decision_dst", []),
            "priority_information_requirements": response.get("requisitos_info_prioritarios", []),
            "ccir": response.get("ccir", []),  # Commander's Critical Information Requirements
            "ffir": response.get("ffir", [])   # Friendly Force Information Requirements
        }

    def conduct_red_team_analysis(
        self,
        coa: Dict[str, Any],
        adversary_perspective: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Red team analysis of COA from adversary perspective

        Args:
            coa: Friendly COA
            adversary_perspective: Adversary's view, objectives, capabilities

        Returns:
            Red team analysis
        """
        logger.info("Conducting red team analysis")

        system_prompt = """You are a red team analyst. Think like the adversary.
Your job is to:
- Identify friendly COA vulnerabilities from adversary's view
- Predict how adversary would counter the COA
- Find assumptions that could be wrong
- Challenge groupthink and biases"""

        prompt = f"""
Análisis Red Team del COA amigo:

COA AMIGO:
{coa}

PERSPECTIVA ADVERSARIA:
Objetivos: {adversary_perspective.get('objectives', [])}
Capacidades: {adversary_perspective.get('capabilities', [])}
Limitaciones: {adversary_perspective.get('limitations', [])}

Como adversario, analiza:

1. INTERPRETACIÓN ADVERSARIA DEL COA:
   - ¿Cómo interpretaría el adversario nuestras acciones?
   - ¿Qué señales envía nuestro COA?
   - ¿Qué concluiría el adversario sobre nuestras intenciones?

2. VULNERABILIDADES VISTAS POR ADVERSARIO:
   - ¿Qué debilidades del COA explotaría?
   - ¿Dónde atacaría para máximo efecto?
   - ¿Qué timing usaría?

3. CONTRAESTRATEGIA ADVERSARIA:
   - ¿Qué haría el adversario para frustrar el COA?
   - Asimetrías que explotaría
   - Acciones de mitigación adversarias

4. SUPUESTOS CUESTIONABLES:
   - ¿Qué supuestos amigos podrían ser falsos?
   - Supuestos peligrosos que no hemos cuestionado
   - ¿Qué podría salir mal que no hemos considerado?

5. SESGOS COGNITIVOS:
   - ¿Hay groupthink en el COA?
   - ¿Estamos sesgados hacia cierta solución?
   - ¿Ignoramos información contradictoria?

6. CONTRAINDICADORES:
   - ¿Qué señales indicarían que estamos equivocados?
   - Red flags que debemos monitorear
   - Puntos de no retorno

7. RECOMENDACIONES RED TEAM:
   - Ajustes al COA para reducir vulnerabilidades
   - Validación de supuestos requerida
   - Planes de contingencia necesarios

Sé crítico y objetivo. Busca debilidades que el equipo amigo no ve.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.7
        )

        return {
            "adversary_interpretation": response.get("interpretacion_adversaria", ""),
            "vulnerabilities_from_red_perspective": response.get("vulnerabilidades_vistas", []),
            "adversary_counter_strategy": response.get("contraestrategia", {}),
            "questionable_assumptions": response.get("supuestos_cuestionables", []),
            "cognitive_biases": response.get("sesgos_cognitivos", []),
            "counter_indicators": response.get("contraindicadores", []),
            "red_team_recommendations": response.get("recomendaciones_red_team", [])
        }

    def simulate_crisis_action(
        self,
        coa: Dict[str, Any],
        crisis_scenario: str,
        available_time: str
    ) -> Dict[str, Any]:
        """
        Simulate crisis action execution of COA

        Args:
            coa: COA to test under crisis
            crisis_scenario: Crisis description
            available_time: Time available to respond

        Returns:
            Crisis simulation results
        """
        system_prompt = """You are an expert in crisis action planning.
Simulate rapid execution under time pressure and uncertainty."""

        prompt = f"""
Simulación de Acción en Crisis:

COA BASE:
{coa.get('name', '')}

ESCENARIO DE CRISIS:
{crisis_scenario}

TIEMPO DISPONIBLE:
{available_time}

Simula ejecución bajo presión:

1. COMPRESIÓN DEL TIEMPO:
   - ¿Qué fases/tareas pueden comprimirse?
   - ¿Qué puede hacerse en paralelo vs secuencial?
   - ¿Qué puede omitirse sin perder efectividad crítica?

2. DECISIONES DELEGADAS:
   - ¿Qué decisiones pueden/deben delegarse?
   - ¿Qué debe retener el comandante?

3. RIESGOS ACEPTABLES EN CRISIS:
   - ¿Qué riesgos normalmente inaceptables ahora son aceptables?
   - Trade-offs necesarios

4. ADAPTACIÓN DEL COA:
   - Versión "rápida y sucia" del COA
   - Qué sacrificamos por velocidad
   - Efectividad retenida (%)

5. PROBABILIDAD DE ÉXITO EN CRISIS:
   - Probabilidad vs ejecución deliberada
   - Principales riesgos adicionales

Proporciona análisis de viabilidad en crisis.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return response
