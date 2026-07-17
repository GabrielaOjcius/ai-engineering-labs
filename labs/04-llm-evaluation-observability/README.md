# 04 · LLM Evaluation & Observability

MVP local para decidir si una nueva versión de un prompt, modelo o pipeline puede avanzar sin
degradar calidad, latencia ni costo. El flujo no llama a APIs externas: usa datos sintéticos y un
candidato determinista que luego puede reemplazarse por un adaptador de OpenAI.

## Qué demuestra

- Dataset de evaluación versionable en JSON.
- Métricas deterministas y auditables, sin un LLM como juez.
- Registro de latencia, tokens y costo estimado por caso.
- Trazas JSONL para inspección y un reporte JSON agregado.
- Quality gates que fallan ante regresiones de calidad, latencia o presupuesto.
- Tests que validan las fórmulas y el contrato de observabilidad.

## Definición de métricas

Todas las comparaciones normalizan mayúsculas, acentos, puntuación y espacios. Las métricas están
en el rango `[0, 1]`.

| Métrica | Fórmula determinista | Interpretación |
|---|---|---|
| `exact_match` | Igualdad binaria del texto normalizado | Útil cuando hay una única respuesta canónica |
| `keyword_recall` | Frases requeridas presentes / frases requeridas | Verifica conceptos obligatorios |
| `groundedness` | Tokens de contenido de la respuesta presentes en contexto / tokens de contenido de la respuesta | Penaliza afirmaciones sin respaldo |
| `relevance` | Tokens de contenido esperados presentes / tokens de contenido esperados | Mide cobertura de la respuesta de referencia |

Para reducir ruido, groundedness y relevance ignoran una lista pequeña y explícita de palabras
funcionales en español e inglés. Si un caso no tiene contexto, groundedness toma el valor neutral
`1.0`. Estas métricas son proxies reproducibles: para producción conviene complementarlas con
evaluación humana, métricas específicas de la tarea y, si corresponde, un LLM judge calibrado.

## Ejecutar la demo

Desde la raíz del repositorio, con el entorno instalado en modo editable:

```powershell
$env:PYTHONPATH = "src"
python -m evaluation_lab.demo `
  --dataset labs/04-llm-evaluation-observability/sample_cases.json `
  --trace artifacts/evaluation-traces.jsonl `
  --report artifacts/evaluation-report.json
```

La salida devuelve código `0` si todos los casos cumplen los umbrales y `1` si existe una
regresión. Eso permite usar el mismo runner como quality gate en CI.

## Contrato de una evaluación

```python
from evaluation_lab import EvaluationCase, ModelResponse, TokenUsage

case = EvaluationCase(
    id="policy-owner",
    prompt="¿Quién aprueba el cambio?",
    expected_answer="El Data Steward aprueba el cambio.",
    context=("El Data Steward debe aprobar los cambios.",),
    required_keywords=("Data Steward",),
)

response = ModelResponse(
    text="El Data Steward aprueba el cambio.",
    usage=TokenUsage(input_tokens=120, output_tokens=9),
    model="candidate-v2",
)
```

`RegressionThresholds` configura mínimos para las métricas y máximos para latencia y costo. Las
tarifas del demo son deliberadamente ilustrativas; al conectar un modelo real deben inyectarse
desde configuración y revisarse contra el precio vigente del proveedor.

## Arquitectura

```text
sample_cases.json
       │
       ▼
EvaluationRunner ──► candidate callable ──► ModelResponse + usage
       │
       ▼
Evaluator ──► deterministic metrics ──► regression thresholds
       │
       ├──► JSONL trace (one event per case)
       └──► JSON report (summary + detailed results)
```

## Próximos incrementos

- Adaptador de OpenAI Responses API con captura de usage real.
- Golden dataset más amplio, etiquetado por dominio y nivel de riesgo.
- Métricas de retrieval (`Recall@k`, `MRR`) para el laboratorio RAG.
- Comparación candidate-vs-baseline y análisis por segmento/tag.
- Exportación OpenTelemetry y dashboard de tendencias.
- Revisión humana de casos críticos y calibración de LLM-as-a-judge.
