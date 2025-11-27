"""
Example Usage of AOD-IA System
Demonstrates complete operational design workflow
"""

from aod_ia.db.database import SessionLocal, init_db
from aod_ia.core.loop_manager import OODALoopManager
from loguru import logger
import sys

# Configure logging
logger.remove()
logger.add(sys.stderr, level="INFO")


def main():
    """
    Execute example operational design process
    """

    # Initialize database
    logger.info("Initializing database...")
    init_db()

    # Create database session
    db = SessionLocal()

    try:
        # Create OODA Loop Manager
        logger.info("Creating OODA Loop Manager...")
        loop_manager = OODALoopManager(db, model="llama3")

        # Create operational design
        logger.info("Creating operational design...")
        design = loop_manager.create_operational_design(
            name="Operación Ejemplo - Neutralización de Amenaza",
            description="Diseño operacional de ejemplo para demostración del sistema AOD-IA",
            domain="military"
        )

        logger.info(f"Design created with ID: {design.id}")

        # Execute full design process
        logger.info("Executing full operational design process...")

        result = loop_manager.execute_full_design_process(
            design_id=design.id,
            ofd_text="""
            Neutralizar la capacidad operacional de las fuerzas adversarias en la región Delta,
            restaurar la seguridad de las líneas de comunicación estratégicas,
            y establecer condiciones favorables para operaciones de estabilización,
            minimizando bajas civiles y preservando infraestructura crítica.
            """,
            current_situation="""
            Las fuerzas adversarias controlan aproximadamente el 60% de la región Delta,
            incluyendo 2 aeródromos tácticos y la principal carretera de suministro.
            Cuentan con sistemas de defensa aérea de corto alcance y artillería autopropulsada.
            La población civil estimada en el área es de 450,000 habitantes.
            Presencia de organizaciones internacionales humanitarias en ciudades principales.
            """,
            area_of_operations="""
            Región Delta: Área de 2,500 km² en coordenadas 35°N 45°E.
            Terreno mixto: urbano (30%), montañoso (40%), llanuras (30%).
            Clima: Continental, temperatura actual 15°C, pronóstico de lluvias en 72h.
            Infraestructura: 2 aeródromos, 1 puerto fluvial, red vial principal deteriorada.
            """,
            mission="""
            Expulsar fuerzas adversarias de la región Delta mediante operaciones combinadas,
            restablecer control de líneas de comunicación estratégicas,
            y facilitar operaciones de estabilización subsecuentes.
            """,
            num_coas=3
        )

        # Display results
        logger.info("\n" + "="*80)
        logger.info("OPERATIONAL DESIGN PROCESS COMPLETED")
        logger.info("="*80)

        # OFD Results
        logger.info("\n--- OBJETIVO FINAL DESEADO (OFD) ---")
        logger.info(f"Original: {result['ofd']['original_ofd'][:100]}...")
        logger.info(f"Refinado: {result['ofd']['refined_ofd'][:100]}...")
        logger.info(f"Factibilidad: {result['ofd']['feasibility']['assessment']}")
        logger.info(f"Aceptabilidad: {result['ofd']['acceptability']['assessment']}")
        logger.info(f"Adecuación: {result['ofd']['adequacy']['assessment']}")

        # Problem
        logger.info("\n--- PROBLEMA OPERACIONAL ---")
        logger.info(f"Enunciado: {result['problem']['problem_statement'][:150]}...")

        # PMESII
        logger.info("\n--- ANÁLISIS PMESII ---")
        logger.info(f"Dimensiones analizadas: {len(result['pmesii'])}")

        # CoG
        if result.get('cog_adversary'):
            logger.info("\n--- CENTRO DE GRAVEDAD ADVERSARIO ---")
            logger.info(f"CoG: {result['cog_adversary']['center_of_gravity']['identification']}")
            logger.info(f"Capacidades Críticas: {len(result['cog_adversary']['critical_capabilities'])}")
            logger.info(f"Vulnerabilidades Críticas: {len(result['cog_adversary']['critical_vulnerabilities'])}")

        # COAs
        logger.info("\n--- LÍNEAS DE ACCIÓN (COAs) ---")
        for i, coa in enumerate(result['coas'], 1):
            logger.info(f"\nCOA {i}: {coa['name']}")
            logger.info(f"  Tipo: {coa['coa_type']}")
            logger.info(f"  Concepto: {coa['concept'][:100]}...")

        # Recommendation
        logger.info("\n--- RECOMENDACIÓN ---")
        recommended = result['coa_comparison']['recommended_coa']
        logger.info(f"COA Recomendada: {recommended}")
        logger.info(f"Justificación: {result['coa_comparison']['justification'][:150]}...")

        # Report
        logger.info("\n--- REPORTE GENERADO ---")
        logger.info(f"Longitud del reporte: {len(result['report'])} caracteres")
        logger.info("Reporte completo disponible en la base de datos")

        # Save report to file
        report_filename = f"aod_ia/reports/operational_design_{design.id}.md"
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write(result['report'])

        logger.info(f"\nReporte guardado en: {report_filename}")

        logger.info("\n" + "="*80)
        logger.info("SUCCESS: Operational design process completed successfully!")
        logger.info("="*80)

    except Exception as e:
        logger.error(f"Error during operational design process: {e}")
        import traceback
        traceback.print_exc()

    finally:
        db.close()


if __name__ == "__main__":
    logger.info("AOD-IA Example Usage Script")
    logger.info("============================\n")

    logger.warning("PREREQUISITE: Ensure Ollama is running with llama3 model")
    logger.warning("Run: ollama serve")
    logger.warning("Run: ollama pull llama3\n")

    main()
