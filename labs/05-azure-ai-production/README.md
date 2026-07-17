# 05 · Azure AI Production

MVP local de una API de inferencia preparada para Azure OpenAI y Azure Container Apps. El
laboratorio demuestra límites operativos, configuración segura y una ruta de infraestructura
como código sin crear ni modificar recursos en Azure.

## Qué demuestra

- configuración tipada con validación temprana mediante `pydantic-settings`;
- proveedor local determinístico para demos y pruebas sin costo;
- adaptador Azure OpenAI para el endpoint estable `/openai/v1/` y Responses API;
- autenticación por API key para desarrollo o Microsoft Entra ID para producción;
- probes separados de liveness y readiness, más IDs de correlación HTTP;
- contenedor no-root, Docker Compose local y plantilla Bicep sin secretos;
- identidad administrada con el rol mínimo `Cognitive Services OpenAI User`.

## Arquitectura

```text
Cliente HTTP
    │
    ▼
FastAPI ── /health/live
    ├───── /health/ready ── estado del proveedor (sin llamada facturable)
    └───── /v1/generate
              │
              ├── local ───────── respuesta determinística
              └── azure_openai ── OpenAI SDK → Azure OpenAI v1

Azure futuro: Container App → Managed Identity/RBAC → Azure OpenAI
                         └──────→ Log Analytics
```

La abstracción `TextProvider` evita acoplar el contrato HTTP al proveedor. El endpoint de
readiness verifica que la instancia elegida esté inicializada, pero no ejecuta inferencia: así
los probes no consumen tokens ni convierten una demora transitoria del modelo en un ciclo de
reinicios. Los errores reales del proveedor se traducen a HTTP `502` sin filtrar secretos.

## Ejecutar localmente

Desde la raíz del repositorio y con las dependencias de desarrollo instaladas:

```powershell
$env:PYTHONPATH = "src"
python -m uvicorn azure_lab.main:app --reload --port 8005
```

La configuración predeterminada usa `AI_PROVIDER=local`; no requiere cuenta ni crédito. Abrí
`http://localhost:8005/docs` o probá:

```powershell
Invoke-RestMethod http://localhost:8005/health/live
Invoke-RestMethod http://localhost:8005/health/ready
Invoke-RestMethod http://localhost:8005/v1/generate `
  -Method Post -ContentType "application/json" `
  -Body '{"prompt":"Explicá qué aporta una managed identity"}'
```

Con Docker, ejecutá desde esta carpeta:

```powershell
docker compose up --build
```

La API quedará en `http://localhost:8005`. El build instala `azure-identity` para que la misma
imagen admita Entra ID cuando se ejecute en Azure.

## Configuración

Copiá `.env.example` como `.env` únicamente para desarrollo local. Nunca confirmes una clave.

| Variable | Predeterminado | Uso |
|---|---:|---|
| `AI_PROVIDER` | `local` | `local` o `azure_openai` |
| `AZURE_AUTH_MODE` | `api_key` | `api_key` o `entra_id` |
| `AZURE_OPENAI_ENDPOINT` | — | URL HTTPS del recurso, sin `/openai/v1` |
| `AZURE_OPENAI_DEPLOYMENT` | — | nombre del deployment, no el nombre genérico del modelo |
| `AZURE_OPENAI_API_KEY` | — | requerida solo en modo `api_key` |
| `AZURE_CLIENT_ID` | — | client ID de la identidad administrada asignada por el Bicep |
| `AI_REQUEST_TIMEOUT_SECONDS` | `30` | timeout del SDK |
| `AI_MAX_OUTPUT_TOKENS` | `512` | límite de salida de Responses API |
| `AI_MAX_INPUT_CHARS` | `12000` | límite defensivo previo a inferencia |
| `AI_COST_PER_MILLION_INPUT_USD` | — | precio de entrada para estimar costo por request |
| `AI_COST_PER_MILLION_OUTPUT_USD` | — | precio de salida para estimar costo por request |

## Telemetría y control de costos

Cada respuesta de `/v1/generate` incluye `usage` con los tokens reportados por el proveedor y,
si ambos precios están configurados, `estimated_cost_usd`. Los precios viven en configuración —
no en el código — porque varían por modelo y región.

Además, el servicio emite un log estructurado por request con `request_id`, proveedor,
`latency_ms`, tamaño del prompt, tokens y costo estimado. En Azure Container Apps esos logs
llegan a Log Analytics (ya declarado en el Bicep), donde se pueden consultar con KQL para
armar el tablero de costos y latencia (ver lab 04).

El proveedor `local` no reporta tokens: `usage` llega `null` y no se estima costo.

Ejemplo de desarrollo con Azure OpenAI y API key:

```powershell
$env:AI_PROVIDER = "azure_openai"
$env:AZURE_AUTH_MODE = "api_key"
$env:AZURE_OPENAI_ENDPOINT = "https://<recurso>.openai.azure.com"
$env:AZURE_OPENAI_DEPLOYMENT = "<deployment>"
$env:AZURE_OPENAI_API_KEY = "<secreto-local>"
```

La aplicación falla al iniciar si falta una variable obligatoria o si el endpoint Azure no usa
HTTPS. `SecretStr` impide que la clave aparezca en la representación de settings.

## Infraestructura preparada, no desplegada

[`infra/main.bicep`](infra/main.bicep) declara:

- Azure OpenAI con autenticación local deshabilitada;
- deployment de modelo parametrizado para no fijar una versión que pueda retirarse;
- Azure Container Apps con HTTPS, autoescalado y probes;
- identidad administrada asignada por el usuario;
- RBAC `Cognitive Services OpenAI User` sobre el recurso de IA;
- Log Analytics con retención de 30 días.

Solo se puede validar sintaxis localmente, sin iniciar sesión ni llamar a Azure:

```powershell
az bicep build --file labs/05-azure-ai-production/infra/main.bicep
```

Antes de un despliegue futuro se deben elegir `modelName` y `modelVersion` según disponibilidad,
cuota y ciclo de vida de la región; publicar una imagen inmutable; revisar costos; ejecutar
`what-if`; y obtener aprobación. Este repositorio no ejecuta `az deployment`, Terraform ni
ninguna llamada de control plane.

## Decisiones alineadas con documentación oficial

- Microsoft recomienda el endpoint unificado Azure OpenAI v1, que elimina caminos de código
  específicos de Azure; el SDK estándar recibe el deployment en `model`.
  [Cambiar entre endpoints OpenAI y Azure OpenAI](https://learn.microsoft.com/en-us/azure/developer/ai/how-to/switching-endpoints)
- Para producción se prioriza Entra ID/managed identity y RBAC; una API key queda solo como ruta
  local y nunca entra en Bicep.
  [Conexiones sin claves con Azure OpenAI](https://learn.microsoft.com/en-us/azure/developer/ai/keyless-connections)
- Container Apps admite probes HTTP independientes para startup, liveness y readiness.
  [Health probes en Azure Container Apps](https://learn.microsoft.com/en-us/azure/container-apps/health-probes)
- Las identidades administradas eliminan credenciales del código y Container Apps puede
  integrarse con Key Vault cuando una dependencia todavía requiere secretos.
  [Seguridad en Azure Container Apps](https://learn.microsoft.com/en-us/azure/container-apps/security)
- Los modelos y versiones tienen fechas de retiro; por eso el Bicep los exige como parámetros.
  [Ciclo de vida de modelos de Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule)

## Pruebas

```powershell
python -m pytest tests/test_azure_settings.py tests/test_azure_api.py
python -m ruff check src/azure_lab tests/test_azure*.py
```

Las pruebas usan proveedor local o clientes falsos: no leen una clave y no realizan tráfico de
red.
