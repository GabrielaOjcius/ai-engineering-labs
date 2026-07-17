# 02 · FastAPI AI Backend

Backend Python que entrega las capacidades de los laboratorios mediante contratos HTTP validados.

## Endpoints actuales

- `GET /health`: estado del servicio.
- `POST /v1/search`: búsqueda híbrida con resultados citables.
- `GET /docs`: documentación OpenAPI generada por FastAPI.

## Ejecución

Desde la raíz del repositorio:

```powershell
uvicorn backend_lab.main:app --reload
```

Ejemplo:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/v1/search `
  -ContentType 'application/json' `
  -Body '{"query":"hybrid retrieval","limit":3}'
```

## Próximos incrementos

- Endpoint del agente síncrono y streaming.
- Configuración con `pydantic-settings`.
- Persistencia PostgreSQL y migraciones Alembic.
- Autenticación, rate limiting, telemetría y Docker.
