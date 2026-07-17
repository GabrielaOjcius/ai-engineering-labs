# Estrategia de repositorios

## Decisión

`ai-engineering-labs` es un catálogo. Cada implementación es un repositorio hermano e
independiente. Los números de la serie viven en `data/projects.json`, no en carpetas ni URLs.

## Razones

- cada proyecto tiene dependencias, CI, issues, versiones y despliegue propios;
- los reclutadores pueden evaluar y fijar proyectos individuales;
- la web puede ordenar y filtrar proyectos sin renombrar repositorios;
- se evitan repositorios Git anidados y submódulos accidentales;
- los materiales docentes pueden apuntar a releases estables sin copiar código.

## Fuentes de verdad

| Contenido | Fuente |
|---|---|
| Orden, estado, categoría y enlaces | `data/projects.json` |
| Implementación y operación | README y docs del proyecto |
| Narrativa de caso de estudio | `portfolio-web` |
| Objetivos, ejercicios y rúbricas | `teaching-applied-ai` |

Los campos `repository_url` y `demo_url` permanecen en `null` hasta que el recurso exista.
