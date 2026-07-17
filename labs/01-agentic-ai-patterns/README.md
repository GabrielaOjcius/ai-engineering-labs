# 01 · Agentic AI Patterns

MVP de un agente con herramientas construido como un loop explícito, acotado y testeable.

## Qué demuestra

- Separación entre modelo, orquestador y herramientas.
- Function calling mediante OpenAI Responses API.
- Lista explícita de herramientas permitidas.
- Límite de pasos para evitar loops infinitos y costos inesperados.
- Conversión de errores de herramientas en evidencia visible para el modelo.
- Traza final de herramientas utilizadas.
- Tests offline con un modelo falso, sin consumir crédito.

## Ejecución con OpenAI

Copiar `.env.example` a `.env`, configurar `OPENAI_API_KEY` solo localmente e instanciar
`OpenAIResponsesModel`. El modelo predeterminado es configurable mediante `OPENAI_MODEL`.

El adaptador usa Responses API; el loop de dominio no depende del proveedor. Esto permite agregar
Azure OpenAI u Ollama sin reescribir la lógica de seguridad.

## Próximos incrementos

- Incorporar la búsqueda híbrida del laboratorio 03 como herramienta real.
- Agregar persistencia de estado y aprobaciones human-in-the-loop.
- Registrar tokens, latencia y costo estimado por ejecución.
- Comparar un loop propio con LangGraph.
