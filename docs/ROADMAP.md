# Roadmap — `obsidian-agents`

Planificación incremental para construir un backend local de proyectos sobre **Obsidian** pensado para trabajo individual con múltiples agentes de IA (**Antigravity**, **Claude**, **OpenAI/Codex**, **Gemini**, etc.).

---

## Fase 1 — Configuración del Repositorio Público y Propósito *(Completada)*

**Objetivo**: Dejar lista la base pública del repositorio para trabajar en modo multi-agente y formalizar el propósito del proyecto.

- [x] Clonar y conectar el repositorio `leandroszikora/obsidian-agents`.
- [x] Configurar la base multi-agente compartida (`AGENTS.md` + `CLAUDE.md`).
- [x] Preparar el layout común con symlinks para skills (`.agents/skills` y `.claude/skills` -> `skills/`).
- [x] Definir la separación entre repositorio público (producto curado) y vault local de Obsidian (ideas, notas de trabajo y dogfooding).
- [x] Registrar el propósito del proyecto en `README.md` y el plan en `docs/ROADMAP.md`.

---

## Fase 2 — Template Genérico, Modelo de Planificación (OpenSpec) y Vault de Prueba *(Siguiente)*

**Objetivo**: Formalizar el núcleo genérico del vault (extraído de vaults reales en producción) y validarlo creando el primer vault local para gestionar este mismo proyecto.

- [ ] Formalizar en `templates/` el **núcleo genérico del vault**:
  - `00-Inbox/` (captura rápida y handoffs entre sesiones).
  - **Propósito y Objetivos** (norte del proyecto y criterios de éxito).
  - **Estado** (tablero/roadmap vivo alimentado por Obsidian Bases).
  - **Decisiones** (`AAAA-MM-DD Título.md`, el *por qué* de cada decisión).
  - **Conceptos** (glosario y modelos mentales del dominio para dar contexto compartido al humano y a los agentes).
  - **Planificación y Specs locales** (flujo inspirado en **OpenSpec**: *Explore → Propose → Review → Apply → Verify → Archive*, con `proposal`, `specs` vivas/delta, `design` y `tasks` 100% locales en Markdown + frontmatter).
  - `99-Meta/` (`Convenciones del vault.md`, `MOC`, `Plantillas/` y `Bases/` incluyendo `Higiene.base`).
- [ ] Definir el contrato de datos (frontmatter YAML, vocabulario controlado en `kebab-case`, fechas `AAAA-MM-DD`, wikilinks entre comillas, notas vivas vs. snapshots).
- [ ] Crear el **vault local de prueba** para gestionar `obsidian-agents` (dogfooding) y volcar ahí las ideas, conceptos y seguimiento operativo.

---

## Fase 3 — Skills Core Multi-Agente

**Objetivo**: Implementar las skills fundamentales bajo el estándar común `skills/<nombre>/SKILL.md` (compatibles con Antigravity, Claude y otros agentes).

- [ ] **Skill Scaffolder (`init-vault`) en dos etapas**:
  1. **Descubrimiento iterativo (*back-and-forth*)**: conversar con la persona para capturar y refinar el **propósito** y los **objetivos** concretos del proyecto hasta confirmarlos.
  2. **Generación del vault**: a partir del propósito confirmado y del núcleo genérico (`templates/`), instanciar la estructura particular (carpetas de dominio, sección de **Conceptos** inicial, **Estado**, **Decisiones**, **Planificación/Specs**, Bases y plantillas).
- [ ] **Skill de Planificación local (estilo OpenSpec)**: gestionar el ciclo de cambios (`propose`, `apply`, `verify`, `archive`) dentro del vault de Obsidian, sincronizado con las vistas de Bases.
- [ ] **Skill de Estado y Memoria (`project-sync`)**: lectura rápida de contexto al iniciar sesión y persistencia estructurada de avances, decisiones y handoffs entre agentes.
- [ ] Verificar compatibilidad real en Antigravity y Claude.

---

## Fase 4 — Subagentes de Higiene y Mantenimiento del Vault

**Objetivo**: Automatizar el cuidado continuo del vault para que siga limpio y útil con el uso diario de múltiples agentes.

- [ ] **Subagente / Skill `mantener-vault` (Vault Hygiene)** agnóstico de agente: auditar wikilinks rotos, frontmatter, estados en prosa, fechas inválidas, rutas en backticks, notas huérfanas, frescura de estado e inbox viejo (reporta y pregunta antes de editar), complementando a `Higiene.base`.
- [ ] **Subagente `memory-gardener` (State Compactor)**: resumir logs extensos, archivar cambios/ítems cerrados y mantener liviano el contexto de arranque.
- [ ] Definir rutinas de ejecución (manuales, al cierre de hitos o programadas).

---

## Fase 5 — Validación End-to-End y Publicación Comunitaria

**Objetivo**: Probar el flujo completo en proyectos reales y facilitar su adopción por parte de la comunidad.

- [ ] Probar un flujo real multi-agente (Antigravity + Claude compartiendo el mismo vault local).
- [ ] Pulir documentación, ejemplos y guía de inicio rápido para la comunidad.
- [ ] Empaquetar como plugin/bundle fácil de instalar en cualquier entorno local.
