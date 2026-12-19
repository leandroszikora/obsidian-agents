# Roadmap — `obsidian-agents`

Planificación incremental para construir un backend local de proyectos sobre **Obsidian** pensado para trabajo individual con múltiples agentes de IA (**Antigravity**, **Claude**, **OpenAI/Codex**, **Gemini**, etc.).

---

## Fase 1 — Configuración del Repositorio Público y Propósito *(Actual)*

**Objetivo**: Dejar lista la base pública del repositorio para trabajar en modo multi-agente y formalizar el propósito del proyecto.

- [x] Clonar y conectar el repositorio `leandroszikora/obsidian-agents`.
- [x] Configurar la base multi-agente compartida (`AGENTS.md` + `CLAUDE.md`).
- [x] Preparar el layout común con symlinks para skills (`.agents/skills` y `.claude/skills` -> `skills/`).
- [x] Definir la separación entre repositorio público (producto curado) y vault local de Obsidian (ideas, notas de trabajo y dogfooding).
- [x] Registrar el propósito del proyecto en `README.md` y el plan en `docs/ROADMAP.md`.

---

## Fase 2 — Relevamiento, Template Genérico y Vault de Prueba (Dogfooding)

**Objetivo**: Definir la estructura genérica del backend en Obsidian y validarla creando el primer vault local para gestionar este mismo proyecto.

- [ ] Relevar el repositorio/estructura de referencia existente y las capacidades del plugin de Obsidian (Markdown, Bases, CLI, templates).
- [ ] Definir el **template genérico de proyecto** en `templates/` (carpetas, tipos de nota, frontmatter estándar).
- [ ] Diseñar las vistas base con **Obsidian Bases** (estado del proyecto, tareas/milestones, ideas, decisiones, sesiones de agentes).
- [ ] Definir el modelo de **memoria y estado persistente** para agentes (lectura al arrancar, escritura al cerrar, handoff entre agentes).
- [ ] Crear el vault local de prueba para gestionar `obsidian-agents` (dogfooding) y volcar ahí las ideas y seguimiento operativo.

---

## Fase 3 — Skills Core Multi-Agente

**Objetivo**: Implementar y/o integrar las skills fundamentales bajo el estándar común `skills/<nombre>/SKILL.md` (compatibles con Antigravity, Claude y otros agentes).

- [ ] Crear la skill **Project Scaffolder**: a partir del propósito y contexto de una persona, genera una estructura particular de vault basada en el template genérico.
- [ ] Crear la skill **Project State & Memory Sync**: lectura rápida de contexto al iniciar una sesión y persistencia estructurada de avances, decisiones y handoffs.
- [ ] Crear/integrar soporte de **Obsidian Bases** para crear y mantener vistas `.base` y propiedades consistentes.
- [ ] Verificar compatibilidad real en Antigravity y Claude.

---

## Fase 4 — Subagentes de Higiene y Mantenimiento del Vault

**Objetivo**: Automatizar el cuidado continuo del vault para que siga limpio y útil con el uso diario de múltiples agentes.

- [ ] Diseñar el subagente **Vault Hygiene**: auditoría de frontmatter, propiedades requeridas por Bases, links rotos y notas huérfanas.
- [ ] Diseñar el subagente **Memory Gardener / State Compactor**: resumir logs extensos, archivar tareas cerradas y mantener liviano el contexto de arranque.
- [ ] Definir rutinas de ejecución (manuales, al cierre de hitos o programadas).

---

## Fase 5 — Validación End-to-End y Publicación Comunitaria

**Objetivo**: Probar el flujo completo en proyectos reales y facilitar su adopción por parte de la comunidad.

- [ ] Probar un flujo real multi-agente (Antigravity + Claude compartiendo estado en el vault local).
- [ ] Pulir documentación, ejemplos y guía de inicio rápido para la comunidad.
- [ ] Empaquetar como plugin/bundle fácil de instalar en cualquier entorno local.
