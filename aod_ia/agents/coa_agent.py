"""
COA Agent - Course of Action / Líneas de Acción
Generates and evaluates operational courses of action
Includes Lines of Effort (LOE) and effects-based approach
"""

from typing import Dict, Any, Optional, List
from loguru import logger
from sqlalchemy.orm import Session

from ..ai.ollama_client import get_ollama_client
from ..db.models import COA


class COAAgent:
    """
    Agent for generating and evaluating Courses of Action
    """

    def __init__(self, model: str = "llama3"):
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("COAAgent initialized")

    def generate_coas(
        self,
        ofd: str,
        problem_statement: str,
        cog_analysis: Dict[str, Any],
        operational_context: Dict[str, Any],
        num_coas: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Generate multiple Courses of Action

        Args:
            ofd: Objetivo Final Deseado
            problem_statement: Operational problem
            cog_analysis: Center of Gravity analysis
            operational_context: PMESII, METT-TC, actors data
            num_coas: Number of COAs to generate

        Returns:
            List of generated COAs
        """
        logger.info(f"Generating {num_coas} Courses of Action")

        system_prompt = """You are an expert in operational design and planning.
Generate diverse Courses of Action that:
- Address the operational problem
- Attack adversary critical vulnerabilities
- Protect friendly critical vulnerabilities
- Use available capabilities effectively
- Consider constraints and limitations

COAs should be:
- FEASIBLE: Can be accomplished with available resources
- ACCEPTABLE: Worth the cost and risk
- SUITABLE: Solves the problem and achieves the OFD
- DISTINGUISHABLE: Significantly different from each other
- COMPLETE: Address all aspects of the problem"""

        adversary_cvs = [
            cv.get('vulnerability', '')
            for cv in cog_analysis.get('critical_vulnerabilities', [])
        ]

        prompt = f"""
Genera {num_coas} Líneas de Acción (COAs) distintas:

OBJETIVO FINAL DESEADO:
{ofd}

PROBLEMA OPERACIONAL:
{problem_statement}

VULNERABILIDADES CRÍTICAS ADVERSARIAS:
{adversary_cvs}

CONTEXTO OPERACIONAL:
{operational_context}

Para cada COA, desarrolla:

1. NOMBRE Y CONCEPTO:
   - Nombre descriptivo del COA
   - Concepto operacional (1-2 párrafos)
   - Idea central de maniobra

2. TIPO DE COA:
   - Directo vs Indirecto
   - Secuencial vs Paralelo
   - Ofensivo/Defensivo/Estabilización
   - Cinético vs No-cinético

3. LÍNEAS DE ESFUERZO (LOE):
   - LOE 1: [nombre] - [descripción]
   - LOE 2: [nombre] - [descripción]
   - LOE 3: [nombre] - [descripción]
   - Sincronización entre LOEs

4. EFECTOS DESEADOS:
   - Efectos Directos (de primer orden)
   - Efectos Indirectos (segundo y tercer orden)
   - Efectos en el CoG adversario

5. FASES DE OPERACIÓN:
   - Fase 1: [nombre y propósito]
   - Fase 2: [nombre y propósito]
   - Fase 3: [nombre y propósito]
   - Criterios de transición entre fases

6. MAIN EFFORT y SUPPORTING EFFORTS:
   - Esfuerzo principal
   - Esfuerzos de apoyo

7. TAREAS ESENCIALES:
   - Tareas que deben cumplirse para el éxito
   - Tareas especificadas vs implícitas

8. RECURSOS REQUERIDOS:
   - Fuerzas necesarias
   - Tiempo estimado
   - Apoyo logístico
   - Capacidades especiales

Asegura que cada COA sea significativamente diferente de los demás.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.8  # Higher temperature for diversity
        )

        coas = []
        for coa_data in response.get("coas", []):
            coas.append({
                "name": coa_data.get("nombre", ""),
                "concept": coa_data.get("concepto", ""),
                "coa_type": coa_data.get("tipo", ""),
                "lines_of_effort": coa_data.get("loes", []),
                "direct_effects": coa_data.get("efectos_directos", []),
                "indirect_effects": coa_data.get("efectos_indirectos", []),
                "phases": coa_data.get("fases", []),
                "main_effort": coa_data.get("esfuerzo_principal", ""),
                "supporting_efforts": coa_data.get("esfuerzos_apoyo", []),
                "essential_tasks": coa_data.get("tareas_esenciales", []),
                "required_resources": coa_data.get("recursos_requeridos", {})
            })

        logger.info(f"Generated {len(coas)} COAs")
        return coas

    def evaluate_coa(
        self,
        coa: Dict[str, Any],
        ofd: str,
        constraints: List[str],
        available_resources: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Evaluate a COA against FAA criteria and other factors

        Args:
            coa: Course of Action to evaluate
            ofd: Objetivo Final Deseado
            constraints: Operational constraints
            available_resources: Available resources

        Returns:
            Evaluation results with scores
        """
        logger.info(f"Evaluating COA: {coa.get('name', '')}")

        system_prompt = """You are an expert in operational plan evaluation.
Evaluate COAs rigorously against:
- FEASIBILITY: Can we do it with available resources?
- ACCEPTABILITY: Is the cost/risk worth the expected outcome?
- SUITABILITY: Does it achieve the objective?
- COMPLETENESS: Does it address all requirements?
- COMPLIANCE: Does it comply with laws, ROE, policy?

Provide objective scoring and detailed analysis."""

        prompt = f"""
Evalúa esta Línea de Acción:

COA: {coa.get('name', '')}
CONCEPTO: {coa.get('concept', '')}
RECURSOS REQUERIDOS: {coa.get('required_resources', {})}

OBJETIVO FINAL DESEADO:
{ofd}

RESTRICCIONES:
{constraints}

RECURSOS DISPONIBLES:
{available_resources}

Evalúa según:

1. FACTIBILIDAD (0-10):
   - ¿Recursos disponibles vs requeridos?
   - ¿Tiempo disponible vs requerido?
   - ¿Capacidades disponibles vs requeridas?
   - Brechas críticas
   - Puntuación de factibilidad

2. ACEPTABILIDAD (0-10):
   - Costos estimados (vidas, recursos, tiempo)
   - Riesgos (operacionales, estratégicos, políticos)
   - Balance costo-beneficio
   - Probabilidad de éxito
   - Puntuación de aceptabilidad

3. ADECUACIÓN (0-10):
   - ¿Alcanza el OFD completamente?
   - ¿Resuelve el problema operacional?
   - ¿Crea condiciones para éxito estratégico?
   - Efectos duraderos vs temporales
   - Puntuación de adecuación

4. COMPLETITUD:
   - ¿Cubre todas las fases de la operación?
   - ¿Incluye transición y consolidación?
   - ¿Considera todas las líneas de esfuerzo?
   - Lagunas identificadas

5. CUMPLIMIENTO:
   - Conformidad con ROE
   - Cumplimiento de derecho internacional
   - Adherencia a política/directivas
   - Consideraciones éticas

6. VENTAJAS:
   - Puntos fuertes del COA
   - Ventajas únicas
   - Oportunidades que aprovecha

7. DESVENTAJAS:
   - Debilidades del COA
   - Vulnerabilidades creadas
   - Riesgos no mitigables

8. PUNTUACIÓN GLOBAL (0-10):
   - Puntuación compuesta
   - Ranking recomendado

Proporciona evaluación detallada y cuantitativa.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.4  # Lower temperature for consistent evaluation
        )

        return {
            "coa_name": coa.get('name', ''),
            "feasibility": {
                "score": response.get("factibilidad", {}).get("puntuacion", 0),
                "analysis": response.get("factibilidad", {}).get("analisis", ""),
                "gaps": response.get("factibilidad", {}).get("brechas", [])
            },
            "acceptability": {
                "score": response.get("aceptabilidad", {}).get("puntuacion", 0),
                "analysis": response.get("aceptabilidad", {}).get("analisis", ""),
                "costs": response.get("aceptabilidad", {}).get("costos", {}),
                "risks": response.get("aceptabilidad", {}).get("riesgos", [])
            },
            "suitability": {
                "score": response.get("adecuacion", {}).get("puntuacion", 0),
                "analysis": response.get("adecuacion", {}).get("analisis", ""),
                "achievement": response.get("adecuacion", {}).get("logro_ofd", "")
            },
            "completeness": response.get("completitud", {}),
            "compliance": response.get("cumplimiento", {}),
            "advantages": response.get("ventajas", []),
            "disadvantages": response.get("desventajas", []),
            "overall_score": response.get("puntuacion_global", 0),
            "ranking": response.get("ranking_recomendado", 0)
        }

    def compare_coas(
        self,
        evaluated_coas: List[Dict[str, Any]],
        decision_criteria: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Compare multiple COAs to support decision making

        Args:
            evaluated_coas: List of evaluated COAs
            decision_criteria: Optional weights for criteria (feasibility, acceptability, suitability)

        Returns:
            Comparison analysis and recommendation
        """
        logger.info(f"Comparing {len(evaluated_coas)} COAs")

        if decision_criteria is None:
            decision_criteria = {
                "feasibility": 0.33,
                "acceptability": 0.33,
                "suitability": 0.34
            }

        system_prompt = """You are a senior military planner conducting COA comparison.
Provide objective comparison highlighting relative strengths and weaknesses.
Consider commander's guidance and decision criteria."""

        coas_summary = []
        for coa in evaluated_coas:
            coas_summary.append({
                "nombre": coa.get("coa_name", ""),
                "factibilidad": coa.get("feasibility", {}).get("score", 0),
                "aceptabilidad": coa.get("acceptability", {}).get("score", 0),
                "adecuacion": coa.get("suitability", {}).get("score", 0),
                "puntuacion_total": coa.get("overall_score", 0),
                "ventajas_clave": coa.get("advantages", [])[:3],
                "desventajas_clave": coa.get("disadvantages", [])[:3]
            })

        prompt = f"""
Compara las siguientes Líneas de Acción:

COAS EVALUADAS:
{coas_summary}

CRITERIOS DE DECISIÓN (pesos):
{decision_criteria}

Realiza comparación:

1. MATRIZ COMPARATIVA:
   - Tabla comparando todos los COAs en cada criterio
   - Fortalezas relativas
   - Debilidades relativas

2. ANÁLISIS DISCRIMINANTE:
   - Diferencias clave entre COAs
   - Trade-offs entre opciones
   - Qué sacrifica cada COA

3. ANÁLISIS DE RIESGO COMPARATIVO:
   - COA más riesgoso vs más seguro
   - Tipos de riesgo de cada COA
   - Mitigación de riesgos

4. RECOMENDACIÓN:
   - COA recomendado (primario)
   - COA alternativo (secundario)
   - Justificación de la recomendación
   - Condiciones para reconsiderar

5. DECISIÓN DE COMANDANTE:
   - Qué debe considerar el comandante
   - Puntos de decisión críticos
   - Información adicional necesaria

Proporciona comparación objetiva y recomendación fundamentada.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return {
            "comparison_matrix": response.get("matriz_comparativa", {}),
            "discriminant_analysis": response.get("analisis_discriminante", {}),
            "risk_comparison": response.get("comparacion_riesgo", {}),
            "recommended_coa": response.get("coa_recomendado", ""),
            "alternate_coa": response.get("coa_alternativo", ""),
            "justification": response.get("justificacion", ""),
            "commander_considerations": response.get("consideraciones_comandante", [])
        }

    def save_coas_to_db(
        self,
        db: Session,
        design_id: int,
        coas_data: List[Dict[str, Any]],
        evaluations: List[Dict[str, Any]]
    ) -> List[COA]:
        """
        Save COAs to database

        Args:
            db: Database session
            design_id: Operational design ID
            coas_data: List of COA data
            evaluations: List of COA evaluations

        Returns:
            List of created COA records
        """
        coa_records = []

        for i, coa_data in enumerate(coas_data):
            eval_data = evaluations[i] if i < len(evaluations) else {}

            coa = COA(
                design_id=design_id,
                name=coa_data.get("name", ""),
                description=coa_data.get("concept", ""),
                coa_type=coa_data.get("coa_type", ""),
                lines_of_effort=coa_data.get("lines_of_effort", []),
                direct_effects=coa_data.get("direct_effects", []),
                indirect_effects=coa_data.get("indirect_effects", []),
                advantages=eval_data.get("advantages", []),
                disadvantages=eval_data.get("disadvantages", []),
                required_resources=coa_data.get("required_resources", {}),
                risks=eval_data.get("acceptability", {}).get("risks", []),
                feasibility_score=eval_data.get("feasibility", {}).get("score", 0),
                acceptability_score=eval_data.get("acceptability", {}).get("score", 0),
                suitability_score=eval_data.get("suitability", {}).get("score", 0),
                overall_score=eval_data.get("overall_score", 0),
                selected="no"
            )

            db.add(coa)
            coa_records.append(coa)

        db.commit()
        for coa in coa_records:
            db.refresh(coa)

        logger.info(f"Saved {len(coa_records)} COAs to database")
        return coa_records
