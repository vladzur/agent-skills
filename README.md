# agent-skills

Colección personal de *skills* para agentes de IA. Cada skill empaqueta instrucciones, material de referencia y scripts para que el agente resuelva un tipo de tarea de forma consistente.

Las skills siguen el formato `SKILL.md` y funcionan en:

- [Claude Code](https://code.claude.com/docs/en/skills)
- [DeepSeek Harness (DSH)](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md)

## Skills disponibles

| Skill | Descripción |
|---|---|
| [pr-review](pr-review/SKILL.md) | Revisa un pull request verificando que cumpla su documentación (ticket, descripción, README, CLAUDE.md, ADRs) y la calidad del código según Clean Code y SOLID. Redacta los comentarios con Conventional Comments, muestra un borrador y, tras confirmación, los publica como review inline en GitHub. |

## Estructura

Cada skill vive en su propio directorio:

```text
<nombre-skill>/
├── SKILL.md          # Obligatorio: frontmatter (name, description) + instrucciones
├── references/       # Opcional: documentación que el agente lee bajo demanda
└── scripts/          # Opcional: scripts que el agente ejecuta
```

El archivo `SKILL.md` empieza con un frontmatter YAML:

```markdown
---
name: nombre-skill
description: Qué hace la skill y cuándo debe usarse (frases de activación incluidas).
---

# Instrucciones
...
```

- `name`: en minúsculas y con guiones (*kebab-case*), igual al nombre del directorio.
- `description`: es lo único que el agente ve antes de cargar la skill y lo que usa para decidir cuándo activarla. Conviene que sea específica e incluya ejemplos de cómo lo pediría el usuario. DSH la recorta a 500 caracteres por defecto en su catálogo.

## Instalación

Clona el repositorio:

```bash
git clone https://github.com/vladzur/agent-skills.git
cd agent-skills
```

Se recomienda instalar con **enlaces simbólicos**, para que los cambios del repositorio se reflejen de inmediato en todos los agentes.

### Claude Code

Claude Code carga las skills personales desde `~/.claude/skills/` y las de proyecto desde `<proyecto>/.claude/skills/`.

```bash
mkdir -p ~/.claude/skills
ln -s "$PWD/pr-review" ~/.claude/skills/pr-review
```

### DeepSeek Harness (DSH)

DSH busca skills en estos directorios, de mayor a menor prioridad. Si dos skills tienen el mismo nombre, gana la del directorio de mayor prioridad:

| Prioridad | Alcance | Directorio |
|---|---|---|
| 1 | Proyecto | `<proyecto>/.dsh/skills/` |
| 2 | Proyecto | `<proyecto>/.agents/skills/` |
| 3 | Personalizado | Rutas de `customSkillDirs` en la configuración |
| 4 | Usuario | `~/.dsh/skills/` (o `$DSH_HOME/skills/`) |
| 5 | Usuario | `~/.agents/skills/` (o `$DSH_AGENTS_HOME/skills/`) |

`<proyecto>` es el ancestro más cercano que contiene `.git`. La búsqueda no es recursiva: cada skill debe estar directamente en uno de esos directorios.

Para instalarla a nivel de usuario:

```bash
mkdir -p ~/.agents/skills
ln -s "$PWD/pr-review" ~/.agents/skills/pr-review
```

Otra opción es apuntar DSH directamente a este repositorio agregando su ruta a `customSkillDirs`. Así no hace falta enlazar cada skill nueva.

DSH vigila estos directorios, así que detecta las skills nuevas y los cambios sin reiniciar. Si una skill nueva no aparece, reinicia la sesión.

## Uso

En ambos agentes, el modelo solo ve el `name` y la `description` de cada skill y carga el contenido completo cuando la petición coincide con la descripción. Por ejemplo, para `pr-review` basta con pedir "revisa el PR 123".

También se puede invocar una skill de forma explícita:

- **Claude Code**: `/<nombre-skill>`, por ejemplo `/pr-review 123`.
- **DSH**: desde el catálogo de skills de la sesión (`/<nombre-skill>`).

Para controlar quién puede activar la skill, ambos agentes reconocen dos claves opcionales en el frontmatter:

| Clave | Efecto | Si se omite |
|---|---|---|
| `disable-model-invocation: true` | El modelo no la activa por su cuenta; solo el usuario puede invocarla. | El modelo puede activarla. |
| `user-invocable: false` | No aparece como comando para el usuario; solo el modelo puede activarla. | El usuario puede invocarla. |

## Requisitos

Algunas skills dependen de herramientas externas:

| Skill | Requisitos |
|---|---|
| pr-review | [GitHub CLI](https://cli.github.com/) (`gh`) autenticado, `git` y Python 3 |

## Agregar una nueva skill

1. Crea un directorio con el nombre de la skill (en minúsculas y con guiones).
2. Escribe su `SKILL.md` con el frontmatter y las instrucciones.
3. Mueve el material extenso a `references/` y la lógica determinista a `scripts/`, para mantener `SKILL.md` breve.
4. Referencia los scripts y archivos con rutas relativas al directorio de la skill (`scripts/mi_script.py`), no con rutas de un agente concreto como `~/.claude/skills/...`, para que funcione en Claude Code y en DSH.
5. Agrégala a la tabla de [Skills disponibles](#skills-disponibles) y, si aplica, a la de [Requisitos](#requisitos).
6. Haz commit siguiendo [Conventional Commits](https://www.conventionalcommits.org/), por ejemplo `feat(pr-review): ...`.

## Seguridad

Una skill puede incluir scripts que el agente ejecuta con los permisos de tu usuario. Antes de instalar skills de terceros, lee su `SKILL.md` y sus scripts.
