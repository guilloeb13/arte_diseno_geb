"""
Actors Agent
Identifies actors, interests, tensions, and harmonies
Based on CAVII doctrine
"""

from typing import Dict, Any, Optional, List
from loguru import logger
from sqlalchemy.orm import Session

from ..ai.ollama_client import get_ollama_client
from ..db.models import Actor


class ActorsAgent:
    """
    Agent for identifying and analyzing operational actors
    """

    def __init__(self, model: str = "llama3"):
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("ActorsAgent initialized")

    def identify_actors(
        self,
        operational_context: str,
        domain: str = "military",
        context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Identify all relevant actors in operational environment

        Args:
            operational_context: Description of operational situation
            domain: Operational domain
            context: Additional context

        Returns:
            List of identified actors with details
        """
        logger.info("Identifying operational actors")

        system_prompt = """You are an expert in strategic actor analysis.
Identify all relevant actors according to CAVII doctrine:
- FRIENDLY: Own forces, allies, partners
- ADVERSARY: Opponents, enemies, hostile forces
- NEUTRAL: Non-aligned, potential allies/adversaries
- COMPETITOR: Economic/political rivals without military conflict

For each actor analyze:
- Interests (what they want)
- Capabilities (what they can do)
- Limitations (what constrains them)
- Relationships with other actors"""

        prompt = f"""
Identifica todos los actores relevantes en este contexto operacional:

CONTEXTO:
{operational_context}

DOMINIO: {domain}

Para cada actor identifica:

1. IDENTIFICACIÓN:
   - Nombre del actor
   - Tipo (friendly/adversary/neutral/competitor)
   - Nivel (estratégico/operacional/táctico)
   - Categoría (estatal/no-estatal/híbrido)

2. INTERESES:
   - Intereses primarios
   - Intereses secundarios
   - Objetivos declarados
   - Objetivos ocultos/inferidos

3. CAPACIDADES:
   - Capacidades militares (si aplica)
   - Capacidades políticas
   - Capacidades económicas
   - Capacidades de información/influencia
   - Otras capacidades relevantes

4. LIMITACIONES:
   - Restricciones políticas
   - Limitaciones de recursos
   - Restricciones legales/éticas
   - Vulnerabilidades
   - Debilidades

5. POSTURA:
   - Posición actual en el conflicto/situación
   - Nivel de compromiso
   - Voluntad de actuar
   - Predictibilidad

Proporciona lista completa de actores con análisis detallado.
"""

        if context:
            prompt += f"\n\nCONTEXTO ADICIONAL:\n{context}"

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return response.get("actores", [])

    def analyze_tensions_harmonies(
        self,
        actors: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze tensions and harmonies between actors

        Args:
            actors: List of identified actors

        Returns:
            Tension and harmony analysis
        """
        logger.info("Analyzing actor tensions and harmonies")

        actors_summary = "\n".join([
            f"- {a.get('nombre', 'Unknown')}: {a.get('tipo', 'unknown')} - Intereses: {a.get('intereses', {}).get('primarios', [])}"
            for a in actors
        ])

        system_prompt = """You are an expert in conflict analysis and game theory.
Analyze relationships between actors to identify:
- TENSIONS: Conflicting interests, competition, hostility
- HARMONIES: Aligned interests, cooperation, mutual benefit
- POTENTIAL SHIFTS: Factors that could change relationships"""

        prompt = f"""
Analiza las tensiones y armonías entre estos actores:

ACTORES:
{actors_summary}

Para cada par de actores relevante, identifica:

1. TENSIONES:
   - Intereses en conflicto
   - Recursos en disputa
   - Valores incompatibles
   - Acciones hostiles
   - Intensidad de la tensión (baja/media/alta)
   - Probabilidad de escalada

2. ARMONÍAS:
   - Intereses compartidos
   - Objetivos comunes
   - Beneficios mutuos
   - Cooperación actual
   - Fuerza de la armonía (débil/moderada/fuerte)
   - Estabilidad de la relación

3. DINÁMICA:
   - Tendencia (tensión aumentando/disminuyendo)
   - Puntos de inflexión potenciales
   - Factores estabilizadores
   - Factores desestabilizadores

4. OPORTUNIDADES DE INFLUENCIA:
   - Cómo explotar tensiones adversarias
   - Cómo fortalecer armonías con aliados
   - Cómo crear nuevas armonías
   - Cómo reducir tensiones si beneficia

Proporciona análisis completo de la red de relaciones.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6
        )

        return {
            "tensions": response.get("tensiones", []),
            "harmonies": response.get("armonias", []),
            "dynamics": response.get("dinamicas", []),
            "influence_opportunities": response.get("oportunidades_influencia", []),
            "network_analysis": response.get("analisis_red", {})
        }

    def analyze_actor_interests(
        self,
        actor_name: str,
        actor_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Deep analysis of specific actor interests

        Args:
            actor_name: Actor name
            actor_data: Actor information

        Returns:
            Detailed interest analysis
        """
        system_prompt = """You are an expert in strategic analysis and game theory.
Analyze actor interests to understand motivations and predict behavior."""

        prompt = f"""
Análisis profundo de intereses para el actor: {actor_name}

DATOS DEL ACTOR:
{actor_data}

Analiza:

1. JERARQUÍA DE INTERESES:
   - Intereses vitales (no negociables)
   - Intereses importantes (alta prioridad)
   - Intereses periféricos (negociables)

2. ANÁLISIS DE MOTIVACIONES:
   - Motivaciones de supervivencia
   - Motivaciones de poder/control
   - Motivaciones económicas
   - Motivaciones ideológicas/valores
   - Motivaciones de prestigio/reputación

3. RACIONALIDAD:
   - Modelo de toma de decisiones
   - Factores que influyen en decisiones
   - Sesgos cognitivos observables
   - Predictibilidad

4. LÍNEAS ROJAS:
   - Acciones que no tolerará
   - Respuestas probables a provocaciones
   - Umbrales de escalada

5. PUNTOS DE APALANCAMIENTO:
   - Intereses que podemos afectar
   - Incentivos efectivos
   - Disuasivos efectivos

Proporciona análisis detallado.
"""

        response = self.ollama.query_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5
        )

        return response

    def save_actors_to_db(
        self,
        db: Session,
        design_id: int,
        actors_data: List[Dict[str, Any]],
        tensions_harmonies: Dict[str, Any]
    ) -> List[Actor]:
        """
        Save actors to database

        Args:
            db: Database session
            design_id: Operational design ID
            actors_data: List of actors
            tensions_harmonies: Tensions and harmonies analysis

        Returns:
            List of created Actor records
        """
        actor_records = []

        for actor_data in actors_data:
            # Find tensions and harmonies for this actor
            actor_tensions = [
                t for t in tensions_harmonies.get("tensions", [])
                if actor_data.get("nombre", "") in [t.get("actor1", ""), t.get("actor2", "")]
            ]
            actor_harmonies = [
                h for h in tensions_harmonies.get("harmonies", [])
                if actor_data.get("nombre", "") in [h.get("actor1", ""), h.get("actor2", "")]
            ]

            actor = Actor(
                design_id=design_id,
                name=actor_data.get("nombre", "Unknown"),
                actor_type=actor_data.get("tipo", "neutral"),
                interests=actor_data.get("intereses", {}),
                capabilities=actor_data.get("capacidades", {}),
                limitations=actor_data.get("limitaciones", {}),
                tensions=actor_tensions,
                harmonies=actor_harmonies
            )

            db.add(actor)
            actor_records.append(actor)

        db.commit()
        for actor in actor_records:
            db.refresh(actor)

        logger.info(f"Saved {len(actor_records)} actors to database")
        return actor_records

    def generate_actor_network_diagram(
        self,
        actors: List[Dict[str, Any]],
        tensions_harmonies: Dict[str, Any]
    ) -> str:
        """
        Generate text-based actor network diagram

        Args:
            actors: List of actors
            tensions_harmonies: Relationships

        Returns:
            Network diagram as text
        """
        diagram = "# ACTOR NETWORK DIAGRAM\n\n"
        diagram += "## Actors\n"

        for actor in actors:
            diagram += f"- [{actor.get('nombre', 'Unknown')}] ({actor.get('tipo', 'unknown')})\n"
            diagram += f"  Intereses: {', '.join(actor.get('intereses', {}).get('primarios', []))}\n"

        diagram += "\n## Tensions (---X---)\n"
        for tension in tensions_harmonies.get("tensions", []):
            diagram += f"{tension.get('actor1', '?')} ---X--- {tension.get('actor2', '?')}\n"
            diagram += f"  Razón: {tension.get('razon', 'Unknown')}\n"
            diagram += f"  Intensidad: {tension.get('intensidad', 'unknown')}\n\n"

        diagram += "\n## Harmonies (<==>)\n"
        for harmony in tensions_harmonies.get("harmonies", []):
            diagram += f"{harmony.get('actor1', '?')} <==> {harmony.get('actor2', '?')}\n"
            diagram += f"  Razón: {harmony.get('razon', 'Unknown')}\n"
            diagram += f"  Fuerza: {harmony.get('fuerza', 'unknown')}\n\n"

        return diagram
