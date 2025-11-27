"""
METT-TC Agent
Mission, Enemy, Terrain/Weather, Troops, Time, Civil considerations
Tactical operational factors analysis
"""

from typing import Dict, Any, Optional
from loguru import logger
from sqlalchemy.orm import Session

from ..ai.ollama_client import get_ollama_client
from ..db.models import METTC


class METTCAgent:
    """
    Agent for METT-TC operational analysis
    """

    def __init__(self, model: str = "llama3"):
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("METTCAgent initialized")

    def analyze_mettc(
        self,
        mission: str,
        area_of_operations: str,
        domain: str = "military",
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Complete METT-TC analysis

        Args:
            mission: Mission statement
            area_of_operations: AO description
            domain: Operational domain
            context: Additional context

        Returns:
            METT-TC analysis
        """
        logger.info("Conducting METT-TC analysis")

        system_prompt = """You are a military tactical planner expert in METT-TC analysis.
Analyze all operational factors comprehensively."""

        prompt = f"""
Análisis METT-TC completo:

MISIÓN: {mission}
ÁREA DE OPERACIONES: {area_of_operations}
DOMINIO: {domain}

Analiza:

1. MISSION (Misión):
   - Tarea(s) esencial(es)
   - Propósito de la misión
   - Estado final deseado
   - Restricciones y limitaciones
   - Relación con misiones superiores

2. ENEMY (Enemigo/Adversario):
   - Composición de fuerzas enemigas
   - Disposición actual
   - Capacidades y limitaciones
   - Cursos de acción probables del enemigo (ECOA)
   - Vulnerabilidades

3. TERRAIN and WEATHER (Terreno y Clima):
   - Análisis OAKOC (Obstacles, Avenues, Key terrain, Observation, Cover/Concealment)
   - Efectos del terreno en operaciones
   - Condiciones meteorológicas actuales y pronóstico
   - Impacto del clima en capacidades

4. TROOPS and SUPPORT AVAILABLE (Tropas y Apoyo):
   - Fuerzas disponibles
   - Capacidades de combate
   - Apoyo de fuego disponible
   - Apoyo logístico
   - Unidades de apoyo (ingenieros, inteligencia, etc.)

5. TIME AVAILABLE (Tiempo Disponible):
   - Tiempo para planificar
   - Tiempo para preparar
   - Tiempo para ejecutar
   - Ventanas de oportunidad
   - Consideraciones de ritmo operacional

6. CIVIL CONSIDERATIONS (Consideraciones Civiles):
   - ASCOPE (Areas, Structures, Capabilities, Organizations, People, Events)
   - Población civil en el AO
   - Infraestructura crítica civil
   - Organizaciones civiles relevantes
   - Eventos civiles importantes

Para cada factor proporciona análisis detallado y su impacto en la misión.
"""

        if context:
            prompt += f"\n\nCONTEXTO:\n{context}"

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return {
            "mission": {
                "essential_tasks": response.get("mision", {}).get("tareas_esenciales", []),
                "purpose": response.get("mision", {}).get("proposito", ""),
                "end_state": response.get("mision", {}).get("estado_final", ""),
                "constraints": response.get("mision", {}).get("restricciones", []),
                "higher_mission_link": response.get("mision", {}).get("enlace_mision_superior", "")
            },
            "enemy": {
                "composition": response.get("enemigo", {}).get("composicion", ""),
                "disposition": response.get("enemigo", {}).get("disposicion", ""),
                "capabilities": response.get("enemigo", {}).get("capacidades", []),
                "limitations": response.get("enemigo", {}).get("limitaciones", []),
                "ecoa": response.get("enemigo", {}).get("ecoa", []),
                "vulnerabilities": response.get("enemigo", {}).get("vulnerabilidades", [])
            },
            "terrain_weather": {
                "oakoc": response.get("terreno_clima", {}).get("oakoc", {}),
                "terrain_effects": response.get("terreno_clima", {}).get("efectos_terreno", ""),
                "weather_current": response.get("terreno_clima", {}).get("clima_actual", {}),
                "weather_forecast": response.get("terreno_clima", {}).get("pronostico", {}),
                "weather_impact": response.get("terreno_clima", {}).get("impacto_clima", "")
            },
            "troops_support": {
                "available_forces": response.get("tropas_apoyo", {}).get("fuerzas_disponibles", []),
                "combat_capabilities": response.get("tropas_apoyo", {}).get("capacidades_combate", {}),
                "fire_support": response.get("tropas_apoyo", {}).get("apoyo_fuego", []),
                "logistics": response.get("tropas_apoyo", {}).get("logistica", {}),
                "support_units": response.get("tropas_apoyo", {}).get("unidades_apoyo", [])
            },
            "time_available": {
                "planning_time": response.get("tiempo", {}).get("tiempo_planificacion", ""),
                "preparation_time": response.get("tiempo", {}).get("tiempo_preparacion", ""),
                "execution_time": response.get("tiempo", {}).get("tiempo_ejecucion", ""),
                "windows": response.get("tiempo", {}).get("ventanas_oportunidad", []),
                "tempo": response.get("tiempo", {}).get("ritmo_operacional", "")
            },
            "civil_considerations": {
                "ascope": response.get("civil", {}).get("ascope", {}),
                "population": response.get("civil", {}).get("poblacion", ""),
                "critical_infrastructure": response.get("civil", {}).get("infraestructura_critica", []),
                "organizations": response.get("civil", {}).get("organizaciones", []),
                "events": response.get("civil", {}).get("eventos", [])
            },
            "domain": domain
        }

    def save_to_db(
        self,
        db: Session,
        design_id: int,
        mettc_data: Dict[str, Any]
    ) -> METTC:
        """Save METT-TC analysis to database"""
        mettc = METTC(
            design_id=design_id,
            mission=mettc_data.get("mission", {}),
            enemy=mettc_data.get("enemy", {}),
            terrain_weather=mettc_data.get("terrain_weather", {}),
            troops_support=mettc_data.get("troops_support", {}),
            time_available=mettc_data.get("time_available", {}),
            civil_considerations=mettc_data.get("civil_considerations", {})
        )

        db.add(mettc)
        db.commit()
        db.refresh(mettc)

        logger.info(f"METT-TC saved to database: ID {mettc.id}")
        return mettc
