"""
Report Generator Agent
Generates comprehensive doctrinal reports
Integrates all analysis components into cohesive operational design documents
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from loguru import logger
from sqlalchemy.orm import Session

from ..ai.ollama_client import get_ollama_client
from ..db.models import Report


class ReportAgent:
    """
    Agent for generating operational design reports
    """

    def __init__(self, model: str = "llama3"):
        self.ollama = get_ollama_client(model)
        self.model = model
        logger.info("ReportAgent initialized")

    def generate_full_operational_design(
        self,
        ofd_data: Dict[str, Any],
        problem_data: Dict[str, Any],
        pmesii_data: Dict[str, Any],
        actors_data: List[Dict[str, Any]],
        cog_data: Dict[str, Any],
        coas_data: List[Dict[str, Any]],
        selected_coa: str,
        domain: str = "military"
    ) -> str:
        """
        Generate complete operational design document

        Args:
            ofd_data: OFD analysis
            problem_data: Operational problem
            pmesii_data: PMESII analysis
            actors_data: Actors analysis
            cog_data: CoG analysis
            coas_data: COAs with evaluations
            selected_coa: Selected COA name
            domain: Operational domain

        Returns:
            Markdown formatted operational design document
        """
        logger.info("Generating full operational design document")

        report = f"""# DISEÑO OPERACIONAL
## {domain.upper()} OPERATIONS

**Fecha de generación:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}

---

## 1. OBJETIVO FINAL DESEADO (OFD)

### OFD Original
{ofd_data.get('original_ofd', '')}

### OFD Refinado
{ofd_data.get('refined_ofd', '')}

### Análisis FAA

**FACTIBILIDAD:** {ofd_data.get('feasibility', {}).get('assessment', '')}
{ofd_data.get('feasibility', {}).get('analysis', '')}

**ACEPTABILIDAD:** {ofd_data.get('acceptability', {}).get('assessment', '')}
{ofd_data.get('acceptability', {}).get('analysis', '')}

**ADECUACIÓN:** {ofd_data.get('adequacy', {}).get('assessment', '')}
{ofd_data.get('adequacy', {}).get('analysis', '')}

---

## 2. PROBLEMA OPERACIONAL

### Enunciado del Problema
{problem_data.get('problem_statement', '')}

### Estado Actual
{problem_data.get('current_state', '')}

### Estado Deseado
{problem_data.get('desired_state', '')}

### Tensión Estratégica
{problem_data.get('strategic_tension', {}).get('description', '')}

**Obstáculos Principales:**
"""

        for obstacle in problem_data.get('strategic_tension', {}).get('obstacles', []):
            report += f"- {obstacle}\n"

        report += f"""
---

## 3. ANÁLISIS DEL ENTORNO OPERACIONAL (PMESII-PT)

### 3.1 Político
{pmesii_data.get('political', {}).get('analysis', '')}

**Actores Políticos Clave:**
"""
        for actor in pmesii_data.get('political', {}).get('key_actors', []):
            report += f"- {actor}\n"

        report += f"""
### 3.2 Militar
{pmesii_data.get('military', {}).get('analysis', '')}

### 3.3 Económico
{pmesii_data.get('economic', {}).get('analysis', '')}

### 3.4 Social
{pmesii_data.get('social', {}).get('analysis', '')}

### 3.5 Información
{pmesii_data.get('information', {}).get('analysis', '')}

### 3.6 Infraestructura
{pmesii_data.get('infrastructure', {}).get('analysis', '')}

### 3.7 Entorno Físico
{pmesii_data.get('physical_environment', {}).get('analysis', '')}

---

## 4. ACTORES

"""
        for actor in actors_data:
            report += f"""
### {actor.get('nombre', 'Unknown')} ({actor.get('tipo', 'unknown')})

**Intereses Primarios:**
"""
            for interest in actor.get('intereses', {}).get('primarios', []):
                report += f"- {interest}\n"

            report += f"""
**Capacidades Clave:**
"""
            for cap in actor.get('capacidades', {}).get('principales', [])[:5]:
                report += f"- {cap}\n"

        report += f"""
---

## 5. CENTRO DE GRAVEDAD (EIKMEIER)

### Centro de Gravedad Amigo
**CoG:** {cog_data.get('friendly_cog', {}).get('identification', '')}

**Capacidades Críticas:**
"""
        for cc in cog_data.get('friendly_critical_capabilities', [])[:5]:
            report += f"- {cc if isinstance(cc, str) else cc.get('capability', '')}\n"

        report += f"""
**Vulnerabilidades Críticas:**
"""
        for cv in cog_data.get('friendly_critical_vulnerabilities', [])[:5]:
            report += f"- {cv if isinstance(cv, str) else cv.get('vulnerability', '')}\n"

        report += f"""
### Centro de Gravedad Adversario
**CoG:** {cog_data.get('adversary_cog', {}).get('identification', '')}

**Capacidades Críticas:**
"""
        for cc in cog_data.get('adversary_critical_capabilities', [])[:5]:
            report += f"- {cc if isinstance(cc, str) else cc.get('capability', '')}\n"

        report += f"""
**Vulnerabilidades Críticas (Objetivos):**
"""
        for cv in cog_data.get('adversary_critical_vulnerabilities', [])[:5]:
            report += f"- {cv if isinstance(cv, str) else cv.get('vulnerability', '')}\n"

        report += f"""
---

## 6. LÍNEAS DE ACCIÓN (COAs)

"""
        for coa in coas_data:
            selected_marker = "**[SELECCIONADA]**" if coa.get('name') == selected_coa else ""
            report += f"""
### {coa.get('name', '')} {selected_marker}

**Concepto:** {coa.get('concept', '')}

**Tipo:** {coa.get('coa_type', '')}

**Líneas de Esfuerzo:**
"""
            for loe in coa.get('lines_of_effort', []):
                report += f"- {loe.get('nombre', '') if isinstance(loe, dict) else loe}\n"

            report += f"""
**Puntuaciones:**
- Factibilidad: {coa.get('feasibility_score', 0)}/10
- Aceptabilidad: {coa.get('acceptability_score', 0)}/10
- Adecuación: {coa.get('suitability_score', 0)}/10
- **Total: {coa.get('overall_score', 0)}/10**

**Ventajas:**
"""
            for adv in (coa.get('advantages', []) or [])[:3]:
                report += f"- {adv}\n"

            report += f"""
**Desventajas:**
"""
            for dis in (coa.get('disadvantages', []) or [])[:3]:
                report += f"- {dis}\n"

        report += f"""
---

## 7. COA SELECCIONADA: {selected_coa}

La COA seleccionada ha sido evaluada como la mejor opción para alcanzar el OFD considerando:
- Factibilidad con recursos disponibles
- Aceptabilidad de costos y riesgos
- Adecuación para resolver el problema operacional
- Explotación de vulnerabilidades adversarias

---

## 8. RECOMENDACIONES

### Acciones Inmediatas
- Iniciar preparación de fuerzas para la COA seleccionada
- Completar inteligencia sobre vulnerabilidades críticas adversarias
- Establecer medidas de protección para vulnerabilidades críticas propias
- Coordinar con actores aliados y partners

### Decisiones Pendientes
- Timing exacto de iniciación de operaciones
- Asignación final de recursos entre líneas de esfuerzo
- Determinación de autoridades delegadas

### Riesgos a Monitorear
- Cambios en disposición de fuerzas adversarias
- Ventanas meteorológicas
- Cambios en situación política/diplomática
- Estado de alistamiento de fuerzas

---

**FIN DEL DISEÑO OPERACIONAL**

*Documento generado por AOD-IA System*
"""

        return report

    def generate_cog_report(
        self,
        cog_data: Dict[str, Any]
    ) -> str:
        """
        Generate focused CoG analysis report

        Args:
            cog_data: Center of Gravity analysis

        Returns:
            Markdown formatted CoG report
        """
        logger.info("Generating CoG analysis report")

        # Generate from CoG agent's diagram method
        from ..agents.cog_agent import CoGAgent
        cog_agent = CoGAgent()

        return cog_agent.generate_cog_diagram(cog_data)

    def generate_coa_comparison_matrix(
        self,
        coas_evaluated: List[Dict[str, Any]]
    ) -> str:
        """
        Generate COA comparison matrix

        Args:
            coas_evaluated: List of evaluated COAs

        Returns:
            Markdown formatted comparison matrix
        """
        logger.info("Generating COA comparison matrix")

        matrix = "# MATRIZ DE COMPARACIÓN DE COAs\n\n"
        matrix += "| COA | Factibilidad | Aceptabilidad | Adecuación | Total | Recomendación |\n"
        matrix += "|-----|--------------|---------------|------------|-------|---------------|\n"

        for coa in coas_evaluated:
            name = coa.get('coa_name', '')
            feas = coa.get('feasibility', {}).get('score', 0)
            acc = coa.get('acceptability', {}).get('score', 0)
            suit = coa.get('suitability', {}).get('score', 0)
            total = coa.get('overall_score', 0)
            ranking = coa.get('ranking', 0)

            rec = "★★★" if ranking == 1 else ("★★" if ranking == 2 else "★")

            matrix += f"| {name} | {feas}/10 | {acc}/10 | {suit}/10 | **{total}/10** | {rec} |\n"

        matrix += "\n## Leyenda\n"
        matrix += "- ★★★ = Recomendada (primera opción)\n"
        matrix += "- ★★ = Alternativa (segunda opción)\n"
        matrix += "- ★ = Viable pero no recomendada\n"

        return matrix

    def save_report_to_db(
        self,
        db: Session,
        design_id: int,
        report_type: str,
        title: str,
        content: str
    ) -> Report:
        """
        Save report to database

        Args:
            db: Database session
            design_id: Operational design ID
            report_type: Type of report
            title: Report title
            content: Report content (markdown)

        Returns:
            Created Report record
        """
        report = Report(
            design_id=design_id,
            report_type=report_type,
            title=title,
            content=content,
            format="markdown"
        )

        db.add(report)
        db.commit()
        db.refresh(report)

        logger.info(f"Report saved to database: ID {report.id}")
        return report
