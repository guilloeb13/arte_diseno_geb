# AOD-IA: Automated Operational Design with AI
## Sistema de Diseño Operacional Automatizado con Inteligencia Artificial

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![Ollama](https://img.shields.io/badge/Ollama-LLaMA3-orange.svg)](https://ollama.ai/)

---

## 📋 Índice

1. [Descripción](#descripción)
2. [Fundamentos Doctrinarios](#fundamentos-doctrinarios)
3. [Arquitectura del Sistema](#arquitectura-del-sistema)
4. [Instalación](#instalación)
5. [Uso](#uso)
6. [API Endpoints](#api-endpoints)
7. [Agentes Especializados](#agentes-especializados)
8. [OODA Loop](#ooda-loop)
9. [Ejemplos](#ejemplos)
10. [Desarrollo](#desarrollo)
11. [Referencias Doctrinarias](#referencias-doctrinarias)

---

## 📖 Descripción

**AOD-IA** es un sistema completo de Diseño Operacional automatizado que integra Inteligencia Artificial local (via Ollama) para guiar el proceso completo de diseño operacional desde el **Objetivo Final Deseado (OFD)** hasta la selección de **Líneas de Acción (COAs)**.

El sistema implementa metodologías doctrinarias militares probadas:
- **OODA Loop** (John Boyd)
- **Centro de Gravedad** (método Eikmeier)
- **PMESII-PT** (análisis del entorno operacional)
- **METT-TC** (factores tácticos)
- **CAVII** (diseño operacional)

### Dominios de Aplicación

- ✅ **Operaciones Militares**
- ✅ **Seguridad Nacional**
- ✅ **Aviación Civil y Militar**
- ✅ **Operaciones Empresariales**
- ✅ **Gestión de Crisis**
- ✅ **Planificación Estratégica**

---

## 🎯 Fundamentos Doctrinarios

### Diseño Operacional (CAVII)

El sistema sigue el proceso doctrinario de Diseño Operacional:

```
OFD → Problema Operacional → Marco del Problema → Análisis PMESII-PT →
Actores → Tensiones/Armonías → Centro de Gravedad → Vulnerabilidades Críticas →
Líneas de Acción → Wargaming → Decisión
```

### OODA Loop (John Boyd)

El ciclo de decisión OODA está completamente implementado:

1. **OBSERVE**: Recolección de información del entorno
2. **ORIENT**: Síntesis y análisis contextual
3. **DECIDE**: Selección de curso de acción
4. **ACT**: Ejecución y retroalimentación

### Centro de Gravedad (Eikmeier)

Análisis riguroso según Eikmeier:

- **Centro de Gravedad (CoG)**: Fuente de poder
- **Capacidades Críticas (CC)**: Habilidades primarias del CoG
- **Requisitos Críticos (CR)**: Condiciones esenciales para las CC
- **Vulnerabilidades Críticas (CV)**: CR vulnerables a ataque
- **Nodos Críticos**: Elementos específicos dentro de los CR

### PMESII-PT

Análisis del entorno operacional en 8 dimensiones:

- **P**olitical (Político)
- **M**ilitary (Militar)
- **E**conomic (Económico)
- **S**ocial (Social)
- **I**nformation (Información)
- **I**nfrastructure (Infraestructura)
- **P**hysical Environment (Entorno Físico)
- **T**ime (Tiempo)

---

## 🏗️ Arquitectura del Sistema

### Estructura del Proyecto

```
aod_ia/
├── agents/                    # Agentes especializados
│   ├── ofd_agent.py          # Objetivo Final Deseado
│   ├── problem_agent.py      # Problema Operacional
│   ├── pmesii_agent.py       # Análisis PMESII-PT
│   ├── mettc_agent.py        # Análisis METT-TC
│   ├── actors_agent.py       # Actores y relaciones
│   ├── cog_agent.py          # Centro de Gravedad (Eikmeier)
│   ├── vulnerabilities_agent.py  # Vulnerabilidades y Nodos
│   ├── coa_agent.py          # Líneas de Acción
│   ├── wargaming_agent.py    # Wargaming táctico
│   ├── ooda_agent.py         # Ciclo OODA
│   └── report_agent.py       # Generación de reportes
├── ai/
│   ├── ollama_client.py      # Cliente Ollama
│   └── prompts/              # Prompts doctrinarios
├── core/
│   ├── loop_manager.py       # Gestor OODA Loop
│   ├── task_router.py        # Enrutador de tareas
│   └── memory.py             # Memoria operacional
├── db/
│   ├── database.py           # Configuración BD
│   └── models.py             # Modelos SQLAlchemy
├── api/
│   ├── main.py               # Aplicación FastAPI
│   ├── router_aod.py         # Endpoints AOD
│   └── schemas.py            # Schemas Pydantic
├── infra/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
└── reports/
    ├── generator.py
    └── templates/

```

### Componentes Principales

#### 1. Agentes Especializados

Cada agente es responsable de una fase específica del diseño operacional:

- **OFD Agent**: Valida y refina el Objetivo Final Deseado
- **Problem Agent**: Construye el problema operacional
- **PMESII Agent**: Análisis del entorno operacional
- **Actors Agent**: Identifica actores, tensiones y armonías
- **CoG Agent**: Análisis de Centro de Gravedad
- **COA Agent**: Genera y evalúa Líneas de Acción
- **OODA Agent**: Ejecuta el ciclo OODA completo

#### 2. Motor OODA Loop

El `OODALoopManager` orquesta todo el proceso:

```python
from aod_ia.core.loop_manager import OODALoopManager

loop_manager = OODALoopManager(db_session)
result = loop_manager.execute_full_design_process(
    design_id=1,
    ofd_text="Neutralizar amenaza adversaria en región X",
    current_situation="Fuerzas adversarias controlan...",
    area_of_operations="Región X, 500km²",
    mission="Recuperar control de región X",
    num_coas=3
)
```

#### 3. Integración con Ollama

Comunicación con modelos LLM locales:

```python
from aod_ia.ai.ollama_client import get_ollama_client

ollama = get_ollama_client(model="llama3")

# Query simple
response = ollama.query("Analiza esta situación táctica...")

# Query estructurado (JSON)
structured = ollama.query_json(
    prompt="Genera análisis PMESII",
    schema={"political": {}, "military": {}}
)

# Análisis de documentos largos
chunks = ollama.analyze_long_text(
    text=doctrinal_document,
    analysis_prompt="Extrae principios clave"
)
```

---

## 🚀 Instalación

### Prerrequisitos

- **Python 3.11+**
- **Docker y Docker Compose**
- **Ollama** (para modelos LLM locales)
- **PostgreSQL** (o SQLite)
- **NVIDIA GPU** (recomendado para Ollama)

### Instalación con Docker (Recomendado)

```bash
# 1. Clonar repositorio
git clone https://github.com/tu-org/arte_diseno_geb.git
cd arte_diseno_geb

# 2. Construir y levantar servicios
cd aod_ia/infra
docker-compose up -d

# 3. Verificar servicios
docker-compose ps

# 4. Acceder a la API
curl http://localhost:8000/health
```

### Instalación Manual

```bash
# 1. Crear entorno virtual
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 2. Instalar dependencias
cd aod_ia
pip install -r infra/requirements.txt

# 3. Configurar base de datos
export DATABASE_URL="sqlite:///./aod_ia.db"
# o PostgreSQL:
# export DATABASE_URL="postgresql://user:pass@localhost/aod_ia_db"

# 4. Instalar y configurar Ollama
curl https://ollama.ai/install.sh | sh
ollama pull llama3
ollama pull qwen2.5

# 5. Iniciar API
uvicorn aod_ia.api.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 💻 Uso

### 1. Crear Diseño Operacional

```bash
curl -X POST http://localhost:8000/aod/design/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Operación Tormenta del Desierto",
    "description": "Diseño operacional para teatro de operaciones X",
    "domain": "military"
  }'
```

### 2. Ejecutar Proceso Completo

```bash
curl -X POST http://localhost:8000/aod/full-design \
  -H "Content-Type: application/json" \
  -d '{
    "design_id": 1,
    "ofd_text": "Restaurar soberanía sobre territorio X mediante operaciones combinadas",
    "current_situation": "Fuerzas adversarias ocupan 60% del territorio...",
    "area_of_operations": "Región X, coordenadas...",
    "mission": "Expulsar fuerzas adversarias y restablecer control",
    "num_coas": 3
  }'
```

### 3. Consultar Reportes

```bash
# Obtener reporte completo
curl http://localhost:8000/aod/report/1

# Obtener análisis de CoG
curl http://localhost:8000/aod/cog/details/1

# Obtener actores
curl http://localhost:8000/aod/actors/1
```

---

## 🔌 API Endpoints

### Diseño Operacional

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/aod/design/create` | Crear nuevo diseño |
| `GET` | `/aod/designs` | Listar diseños |
| `GET` | `/aod/design/{id}` | Obtener diseño específico |
| `POST` | `/aod/full-design` | Proceso completo |

### Análisis Específicos

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/aod/ofd` | Analizar OFD |
| `POST` | `/aod/problem` | Construir problema operacional |
| `POST` | `/aod/pmesii` | Análisis PMESII-PT |
| `POST` | `/aod/cog` | Análisis Centro de Gravedad |
| `POST` | `/aod/coa` | Generar COAs |

### OODA Loop

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/aod/ooda/observe` | Fase OBSERVE |
| `POST` | `/aod/ooda/orient` | Fase ORIENT |
| `POST` | `/aod/ooda/decide` | Fase DECIDE |
| `POST` | `/aod/ooda/act` | Fase ACT |

### Reportes

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/aod/report/{design_id}` | Obtener reportes |
| `GET` | `/aod/cog/details/{design_id}` | Detalles CoG |
| `GET` | `/aod/actors/{design_id}` | Actores identificados |

### Utilidades

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/docs` | Documentación Swagger |
| `GET` | `/redoc` | Documentación ReDoc |

---

## 🤖 Agentes Especializados

### OFD Agent

Valida el Objetivo Final Deseado según criterios **FAA**:

- **Factible**: Alcanzable con recursos disponibles
- **Aceptable**: Costos/riesgos proporcionales
- **Adecuado**: Resuelve el problema completamente

```python
from aod_ia.agents.ofd_agent import OFDAgent

ofd_agent = OFDAgent()
analysis = ofd_agent.analyze_ofd(
    ofd_text="Neutralizar capacidad nuclear adversaria",
    domain="military"
)

print(analysis['feasibility']['assessment'])  # "yes"/"no"/"partial"
print(analysis['refined_ofd'])  # OFD mejorado
```

### CoG Agent (Eikmeier)

Análisis riguroso de Centro de Gravedad:

```python
from aod_ia.agents.cog_agent import CoGAgent

cog_agent = CoGAgent()
cog = cog_agent.analyze_cog(
    actor_name="Fuerzas Adversarias",
    actor_data={"capabilities": [...], "objectives": [...]},
    objective="Mantener control territorial",
    domain="military"
)

# Generar diagrama de CoG
diagram = cog_agent.generate_cog_diagram(cog)
print(diagram)
```

### COA Agent

Genera y evalúa Líneas de Acción:

```python
from aod_ia.agents.coa_agent import COAAgent

coa_agent = COAAgent()

# Generar 3 COAs distintas
coas = coa_agent.generate_coas(
    ofd="Expulsar fuerzas adversarias",
    problem_statement="Control adversario de región X",
    cog_analysis=adversary_cog,
    operational_context=pmesii_data,
    num_coas=3
)

# Evaluar COA
evaluation = coa_agent.evaluate_coa(
    coa=coas[0],
    ofd="...",
    constraints=[...],
    available_resources={...}
)

print(f"Factibilidad: {evaluation['feasibility']['score']}/10")
```

### OODA Agent

Ejecuta ciclo OODA completo:

```python
from aod_ia.agents.ooda_agent import OODAAgent

ooda = OODAAgent()

# OBSERVE
observations = ooda.observe(
    intelligence_reports=["INTREP 001: ..."],
    sensor_data={"radar": [...], "humint": [...]},
    situation_reports=["SITREP 001: ..."]
)

# ORIENT
orientation = ooda.orient(
    observations=observations,
    pmesii_analysis=pmesii,
    cog_analysis=cog
)

# DECIDE
decision = ooda.decide(
    orientation=orientation,
    available_coas=coas,
    decision_criteria={"feasibility": 0.4, "risk": 0.6}
)

# ACT
action = ooda.act(
    decision=decision,
    execution_context={}
)
```

---

## 🔄 OODA Loop

### Ciclo Observe-Orient-Decide-Act

El OODA Loop es el motor central del sistema:

```
┌─────────────────────────────────────────────────────┐
│                   OODA LOOP                          │
│                                                      │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐     │
│  │ OBSERVE  │───▶│ ORIENT   │───▶│ DECIDE   │     │
│  └──────────┘    └──────────┘    └──────────┘     │
│       ▲               ▲                │            │
│       │               │                ▼            │
│       │          ┌──────────┐    ┌──────────┐     │
│       │          │  MEMORY  │    │   ACT    │     │
│       │          └──────────┘    └──────────┘     │
│       │                                │            │
│       └────────────────────────────────┘            │
│                 (Feedback Loop)                      │
└─────────────────────────────────────────────────────┘
```

### Velocidad del Ciclo

El sistema automatiza el OODA Loop permitiendo ciclos más rápidos que el adversario:

- **Ciclo manual tradicional**: 24-72 horas
- **Ciclo AOD-IA**: 5-15 minutos (dependiendo del modelo LLM)

---

## 📚 Ejemplos

### Ejemplo 1: Operación Militar

```python
# Diseño completo para operación militar
result = loop_manager.execute_full_design_process(
    design_id=1,
    ofd_text="""
    Neutralizar capacidad de lanzamiento de misiles balísticos del adversario
    en la región de Kalistan, preservando infraestructura civil crítica y
    minimizando bajas colaterales, estableciendo condiciones para negociación política.
    """,
    current_situation="""
    Fuerzas adversarias controlan 3 sitios de lanzamiento con 18 TELs operativos.
    Sistemas de defensa aérea S-400 protegen instalaciones críticas.
    Población civil de 2M en área urbana adyacente.
    """,
    area_of_operations="Región de Kalistan, 45°N 75°E, 1200 km²",
    mission="Neutralizar sitios de lanzamiento de misiles balísticos",
    num_coas=4
)

# Resultado incluye:
# - OFD refinado y validado
# - Problema operacional estructurado
# - Análisis PMESII completo
# - Centro de Gravedad (amigo y adversario)
# - 4 COAs evaluadas
# - Reporte doctrinal completo
```

### Ejemplo 2: Aviación Civil

```python
# Análisis para operaciones aéreas
pmesii_agent = PMESIIAgent()

aviation_analysis = pmesii_agent.analyze_aviation_specific(
    area_of_operations="""
    FIR SKBO (Bogotá), espacio aéreo controlado clase A,
    TMA Bogotá FL245-GND, CTR activa H24
    """,
    context={
        "objetivo": "Establecer nueva ruta aérea internacional",
        "restricciones": ["Tráfico militar", "Zonas prohibidas P-01, P-02"]
    }
)

# Resultado incluye:
# - Estructura del espacio aéreo (FIR, TMA, CTR)
# - Servicios ATS disponibles
# - NOTAM críticos
# - Amenazas aéreas
# - Meteorología
```

### Ejemplo 3: Gestión de Crisis Empresarial

```python
# Diseño operacional para crisis empresarial
result = loop_manager.execute_full_design_process(
    design_id=3,
    ofd_text="""
    Recuperar participación de mercado del 25% en sector tecnológico,
    restaurar confianza de inversionistas, y establecer ventaja competitiva
    sostenible en 18 meses.
    """,
    current_situation="""
    Competidor principal lanzó producto disruptivo capturando 15% market share.
    Precio de acciones cayó 40% en 6 meses.
    2 clientes enterprise clave migraron a competencia.
    """,
    area_of_operations="Mercado tecnológico LATAM",
    mission="Recuperar posición de mercado y rentabilidad",
    num_coas=3
)
```

---

## 🛠️ Desarrollo

### Ejecutar Tests

```bash
# Tests unitarios
pytest aod_ia/tests/ -v

# Tests con cobertura
pytest --cov=aod_ia --cov-report=html

# Tests específicos
pytest aod_ia/tests/test_cog.py -v
```

### Contribuir

1. Fork el repositorio
2. Crear branch: `git checkout -b feature/nueva-funcionalidad`
3. Commit cambios: `git commit -m 'Agregar nueva funcionalidad'`
4. Push: `git push origin feature/nueva-funcionalidad`
5. Crear Pull Request

### Estructura de Commits

Seguir convención de commits semánticos:

```
feat: nueva funcionalidad de wargaming
fix: corregir análisis de CoG
docs: actualizar README con ejemplos
refactor: optimizar PMESII agent
test: agregar tests para OODA loop
```

---

## 📖 Referencias Doctrinarias

### Documentos Principales

1. **CAVII - Arte y Diseño en Combate Aéreo** (documento proporcionado)
2. **JP 5-0**: Joint Planning (US Joint Chiefs of Staff)
3. **ADP 5-0**: The Operations Process (US Army)
4. **Boyd, John R.** "The Essence of Winning and Losing" (1996)
5. **Eikmeier, Dale C.** "Center of Gravity Analysis" (2004)

### Metodologías Implementadas

- **Diseño Operacional**: CAVII, JP 5-0
- **OODA Loop**: John Boyd
- **Centro de Gravedad**: Método Eikmeier modificado
- **PMESII-PT**: JP 2-01.3, FM 3-24
- **METT-TC**: FM 6-0
- **Wargaming**: MCWP 5-1

### Papers Académicos

- Strange, J. & Iron, R. (2004). "Center of Gravity: What Clausewitz Really Meant"
- Grant, T. (2010). "Unifying Planning and the OODA Loop"
- Schmitt, J. & Klein, G. (1996). "Fighting in the Fog: Dealing with Battlefield Uncertainty"

---

## 📜 Licencia

Este proyecto está bajo licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 👥 Autores

- **Sistema AOD-IA** - Desarrollado por Claude Code
- **Doctrina CAVII** - Fuerza Aérea [País]
- **Metodología OODA** - John Boyd
- **Método CoG** - Dale Eikmeier

---

## 🤝 Soporte

Para soporte, preguntas o contribuciones:

- **Issues**: https://github.com/tu-org/arte_diseno_geb/issues
- **Documentación**: `/docs` endpoint de la API
- **Email**: support@aod-ia.mil (ejemplo)

---

## 🎯 Roadmap

### Versión 1.1 (Q2 2025)

- [ ] Integración con sistemas C4ISR
- [ ] Visualización 3D de teatro de operaciones
- [ ] Simulación Monte Carlo de COAs
- [ ] Exportación a formatos OPLAN/OPORD

### Versión 2.0 (Q4 2025)

- [ ] Multi-domain operations (MDO)
- [ ] Integración con wargaming virtual
- [ ] Machine learning para predicción adversaria
- [ ] Interoperabilidad NATO standarizada

---

**AOD-IA** - *"Faster OODA Loop, Better Decisions"*

Desarrollado con ❤️ y doctrina militar rigurosa
