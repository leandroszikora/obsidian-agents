# AGENTS.md — Guía Multi-Agente (`obsidian-agents`)

Este archivo es la **fuente única de verdad** de instrucciones para todos los agentes que colaboran en este repositorio (**Antigravity**, **Claude** y otros agentes compatibles). `CLAUDE.md` referencia directamente este archivo para evitar duplicación y desincronización.

---

## Propósito del Proyecto

**`obsidian-agents`** es un proyecto **público y open-source** que formaliza el uso de **Obsidian** como backend local y gestor de proyectos para personas que trabajan en sus propios proyectos o negocios con sus cuentas y agentes de IA (OpenAI, Anthropic, Gemini, etc.):

1. **Para el humano**: visibilidad rápida y estructurada del estado de cada proyecto (incluyendo vistas con **Obsidian Bases**), 100% local y privado.
2. **Para los agentes**: espacio persistente y compartido de memoria, decisiones, contexto y estado del proyecto, portable entre distintos agentes y proveedores.

---

## Separación Público vs. Privado (Dogfooding)

Este repositorio es **público**. Por lo tanto:

- **En este repositorio**: solo vive el producto curado y reutilizable para la comunidad (`README.md`, `docs/ROADMAP.md`, `skills/`, `agents/`, `templates/`).
- **En el vault local de Obsidian**: viven las ideas sueltas, notas de trabajo, logs de sesiones y el seguimiento operativo del proyecto (usando este mismo proyecto como caso de prueba real del backend).
- **Regla**: nunca commitear notas personales, rutas privadas con datos sensibles ni lluvias de ideas sin curar en este repositorio.

---

## Estructura del Repositorio

```text
obsidian-agents/
├── AGENTS.md              # Instrucciones compartidas (fuente única de verdad)
├── CLAUDE.md              # Punto de entrada para Claude (importa AGENTS.md)
├── README.md              # Visión general y propósito del proyecto
├── docs/
│   └── ROADMAP.md         # Planificación pública por fases
├── skills/                # Skills reutilizables (estándar Agent Skills: <nombre>/SKILL.md)
├── agents/                # Definiciones de subagentes (higiene del vault, mantenimiento, etc.)
├── templates/             # Estructura genérica de vault, notas y Obsidian Bases
├── .agents/
│   └── skills -> ../skills   # Descubrimiento automático para Antigravity
└── .claude/
    └── skills -> ../skills   # Descubrimiento automático para Claude
```

---

## Reglas de Compatibilidad Multi-Agente (Antigravity + Claude + otros)

1. **Estándar común de Skills**:
   - Toda skill vive en `skills/<nombre>/SKILL.md` siguiendo el formato estándar de frontmatter YAML (`name`, `description`) + instrucciones en Markdown.
   - Evitar acoplar una skill a herramientas exclusivas de un solo agente o proveedor; cuando una herramienta difiera entre Antigravity y Claude, documentar el comportamiento esperado o el fallback.
   - Nunca duplicar skills en `.agents/skills/` y `.claude/skills/`; ambos directorios apuntan por symlink a `skills/`.
2. **Fuente única de verdad**:
   - Cualquier cambio en reglas del proyecto se edita en `AGENTS.md`.
   - El estado público del plan vive en `docs/ROADMAP.md`.
3. **Subagentes**:
   - Las definiciones de subagentes (por ejemplo, higiene del vault y validación de Bases) se documentan en `agents/` de forma agnóstica al runtime, con adaptadores mínimos si algún agente requiere formato específico.

---

## Convenciones de Trabajo

- **Idioma**: documentación del proyecto en español (manteniendo términos técnicos estándar como *vault*, *skill*, *subagent*, *frontmatter*, *Bases*).
- **Commits**: mensajes claros y descriptivos en formato Conventional Commits (`feat:`, `docs:`, `chore:`, `fix:`).
- **Alcance por fase**: respetar el alcance definido en `docs/ROADMAP.md`. Las ideas emergentes o exploratorias se registran en el vault local de Obsidian antes de pasarlas al roadmap público.
