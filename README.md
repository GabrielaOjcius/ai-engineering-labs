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
| 01 | Agentic AI Patterns | Planned | ReAct, herramientas, estado y human-in-the-loop |
| 02 | FastAPI AI Backend | Planned | API Python, persistencia, testing y Docker |
| 03 | RAG & Vector Search | Planned | Ingesta, retrieval híbrido, citas y evaluación |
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
