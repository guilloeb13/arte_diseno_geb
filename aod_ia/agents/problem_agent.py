"""
Problem Agent - Problema Operacional
Constructs the operational problem based on CAVII doctrine
Defines the problem frame and strategic tension
"""

from typing import Dict, Any, Optional
from loguru import logger
from sqlalchemy.orm import Session

from ..ai.ollama_client import get_ollama_client
from ..db.models import OperationalProblem


class ProblemAgent:
    """
    Agent responsible for constructing the operational problem
    Uses CAVII doctrinal framework
    """

    def __init__(self, model: str = "llama3"):
        """
        Initialize Problem Agent

        Args:
            model: Ollama model to use
        """
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("ProblemAgent initialized")

    def construct_problem(
        self,
        ofd: str,
        current_situation: str,
        domain: str = "military",
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Construct operational problem from OFD and current situation

        Args:
            ofd: Objetivo Final Deseado
            current_situation: Description of current operational situation
            domain: Operational domain
            context: Additional context

        Returns:
            Operational problem structure
        """
        logger.info("Constructing operational problem")

        system_prompt = """You are an expert in military operational design and CAVII doctrine.
Your task is to construct a rigorous operational problem statement that defines:

1. ESTADO ACTUAL (Current State): Where we are now
2. ESTADO DESEADO (Desired State): Where we want to be (OFD)
3. TENSIÓN ESTRATÉGICA (Strategic Tension): The gap between current and desired
4. MARCO DEL PROBLEMA (Problem Frame): The doctrinal framing of the problem

Apply CAVII methodology to structure the operational problem clearly."""

        prompt = f"""
Construye el Problema Operacional basado en:

OBJETIVO FINAL DESEADO (OFD):
{ofd}

SITUACIÓN ACTUAL:
{current_situation}

DOMINIO: {domain}

Desarrolla los siguientes elementos doctrinarios:

1. ESTADO ACTUAL:
   - Descripción precisa de la situación operacional presente
   - Condiciones existentes
   - Limitaciones y restricciones actuales
   - Capacidades disponibles

2. ESTADO DESEADO:
   - Condiciones que deben existir al alcanzar el OFD
   - Diferencias específicas respecto al estado actual
   - Indicadores medibles de éxito

3. TENSIÓN ESTRATÉGICA:
   - Brecha entre estado actual y deseado
   - Obstáculos principales
   - Factores que impiden la transición
   - Riesgos críticos

4. MARCO DEL PROBLEMA (Problem Frame):
   - Naturaleza del problema (convergente/divergente)
   - Nivel de complejidad
   - Interdependencias sistémicas
   - Límites del problema

5. ENUNCIADO DEL PROBLEMA:
   - Declaración clara y concisa del problema operacional
   - Orientado a la solución
   - Alineado con la doctrina CAVII

Proporciona análisis detallado en formato estructurado.
"""

        if context:
            prompt += f"\n\nCONTEXTO ADICIONAL:\n{context}"

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        result = {
            "current_state": response.get("estado_actual", {}).get("descripcion", ""),
            "current_conditions": response.get("estado_actual", {}).get("condiciones", []),
            "current_limitations": response.get("estado_actual", {}).get("limitaciones", []),
            "current_capabilities": response.get("estado_actual", {}).get("capacidades", []),

            "desired_state": response.get("estado_deseado", {}).get("descripcion", ""),
            "desired_conditions": response.get("estado_deseado", {}).get("condiciones", []),
            "success_indicators": response.get("estado_deseado", {}).get("indicadores_exito", []),

            "strategic_tension": {
                "description": response.get("tension_estrategica", {}).get("descripcion", ""),
                "gaps": response.get("tension_estrategica", {}).get("brechas", []),
                "obstacles": response.get("tension_estrategica", {}).get("obstaculos", []),
                "critical_risks": response.get("tension_estrategica", {}).get("riesgos_criticos", [])
            },

            "problem_frame": {
                "nature": response.get("marco_problema", {}).get("naturaleza", ""),
                "complexity": response.get("marco_problema", {}).get("complejidad", ""),
                "interdependencies": response.get("marco_problema", {}).get("interdependencias", []),
                "boundaries": response.get("marco_problema", {}).get("limites", [])
            },

            "problem_statement": response.get("enunciado_problema", ""),
            "domain": domain,
            "ofd_reference": ofd
        }

        logger.info("Operational problem constructed successfully")
        return result

    def analyze_problem_complexity(
        self,
        problem_statement: str
    ) -> Dict[str, Any]:
        """
        Analyze the complexity of the operational problem

        Args:
            problem_statement: The problem statement to analyze

        Returns:
            Complexity analysis
        """
        system_prompt = """You are an expert in problem complexity analysis for military operations.
Classify problems as:
- SIMPLE: Linear, predictable, clear cause-effect
- COMPLICATED: Multiple variables, expert knowledge needed, solvable
- COMPLEX: Emergent, adaptive, unpredictable, requires experimentation
- CHAOTIC: No patterns, immediate action required, novel practices needed"""

        prompt = f"""
Analiza la complejidad del siguiente problema operacional:

"{problem_statement}"

Clasifica el problema según el framework Cynefin:
1. ¿Es simple, complicado, complejo o caótico?
2. ¿Qué enfoque de solución es más apropiado?
3. ¿Qué metodologías doctrinarias se deben aplicar?
4. ¿Qué nivel de adaptabilidad se requiere?

Proporciona análisis detallado.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return {
            "complexity_type": response.get("tipo_complejidad", "complex"),
            "cynefin_domain": response.get("dominio_cynefin", "complex"),
            "recommended_approach": response.get("enfoque_recomendado", ""),
            "doctrinal_methods": response.get("metodologias_doctrinarias", []),
            "adaptability_level": response.get("nivel_adaptabilidad", "high"),
            "reasoning": response.get("razonamiento", "")
        }

    def identify_problem_constraints(
        self,
        problem_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Identify operational constraints affecting the problem

        Args:
            problem_data: Problem structure from construct_problem

        Returns:
            Identified constraints
        """
        system_prompt = """You are an operational planning expert.
Identify all constraints that limit possible solutions:
- IMPOSED: From higher authority, policy, law
- RESOURCE: Personnel, equipment, budget, time
- ENVIRONMENTAL: Terrain, weather, infrastructure
- POLITICAL: Diplomatic, international relations
- ETHICAL/LEGAL: ROE, international law, ethics"""

        prompt = f"""
Identifica las restricciones operacionales para este problema:

ENUNCIADO: {problem_data.get('problem_statement', '')}
ESTADO ACTUAL: {problem_data.get('current_state', '')}
ESTADO DESEADO: {problem_data.get('desired_state', '')}

Categoriza todas las restricciones que afectan las posibles soluciones:

1. RESTRICCIONES IMPUESTAS (policy, superiores)
2. RESTRICCIONES DE RECURSOS (personal, equipo, presupuesto, tiempo)
3. RESTRICCIONES AMBIENTALES (terreno, clima, infraestructura)
4. RESTRICCIONES POLÍTICAS (diplomacia, relaciones internacionales)
5. RESTRICCIONES ÉTICAS/LEGALES (ROE, derecho internacional)

Para cada restricción, indica:
- Descripción
- Impacto en las soluciones posibles
- Flexibilidad (rígida/negociable)
- Alternativas si existe
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return {
            "imposed_constraints": response.get("restricciones_impuestas", []),
            "resource_constraints": response.get("restricciones_recursos", []),
            "environmental_constraints": response.get("restricciones_ambientales", []),
            "political_constraints": response.get("restricciones_politicas", []),
            "legal_ethical_constraints": response.get("restricciones_eticas_legales", []),
            "constraint_impact": response.get("impacto_general", ""),
            "mitigation_opportunities": response.get("oportunidades_mitigacion", [])
        }

    def save_to_db(
        self,
        db: Session,
        design_id: int,
        problem_data: Dict[str, Any]
    ) -> OperationalProblem:
        """
        Save operational problem to database

        Args:
            db: Database session
            design_id: Operational design ID
            problem_data: Problem data from construct_problem

        Returns:
            Created OperationalProblem record
        """
        import json

        problem = OperationalProblem(
            design_id=design_id,
            problem_statement=problem_data["problem_statement"],
            problem_frame=json.dumps(problem_data["problem_frame"], ensure_ascii=False),
            current_state=problem_data["current_state"],
            desired_state=problem_data["desired_state"],
            strategic_tension=json.dumps(problem_data["strategic_tension"], ensure_ascii=False)
        )

        db.add(problem)
        db.commit()
        db.refresh(problem)

        logger.info(f"Operational problem saved to database: ID {problem.id}")
        return problem

    def generate_problem_tree(
        self,
        root_problem: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a problem tree (árbol de problemas)
        Shows cause-effect relationships

        Args:
            root_problem: Central problem statement
            context: Operational context

        Returns:
            Problem tree structure
        """
        system_prompt = """You are an expert in problem tree analysis for operational planning.
Create a hierarchical problem tree showing:
- ROOT: Central problem
- CAUSES: Factors causing the problem (below root)
- EFFECTS: Consequences of the problem (above root)"""

        prompt = f"""
Genera un Árbol de Problemas para:

PROBLEMA CENTRAL:
{root_problem}

CONTEXTO:
{context}

Identifica:

1. CAUSAS (niveles inferiores):
   - Causas directas del problema central
   - Causas raíz más profundas
   - Relaciones causales entre ellas

2. EFECTOS (niveles superiores):
   - Efectos directos del problema
   - Efectos de segundo y tercer orden
   - Impactos estratégicos

3. CADENAS CAUSALES:
   - Secuencias causa-efecto principales
   - Puntos de apalancamiento
   - Intervenciones críticas potenciales

Estructura el árbol jerárquicamente.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return {
            "root_problem": root_problem,
            "direct_causes": response.get("causas_directas", []),
            "root_causes": response.get("causas_raiz", []),
            "direct_effects": response.get("efectos_directos", []),
            "strategic_effects": response.get("efectos_estrategicos", []),
            "causal_chains": response.get("cadenas_causales", []),
            "leverage_points": response.get("puntos_apalancamiento", [])
        }
