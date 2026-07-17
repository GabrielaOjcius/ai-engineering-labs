# AI Engineering Labs

Catálogo técnico de **Gabriela Ojcius** para roles de AI Engineer, Backend Python y
Microsoft Data & AI.

Este repositorio organiza la narrativa del portfolio. Las implementaciones viven en repositorios
independientes para que cada proyecto tenga dependencias, CI, documentación, versiones y
despliegue propios.

## Propuesta de valor

Diseño soluciones de datos, analítica e inteligencia artificial integrando Python, FastAPI,
agentes, RAG, evaluación, Azure, Microsoft Fabric, Power BI y prácticas de gobierno.

## Proyectos

| # | Proyecto | Estado local | Evidencia principal | Repositorio previsto |
|---:|---|---|---|---|
| 01 | [Agentic AI Patterns](https://github.com/GabrielaOjcius/agentic-ai-patterns) | Publicado | Planner–executor, tools, memoria, HITL, MCP y loop acotado | `agentic-ai-patterns` |
| 02 | FastAPI AI Backend | MVP | Contratos HTTP, inyección, OpenAPI, probes y tests | `fastapi-ai-backend` |
| 03 | RAG & Vector Search | Prototipo | Retrieval reproducible, RRF, citas y evolución a pgvector | `rag-vector-search` |
| 04 | LLM Evaluation & Observability | MVP | Métricas, quality gates, tokens, costo, JSONL y reportes | `llm-evaluation-observability` |
| 05 | Azure AI Production Blueprint | MVP | Azure OpenAI, Container Apps, managed identity, RBAC y Bicep | `azure-ai-production-blueprint` |
| 06 | Fabric Governance Explorer | MVP | Clasificación sensible, calidad y aprobación humana | `fabric-governance-explorer` |
| 07 | [Power BI TMDL & MCP Agent](https://github.com/GabrielaOjcius/pbi_tmdl_ai_agent_project) | Publicado; nombre remoto pendiente | Parser TMDL, servidor MCP y skills de auditoría | `powerbi-tmdl-mcp-agent` |
| 08 | [AI-Assisted Delivery Toolkit](https://github.com/GabrielaOjcius/ai-assisted-delivery-toolkit) | Publicado | SemVer, changelog, ADRs, CI y trazabilidad de decisiones | `ai-assisted-delivery-toolkit` |

Los proyectos sin enlace continúan sólo en local. No se crean repositorios remotos vacíos ni
enlaces que devuelvan 404.

## Arquitectura del portfolio

```text
Perfil GitHub GabrielaOjcius/GabrielaOjcius
                    │
                    ▼
          ai-engineering-labs
          catálogo + projects.json
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
 repos de código  demos     guías docentes
        │
        ▼
 portfolio-web (Next.js + MDX)
```

`data/projects.json` es la fuente estructurada para ordenar tarjetas, categorías y estados. Los
README de cada repositorio son la fuente técnica; la futura web aporta la narrativa de caso de
estudio sin copiar el código.

## Validar el catálogo

```powershell
python scripts/validate_catalog.py --check-local
```

Sin `--check-local`, la validación sólo revisa el contrato JSON y se ejecuta en GitHub Actions.

## Criterio de publicación

Un proyecto se publica cuando cuenta como mínimo con:

- problema y alcance claros;
- demo local reproducible;
- pruebas automatizadas y linting;
- README, arquitectura y limitaciones;
- `.env.example` sin secretos cuando corresponda;
- licencia y CI;
- evidencia de seguridad, costos o evaluación según el riesgo.

La lista completa está en [docs/project-readiness-checklist.md](docs/project-readiness-checklist.md).

## Uso de APIs pagas

Las demos conservan un modo offline. El crédito de OpenAI se reserva para experimentos acotados
y medibles: agentes con herramientas, embeddings, clasificación ambigua y comparación de
modelos. Ninguna clave se versiona.
