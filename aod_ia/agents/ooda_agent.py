"""
OODA Agent - Observe, Orient, Decide, Act
Implements John Boyd's OODA Loop for operational decision-making
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from loguru import logger
from sqlalchemy.orm import Session

from ..ai.ollama_client import get_ollama_client
from ..db.models import OODACycle


class OODAAgent:
    """
    Agent implementing OODA Loop decision cycle
    """

    def __init__(self, model: str = "llama3"):
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("OODAAgent initialized")

    def observe(
        self,
        intelligence_reports: List[str],
        sensor_data: Dict[str, Any],
        situation_reports: List[str],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        OBSERVE phase: Collect raw information

        Args:
            intelligence_reports: Intelligence summaries
            sensor_data: Sensor/ISR data
            situation_reports: SITREPs
            context: Additional context

        Returns:
            Observations summary
        """
        logger.info("OODA - OBSERVE phase")

        system_prompt = """You are an intelligence analyst in the OODA Loop.
In the OBSERVE phase, collect and organize raw data:
- Intelligence reports
- Sensor data
- Situation reports
- Unfolding circumstances
- External environment

Organize data clearly without interpretation (that comes in ORIENT)."""

        reports_summary = "\n".join([f"- {rep}" for rep in intelligence_reports])
        sitreps_summary = "\n".join([f"- {rep}" for rep in situation_reports])

        prompt = f"""
Fase OBSERVE del ciclo OODA:

REPORTES DE INTELIGENCIA:
{reports_summary}

DATOS DE SENSORES:
{sensor_data}

REPORTES DE SITUACIÓN:
{sitreps_summary}

Organiza las observaciones en:

1. AMBIENTE OPERACIONAL:
   - Condiciones del terreno
   - Condiciones meteorológicas
   - Población civil
   - Infraestructura

2. FUERZAS AMIGAS:
   - Posiciones actuales
   - Estado de alistamiento
   - Logística
   - Moral

3. FUERZAS ADVERSARIAS:
   - Actividad observada
   - Disposición de fuerzas
   - Indicios de intención
   - Cambios respecto a último ciclo

4. EVENTOS SIGNIFICATIVOS:
   - Eventos en las últimas [período]
   - Cambios importantes
   - Anomalías detectadas

5. INFORMACIÓN FALTANTE:
   - Gaps de información críticos
   - PIRs sin responder
   - Incertidumbres

Proporciona resumen organizado de observaciones sin análisis.
"""

        if context:
            prompt += f"\n\nCONTEXTO ADICIONAL:\n{context}"

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.4
        )

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "operational_environment": response.get("ambiente_operacional", {}),
            "friendly_forces": response.get("fuerzas_amigas", {}),
            "adversary_forces": response.get("fuerzas_adversarias", {}),
            "significant_events": response.get("eventos_significativos", []),
            "information_gaps": response.get("informacion_faltante", []),
            "raw_data": {
                "intelligence_reports": intelligence_reports,
                "sensor_data": sensor_data,
                "situation_reports": situation_reports
            }
        }

    def orient(
        self,
        observations: Dict[str, Any],
        pmesii_analysis: Dict[str, Any],
        cog_analysis: Dict[str, Any],
        cultural_context: Optional[Dict[str, Any]] = None,
        previous_experience: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        ORIENT phase: Make sense of observations

        Args:
            observations: Output from OBSERVE phase
            pmesii_analysis: PMESII operational environment analysis
            cog_analysis: Center of Gravity analysis
            cultural_context: Cultural and historical context
            previous_experience: Previous operational experience

        Returns:
            Orientation analysis
        """
        logger.info("OODA - ORIENT phase")

        system_prompt = """You are a senior intelligence officer conducting the ORIENT phase of OODA.
ORIENT is the most critical phase - it's where you make sense of observations through:
- Cultural traditions
- Genetic heritage
- New information (observations)
- Previous experience
- Analysis and synthesis

This phase creates the mental models that drive decisions."""

        prompt = f"""
Fase ORIENT del ciclo OODA:

OBSERVACIONES:
{observations}

ANÁLISIS PMESII:
{pmesii_analysis}

ANÁLISIS CoG:
{cog_analysis}

Realiza orientación y síntesis:

1. ANÁLISIS DE SITUACIÓN:
   - ¿Qué está pasando? (situación actual)
   - ¿Por qué está pasando? (causas)
   - ¿Qué significa? (implicaciones)

2. IDENTIFICACIÓN DE PATRONES:
   - Patrones en comportamiento adversario
   - Tendencias emergentes
   - Desviaciones de patrones esperados

3. EVALUACIÓN DE INTENCIÓN ADVERSARIA:
   - Intención probable del adversario
   - Objetivos adversarios inferidos
   - Próximos movimientos probables

4. OPORTUNIDADES Y AMENAZAS:
   - Oportunidades emergentes para explotar
   - Amenazas emergentes que mitigar
   - Ventanas de tiempo

5. VALIDACIÓN/INVALIDACIÓN DE SUPUESTOS:
   - ¿Qué supuestos se confirman?
   - ¿Qué supuestos se contradicen?
   - ¿Qué supuestos son ahora inciertos?

6. ACTUALIZACIÓN DE MODELO MENTAL:
   - ¿Cómo cambia nuestra comprensión?
   - ¿Qué creencias debemos revisar?
   - Nueva teoría del caso

7. IMPLICACIONES OPERACIONALES:
   - Qué significa para nuestro plan actual
   - ¿Necesitamos ajustar el COA?
   - ¿Activar planes rama/secuela?

Proporciona síntesis que oriente la decisión.
"""

        if cultural_context:
            prompt += f"\n\nCONTEXTO CULTURAL E HISTÓRICO:\n{cultural_context}"

        if previous_experience:
            prompt += f"\n\nEXPERIENCIA PREVIA RELEVANTE:\n{previous_experience}"

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "situation_analysis": response.get("analisis_situacion", {}),
            "patterns_identified": response.get("patrones_identificados", []),
            "adversary_intent": response.get("intencion_adversaria", {}),
            "opportunities": response.get("oportunidades", []),
            "threats": response.get("amenazas", []),
            "assumptions_validation": response.get("validacion_supuestos", {}),
            "mental_model_update": response.get("actualizacion_modelo", {}),
            "operational_implications": response.get("implicaciones_operacionales", []),
            "confidence_level": response.get("nivel_confianza", "medium")
        }

    def decide(
        self,
        orientation: Dict[str, Any],
        available_coas: List[Dict[str, Any]],
        decision_criteria: Dict[str, Any],
        commander_guidance: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        DECIDE phase: Select course of action

        Args:
            orientation: Output from ORIENT phase
            available_coas: Available courses of action
            decision_criteria: Criteria for decision
            commander_guidance: Commander's intent and guidance

        Returns:
            Decision and rationale
        """
        logger.info("OODA - DECIDE phase")

        system_prompt = """You are the operational commander in the DECIDE phase of OODA.
Based on your orientation, select the best course of action.
Decision must be:
- Timely (faster OODA loop than adversary)
- Bold yet calculated
- Aligned with commander's intent
- Executable with available resources"""

        coas_summary = [
            {
                "nombre": coa.get("name", ""),
                "concepto": coa.get("concept", ""),
                "puntuacion": coa.get("overall_score", 0),
                "factibilidad": coa.get("feasibility_score", 0),
                "riesgos": coa.get("risks", [])
            }
            for coa in available_coas
        ]

        prompt = f"""
Fase DECIDE del ciclo OODA:

ORIENTACIÓN:
Situación: {orientation.get('situation_analysis', {})}
Intención adversaria: {orientation.get('adversary_intent', {})}
Oportunidades: {orientation.get('opportunities', [])}
Amenazas: {orientation.get('threats', [])}
Implicaciones: {orientation.get('operational_implications', [])}

COAS DISPONIBLES:
{coas_summary}

CRITERIOS DE DECISIÓN:
{decision_criteria}

Toma decisión:

1. EVALUACIÓN DE OPCIONES:
   - Valoración de cada COA bajo situación actual
   - Idoneidad de cada COA para oportunidades/amenazas
   - Riesgos aceptables vs inaceptables

2. SELECCIÓN DE COA:
   - COA seleccionado
   - ¿Es un COA existente o requiere modificación?
   - ¿Activamos plan rama/secuela?

3. JUSTIFICACIÓN:
   - Por qué este COA
   - Por qué no los otros
   - Supuestos de la decisión
   - Nivel de riesgo aceptado

4. MODIFICACIONES AL COA:
   - Ajustes necesarios al COA seleccionado
   - Elementos que enfatizar
   - Elementos que modificar

5. DECISIONES RELACIONADAS:
   - Asignación de esfuerzos (main/supporting)
   - Priorización de recursos
   - Timing de ejecución

6. CONDICIONES DE REEVALUACIÓN:
   - ¿Qué condiciones requerirían cambiar decisión?
   - Decisiones subsidiarias delegadas
   - Autoridad retenida por comandante

7. ÓRDENES A EMITIR:
   - Tipo de orden (FRAGO, OPORD, WARNO)
   - Tareas esenciales a subordinados
   - Coordinación requerida

Proporciona decisión clara y ejecutable.
"""

        if commander_guidance:
            prompt += f"\n\nGUIA DEL COMANDANTE:\n{commander_guidance}"

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "selected_coa": response.get("coa_seleccionado", ""),
            "coa_modifications": response.get("modificaciones_coa", []),
            "justification": response.get("justificacion", ""),
            "assumptions": response.get("supuestos", []),
            "risk_acceptance": response.get("aceptacion_riesgo", {}),
            "related_decisions": response.get("decisiones_relacionadas", []),
            "reevaluation_conditions": response.get("condiciones_reevaluacion", []),
            "orders_to_issue": response.get("ordenes_emitir", []),
            "decision_confidence": response.get("confianza_decision", "medium")
        }

    def act(
        self,
        decision: Dict[str, Any],
        execution_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        ACT phase: Execute the decision

        Args:
            decision: Output from DECIDE phase
            execution_context: Context for execution

        Returns:
            Execution plan and monitoring
        """
        logger.info("OODA - ACT phase")

        system_prompt = """You are the operations officer in the ACT phase of OODA.
Convert decisions into executable actions:
- Issue orders
- Allocate resources
- Synchronize forces
- Monitor execution
- Provide feedback for next OBSERVE phase"""

        prompt = f"""
Fase ACT del ciclo OODA:

DECISIÓN:
COA: {decision.get('selected_coa', '')}
Modificaciones: {decision.get('coa_modifications', [])}
Órdenes: {decision.get('orders_to_issue', [])}

CONTEXTO DE EJECUCIÓN:
{execution_context}

Desarrolla plan de ejecución:

1. EMISIÓN DE ÓRDENES:
   - Orden principal (FRAGO/OPORD)
   - Tareas a unidades subordinadas
   - Coordinación entre unidades
   - Timing y secuenciación

2. ASIGNACIÓN DE RECURSOS:
   - Fuerzas asignadas a cada tarea
   - Apoyo de fuego asignado
   - Recursos logísticos
   - Recursos especiales (ISR, EW, etc.)

3. SINCRONIZACIÓN:
   - Matriz de sincronización
   - Puntos de coordinación
   - Medidas de control
   - Timing crítico

4. INDICADORES DE EJECUCIÓN:
   - ¿Qué observar para confirmar ejecución?
   - Indicadores de éxito por fase
   - Indicadores de problemas

5. MONITOREO Y AJUSTE:
   - ¿Qué monitorear continuamente?
   - Umbrales para ajustes
   - Autoridad para ajustes en ejecución

6. RETROALIMENTACIÓN PARA PRÓXIMO CICLO:
   - ¿Qué información genera esta acción?
   - ¿Qué reacción adversaria esperamos observar?
   - PIRs para próximo OBSERVE

7. PLANES DE CONTINGENCIA:
   - Si X sucede, hacer Y
   - Autoridad delegada para contingencias
   - Reservas y su compromiso

Proporciona plan de acción detallado y ejecutable.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "orders_issued": response.get("ordenes_emitidas", []),
            "resource_allocation": response.get("asignacion_recursos", {}),
            "synchronization": response.get("sincronizacion", {}),
            "execution_indicators": response.get("indicadores_ejecucion", []),
            "monitoring_plan": response.get("plan_monitoreo", {}),
            "feedback_for_next_cycle": response.get("retroalimentacion", {}),
            "contingency_plans": response.get("planes_contingencia", []),
            "execution_status": "initiated"
        }

    def complete_ooda_cycle(
        self,
        db: Session,
        design_id: int,
        cycle_number: int,
        intelligence_reports: List[str],
        sensor_data: Dict[str, Any],
        situation_reports: List[str],
        pmesii_analysis: Dict[str, Any],
        cog_analysis: Dict[str, Any],
        available_coas: List[Dict[str, Any]],
        decision_criteria: Dict[str, Any],
        execution_context: Dict[str, Any]
    ) -> OODACycle:
        """
        Execute complete OODA cycle and save to database

        Args:
            db: Database session
            design_id: Operational design ID
            cycle_number: OODA cycle number
            ... (other parameters for each phase)

        Returns:
            Completed OODA cycle record
        """
        logger.info(f"Executing complete OODA cycle {cycle_number}")

        # OBSERVE
        observations = self.observe(
            intelligence_reports=intelligence_reports,
            sensor_data=sensor_data,
            situation_reports=situation_reports
        )

        # ORIENT
        orientation = self.orient(
            observations=observations,
            pmesii_analysis=pmesii_analysis,
            cog_analysis=cog_analysis
        )

        # DECIDE
        decision = self.decide(
            orientation=orientation,
            available_coas=available_coas,
            decision_criteria=decision_criteria
        )

        # ACT
        action = self.act(
            decision=decision,
            execution_context=execution_context
        )

        # Save to database
        cycle = OODACycle(
            design_id=design_id,
            cycle_number=cycle_number,
            observations=observations,
            environmental_data=sensor_data,
            orientation_analysis=orientation,
            mental_models=orientation.get("mental_model_update", {}),
            decision_criteria=decision_criteria,
            selected_coa=decision.get("selected_coa", ""),
            decision_rationale=decision.get("justification", ""),
            actions_taken=action.get("orders_issued", []),
            execution_plan=action
        )

        db.add(cycle)
        db.commit()
        db.refresh(cycle)

        logger.info(f"OODA cycle {cycle_number} completed and saved: ID {cycle.id}")
        return cycle
