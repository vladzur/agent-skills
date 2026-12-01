---
name: pr-review
description: Revisa un pull request de cualquier repositorio verificando que cumpla lo descrito en su documentación (ticket, descripción del PR, README, ARCHITECTURE, CONTEXT, CLAUDE.md, ADRs, convenciones del proyecto) y que el código sea de calidad según Clean Code y SOLID; redacta los comentarios con Conventional Comments, los muestra como borrador y, tras confirmación, los publica como review inline en GitHub. Úsala siempre que el usuario pida revisar, auditar o comentar un PR o pull request ("revisa el PR 123", "haz code review de esta rama", "deja comentarios en el PR", "review this PR", un link a github.com/.../pull/N), aunque no mencione Clean Code, SOLID ni Conventional Comments.
---

# Revisión de PRs: documentación + Clean Code/SOLID + Conventional Comments

El objetivo es una revisión que un autor agradezca: pocos comentarios, verificados, accionables y con la severidad clara. Un review con 40 nitpicks o con falsos positivos hace más daño que uno con 5 hallazgos sólidos, porque el autor deja de leerlos.

La revisión tiene dos ejes:

1. **Conformidad**: ¿el PR hace lo que dicen el ticket y la descripción, y respeta lo que la documentación del proyecto establece?
2. **Calidad**: ¿el código es legible, cohesivo y fácil de cambiar (Clean Code y SOLID)? Los bugs de corrección y los problemas de seguridad evidentes también se reportan, aunque no sean el foco.

## 1. Identificar el PR

Acepta cualquiera de estas entradas: número (`123`), URL (`https://github.com/owner/repo/pull/123`), rama, o nada (el PR de la rama actual).

```bash
gh pr view <ref> --json number,title,body,url,author,baseRefName,headRefName,headRefOid,files,commits,labels
gh repo view --json nameWithOwner -q .nameWithOwner   # si la entrada no trae owner/repo
```

Si no hay PR (solo cambios locales), revisa `git diff <base>...HEAD` y entrega el informe en el chat sin publicar nada.

## 2. Reunir el contexto

### El cambio

```bash
gh pr diff <n>
git fetch origin pull/<n>/head          # trae el código del PR sin tocar el working tree
git show FETCH_HEAD:<ruta>              # lee un archivo completo en su versión del PR
```

No hagas `gh pr checkout` ni cambies de rama: el usuario puede tener trabajo sin commitear. Si el repositorio no está clonado localmente, lee archivos con `gh api repos/<owner>/<repo>/contents/<ruta>?ref=<headRefOid> -H "Accept: application/vnd.github.raw"`.

El diff solo muestra las líneas tocadas. Para juzgar diseño (responsabilidades, acoplamiento, duplicación) lee el archivo completo y, cuando haga falta, quién lo llama.

### La documentación que define "qué debe cumplir"

Busca en este orden y lee solo lo relevante para los archivos cambiados:

| Fuente | Qué extraer |
|---|---|
| Descripción del PR y template (`pull_request_template.md`, `.github/`) | Alcance declarado, escenarios de QA, deployment notes. ¿Está el template completo? |
| Ticket enlazado (clave tipo `ABC-123` en título, rama o descripción) | Criterios de aceptación. Si hay una herramienta de Jira/Atlassian disponible, léelo; si no, trabaja con lo que diga el PR y anota en el resumen que el ticket no se pudo consultar. |
| `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md` | Reglas explícitas del equipo (idioma, estilo, testing, commits). |
| `README.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/`, ADRs | Capas, patrones, reglas de dominio, convenciones de nombres. |
| Configuración de lint/format/tests (`.eslintrc*`, `phpcs.xml`, `tsconfig.json`, `jest.config.*`, `sonar-project.properties`) | Qué ya está automatizado: no comentes lo que un linter detectaría. |
| Documentación cercana a los archivos cambiados (`README` del módulo, docblocks, specs existentes) | Contratos y comportamiento esperado. |

Con esto arma una lista corta de **requisitos verificables** (p. ej. "el endpoint debe devolver 404 si el asunto no existe", "los servicios no acceden a la BD directamente, usan repositorios"). Esa lista es la base del eje de conformidad.

## 3. Revisar

### Eje 1: conformidad con la documentación

Para cada requisito, decide: cumplido, parcial, no cumplido o no verificable. Busca también:

- Funcionalidad que el ticket pide y el PR no implementa, o cambios que el PR hace y nadie pidió (alcance inflado).
- Violaciones a convenciones documentadas del proyecto (capas, nombres, estructura de carpetas, manejo de errores, idioma de comentarios).
- Documentación que el cambio deja desactualizada (README, docs de API, variables de entorno, migraciones sin deployment notes).
- Tests: ¿cubren los escenarios del ticket y los casos borde? ¿El proyecto exige tests para este tipo de cambio?

### Eje 2: calidad (Clean Code y SOLID)

Lee `references/clean-code-solid.md` para el checklist con señales concretas. Lo esencial:

- Aplica los principios con criterio y en proporción al código existente. SOLID no es una lista de patrones a imponer: pedir una interfaz, un factory o un strategy para un caso que hoy tiene una sola implementación suele ser sobreingeniería. Señala el problema concreto (qué cambio futuro se vuelve difícil, qué se duplica, qué es difícil de testear), no el nombre del principio.
- Respeta el estilo del repositorio. Si todo el proyecto usa un patrón, no lo cuestiones en un PR que solo lo sigue; como mucho, un `thought` en el resumen.
- Revisa solo lo que el PR introduce o modifica. Los problemas preexistentes en código no tocado no son responsabilidad del autor; menciónalos solo si el PR los agrava o si son graves, marcándolos como tales.

### Verificar antes de comentar

Cada hallazgo debe sobrevivir a esta pregunta: "¿lo confirmé leyendo el código, o lo supongo por el diff?". Antes de escribirlo, lee el contexto (archivo completo, llamadores, tests). Descarta lo que no puedas sostener con una línea concreta. Si tienes una duda genuina, usa `question`, no `issue`.

### PRs grandes

Si el PR toca muchos archivos (más de ~30) o varios módulos independientes, puedes repartir la revisión por módulo entre subagentes, entregándoles la lista de requisitos y el checklist. Consolida tú el resultado: deduplica, unifica el tono y aplica el filtro de verificación.

## 4. Redactar los comentarios

Lee `references/conventional-comments.md` para el formato, las etiquetas y ejemplos. Reglas clave:

- Formato: `<label> [decorations]: <subject>` y, si aporta, una línea o dos de discusión con la propuesta. Las etiquetas y decoraciones van en inglés (son el estándar); el texto, en el idioma del equipo.
- **Concisión**: problema y propuesta en pocas líneas. Sin narrar el análisis.
- Cada comment debe decir si bloquea: `(blocking)` o `(non-blocking)`. Un `issue` que no bloquea es raro; replantéalo como `suggestion`.
- Un patrón repetido en varios lugares va en **un** comentario, en la primera aparición, indicando dónde más ocurre.
- Incluye `praise` solo cuando sea genuino y específico; no lo fuerces.
- Prioriza. Si tienes más de ~15 comentarios, deja fuera los nitpicks menos valiosos.

Idioma: usa el idioma de las instrucciones del usuario o, en su defecto, el de la descripción del PR. En español, escribe en español neutro con "tú" (nada de voseo), usa "biblioteca" (nunca "librería") y "obsoleto"/"en desuso" para *deprecated*.

### Cuerpo del review

```markdown
<2-3 líneas: qué hace el PR y la impresión general. Si un requisito del ticket o de la documentación no se cumple o no se pudo verificar y no tiene una línea donde comentarlo (p. ej. una funcionalidad que falta), menciónalo aquí en una oración.>

### Calidad

<1-3 líneas con la deficiencia de Clean Code/SOLID más relevante.>

**Comentarios:** <N> blocking · <M> non-blocking
```

Formato del cuerpo:
- Empieza directamente con el texto, sin título (`## Resumen` u otro): GitHub ya lo muestra como el comentario principal del review.
- No incluyas una tabla de conformidad. La evaluación de requisitos del paso 3 es trabajo interno; lo que no se cumple se comunica con comentarios inline o en el texto inicial.
- Incluye la sección `### Calidad` solo si detectaste una deficiencia de calidad relevante. Si no hay, omítela por completo (no escribas "Sin observaciones").

### Veredicto

- `REQUEST_CHANGES` si hay al menos un comentario `(blocking)`.
- `COMMENT` en el resto de los casos.
- `APPROVE` solo si el usuario lo pide explícitamente.

## 5. Borrador y confirmación

Guarda el review en un JSON (en el directorio scratchpad de la sesión si existe; si no, en `${TMPDIR:-/tmp}/pr-review/`), con este formato:

```json
{
  "event": "COMMENT",
  "body": "El PR agrega ...\n\n**Comentarios:** 1 blocking · 2 non-blocking",
  "comments": [
    {"path": "src/app/Service.php", "line": 42, "body": "issue (blocking): ..."},
    {"path": "src/app/Service.php", "start_line": 50, "line": 58, "body": "suggestion (non-blocking): ..."},
    {"path": "src/app/Old.php", "line": 10, "side": "LEFT", "body": "question (non-blocking): ..."}
  ]
}
```

`line` es el número de línea en la versión nueva del archivo (`side: RIGHT`, por defecto); usa `side: LEFT` solo para comentar líneas eliminadas. `start_line` es opcional, para rangos.

Muestra al usuario el borrador: el resumen, el veredicto y los comentarios agrupados por archivo (`ruta:línea` + texto). Pregunta si publica tal cual o quiere cambiar algo. **No publiques sin un sí explícito**: un review en GitHub notifica al autor y queda visible para el equipo.

Antes de publicar, valida con un dry-run que todas las líneas existan en el diff:

```bash
python3 ~/.claude/skills/pr-review/scripts/post_review.py <review.json> --repo <owner/repo> --pr <n> --dry-run
```

## 6. Publicar

Con la confirmación del usuario:

```bash
python3 ~/.claude/skills/pr-review/scripts/post_review.py <review.json> --repo <owner/repo> --pr <n>
```

El script:
- Fija el review al commit `head` actual del PR.
- Mueve al cuerpo del review (sección "Comentarios fuera del diff") los comentarios cuya línea no forma parte del diff, en lugar de fallar con error 422.
- Cambia `APPROVE`/`REQUEST_CHANGES` a `COMMENT` si el PR es del propio usuario, porque GitHub no permite aprobar ni pedir cambios en un PR propio.
- Imprime la URL del review publicado.

Termina informando la URL y cuántos comentarios se publicaron inline y cuántos quedaron en el cuerpo.
