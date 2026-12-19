# obsidian-agents

**Obsidian como backend local y gestor de proyectos para trabajo individual con múltiples agentes de IA.**

## ¿Por qué existe este proyecto?

Si trabajás en equipo, ya existen herramientas como **Linear** o **Jira**.
Pero si sos una persona con tus propios proyectos, ideas o un negocio que estás construyendo por tu cuenta —usando tus propias cuentas y agentes de IA (**Antigravity**, **Claude**, **OpenAI/Codex**, **Gemini**, etc.)— necesitás un **backend local, privado y persistente** que sea tuyo.

**`obsidian-agents`** formaliza el uso de **Obsidian** como ese backend con dos consumidores de primera clase:

1. **Para vos (Project Management local)**
   - Ver rápidamente el estado de cada proyecto, sus prioridades, decisiones y próximos pasos desde tu herramienta de todos los días.
   - Usar **Obsidian Bases** para tener vistas dinámicas y tableros sin depender de plataformas externas.

2. **Para tus agentes de IA (Memoria y Estado Compartido)**
   - Un espacio persistente en Markdown local donde distintos agentes (sin quedar atado a un solo proveedor) puedan leer contexto y guardar memoria, avances y handoffs de forma consistente.

## Pilares del Proyecto

- **Template genérico + Skill generadora**: a partir de una estructura base reutilizable, una skill adapta y genera la estructura de vault particular para el propósito y tipo de proyecto que quieras encarar.
- **Skills compatibles entre agentes**: formato estándar `skills/<nombre>/SKILL.md`, listo para **Antigravity** y **Claude** (y adaptable a cualquier agente que soporte Agent Skills).
- **Subagentes de higiene y mantenimiento**: mantenimiento continuo del vault (consistencia de frontmatter, integridad de **Obsidian Bases**, detección de notas huérfanas y compactación de memoria).
- **Dogfooding real**: este mismo proyecto se gestiona usando un vault local de Obsidian como caso de prueba vivo, manteniendo en este repositorio público solo el producto curado (skills, subagentes, templates y documentación).

## Documentación

- [AGENTS.md](./AGENTS.md) — Convenciones y reglas multi-agente (fuente única de verdad; importado por [CLAUDE.md](./CLAUDE.md)).
- [docs/ROADMAP.md](./docs/ROADMAP.md) — Planificación por fases.

## Estado Actual

- **Fase 1 (Configuración del repositorio público y propósito)**: completada.
- Próximo paso: relevar estructura base y arrancar el vault local de prueba (**Fase 2** en [docs/ROADMAP.md](./docs/ROADMAP.md)).
