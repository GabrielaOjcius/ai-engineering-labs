# 03 · RAG & Vector Search

Primer incremento de retrieval híbrido reutilizado a partir del trabajo realizado en
`GabrielaOjcius/llm-zoomcamp-2026-homework`.

## Qué reutiliza

El notebook `02-vector-search/answers_hw_02.ipynb` comparaba búsqueda textual y vectorial y las
combinaba mediante Reciprocal Rank Fusion (RRF). Este laboratorio lleva ese patrón desde un
notebook educativo a código modular, probado y consumible desde FastAPI.

## Implementado

- Modelo de documento con identificador y fuente citable.
- Recuperación lexical offline.
- Similaridad liviana para mantener una demo sin dependencias externas.
- Fusión de rankings con RRF.
- Endpoint `/v1/search` y tests unitarios.

La búsqueda semántica actual es deliberadamente pequeña. El siguiente adaptador reemplazará esa
implementación por embeddings de OpenAI y pgvector sin modificar el contrato `HybridSearch`.

## Próximos incrementos

- Ingesta de Markdown, PDF, CSV y Excel.
- Chunking con metadatos y hashes de contenido.
- Embeddings y almacenamiento PostgreSQL/pgvector.
- Búsqueda híbrida real, re-ranking y citas por fragmento.
- Dataset de evaluación con Precision@k, Recall@k y MRR.
