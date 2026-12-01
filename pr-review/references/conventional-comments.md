# Conventional Comments

Especificación: https://conventionalcomments.org/

## Formato

```
<label> [decorations]: <subject>

[discussion]
```

- **label**: el tipo de comentario (tabla abajo). Siempre en minúsculas y en inglés.
- **decorations**: entre paréntesis, separadas por coma. Siempre incluye `blocking` o `non-blocking`. Opcionalmente agrega una categoría: `security`, `docs`, `tests`, `solid`, `clean-code`, `performance`.
- **subject**: una oración con el problema o la idea principal.
- **discussion**: opcional, 1-3 líneas con el porqué y la propuesta. Usa un bloque ```suggestion cuando el cambio sea concreto y quepa en las líneas comentadas: GitHub lo muestra como un cambio aplicable con un clic.

## Etiquetas

| Label | Cuándo usarla | Bloqueo típico |
|---|---|---|
| `praise` | Algo bien resuelto que vale la pena destacar. Específico, no genérico. | non-blocking |
| `issue` | Un problema real: bug, requisito no cumplido, violación de una convención documentada, riesgo de seguridad, deuda que complica cambios próximos. | blocking |
| `suggestion` | Una mejora concreta con una propuesta. El autor puede aceptarla o no. | non-blocking (blocking si corrige un `issue`) |
| `todo` | Algo pequeño y necesario que falta (actualizar un README, agregar una variable al `.env.example`, completar deployment notes). | blocking |
| `question` | Una duda genuina: no está claro si es un problema. Pide contexto en lugar de afirmar. | non-blocking |
| `thought` | Una idea que no requiere acción en este PR. | non-blocking |
| `nitpick` | Preferencia menor (nombres, orden, formato no cubierto por linter). Úsala con moderación. | non-blocking |
| `chore` | Una tarea de proceso antes de mergear (rebase, correr una migración, actualizar changelog). | blocking |
| `note` | Información que el autor debe conocer, sin acción. | non-blocking |
| `typo` | Error ortográfico en código, comentarios, mensajes o docs. | non-blocking |

## Cómo elegir

- ¿Estás seguro de que es un problema y puedes señalar la línea y la consecuencia? → `issue`.
- ¿Crees que hay algo mal pero te falta contexto? → `question`.
- ¿Funciona, pero hay una forma claramente mejor? → `suggestion`.
- ¿Es gusto personal? → `nitpick`, o no lo comentes.

## Ejemplos

Requisito no cumplido:

```
issue (blocking, docs): El ticket pide devolver 404 cuando el asunto no existe; hoy responde 500.

`findOrFail` lanza `ModelNotFoundException` y no hay handler que la traduzca. Propongo capturarla en el controller y responder 404.
```

Responsabilidad única:

```
suggestion (non-blocking, solid): `InvoiceService::emit` valida, calcula impuestos, arma el XML y lo envía al SII.

Extraer el armado del XML a un `InvoiceXmlBuilder` permitiría testearlo sin mockear el cliente HTTP.
```

Convención documentada:

```
issue (blocking, docs): ARCHITECTURE.md indica que los controllers no consultan la BD directamente.

Mover esta query a `ClientRepository` (ya existe `findActiveByGroup`, que podría servir).
```

Patrón repetido (un solo comentario):

```
suggestion (non-blocking, clean-code): Número mágico `86400`; se repite en las líneas 88 y 130.

Usar una constante `SECONDS_PER_DAY`.
```

Cambio concreto aplicable:

````
suggestion (non-blocking, clean-code): El early return evita un nivel de anidación.

```suggestion
if (!$user) {
    return null;
}
```
````

Duda genuina:

```
question (non-blocking): ¿Este endpoint puede recibir `tenant_id` nulo? Si es así, la query trae registros de todos los tenants.
```

Elogio específico:

```
praise: Buenos tests de borde para montos negativos y moneda sin tasa de cambio.
```

Tarea faltante:

```
todo (blocking, docs): Falta agregar `SII_TIMEOUT` a `.env.example` y a las deployment notes del PR.
```
