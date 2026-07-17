# AI Engineering Labs

Portfolio técnico de **Gabriela Ojcius** orientado a roles de AI Engineer, Backend Python y
Microsoft Data & AI.

Este repositorio funciona como catálogo central. Cada laboratorio evoluciona en un repositorio
independiente cuando alcanza un MVP ejecutable, probado y documentado.

## Propuesta de valor

Diseño soluciones de datos, analítica e inteligencia artificial integrando Power BI, Python,
agentes de IA, gobierno de datos y tecnologías Microsoft.

## Laboratorios

| # | Laboratorio | Estado | Evidencia principal |
|---|---|---|---|
| 01 | [Agentic AI Patterns](labs/01-agentic-ai-patterns/) | In Progress | Loop con herramientas, límites y Responses API |
| 02 | [FastAPI AI Backend](labs/02-fastapi-ai-backend/) | In Progress | API Python, validación, OpenAPI y tests |
| 03 | [RAG & Vector Search](labs/03-rag-vector-search/) | In Progress | Retrieval híbrido, RRF y fuentes citables |
| 04 | LLM Evaluation & Observability | Planned | Calidad, latencia, tokens, costos y regresión |
| 05 | Azure AI Production | Planned | Azure OpenAI, Functions, Container Apps y Key Vault |
| 06 | AI Data Governance | In Progress | Fabric, Power BI, clasificación sensible y revisión humana |
| 07 | Power BI TMDL & MCP Agent | In Progress | TMDL, herramientas MCP y agente especializado |
| 08 | AI-Assisted Delivery | Planned | Codex, revisión humana, CI/CD y decisiones técnicas |

## Primer proyecto en desarrollo

### AI Data Governance Lab

MVP local que inventaría activos de Microsoft Fabric y Power BI, evalúa calidad de documentación
y propone clasificaciones explicables para campos sensibles. Las sugerencias requieren aprobación
humana antes de aplicar políticas de acceso o transformación.

Evidencia actual:

- demo Streamlit sin credenciales;
- integración opcional con APIs de Microsoft;
- clasificación de DNI, CUIT, remuneraciones, correos y nombres;
- flujo auditable de revisión;
- pruebas automatizadas, linting y CI;
- documentación de arquitectura y seguridad.

## Principios del portfolio

- Casos empresariales concretos antes que demostraciones aisladas.
- Modo demo reproducible con datos sintéticos.
- Seguridad, evaluación y costos documentados desde el MVP.
- Automatización con revisión humana explícita.
- Código ejecutable, tests y decisiones de arquitectura visibles.

## Ejecutar los primeros laboratorios

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest -q
uvicorn backend_lab.main:app --reload
```

La API se publica localmente en `http://localhost:8000` y su documentación interactiva en
`http://localhost:8000/docs`. Los tests del agente utilizan un modelo falso y no consumen crédito.

Para una ejecución real con OpenAI, copiar `.env.example` a `.env` y completar
`OPENAI_API_KEY`. Nunca versionar esa clave.

## Roadmap inmediato

1. Publicar este catálogo como `GabrielaOjcius/ai-engineering-labs`.
2. Consolidar y publicar `ai-data-governance-lab`.
3. Evolucionar `powerbi-tmdl-mcp-agent-lab`.
4. Incorporar OpenAI API en un caso acotado y evaluable.
5. Extraer los laboratorios de RAG y evaluación desde proyectos existentes.

## Estructura de trabajo local

```text
#IA-LAB-GabyData/
├── 00-ai-engineering-labs/          # este catálogo
├── Governance_Explorer_MVP/         # futuro ai-data-governance-lab
├── 07-powerbi-tmdl-mcp-agent-lab/   # laboratorio TMDL/MCP
└── documentation/                   # plan maestro y roadmap
```

## Uso de OpenAI API

El crédito disponible se reservará para componentes donde aporte evidencia técnica medible:
clasificación de casos ambiguos, agentes con herramientas, RAG y evaluación. Las demos mantendrán
un modo offline para que puedan ser evaluadas sin compartir claves.
