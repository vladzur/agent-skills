# Checklist de Clean Code y SOLID

Úsalo como guía de qué mirar, no como lista para comentar punto por punto. Cada hallazgo debe explicar una consecuencia concreta (qué se vuelve difícil de cambiar, testear o entender). Si no puedes nombrar la consecuencia, probablemente no vale el comentario.

## Contenido

1. Clean Code
2. SOLID
3. Testing
4. Señales de sobreingeniería (qué NO pedir)

## 1. Clean Code

### Nombres
- ¿Revelan intención? `$d`, `data2`, `tmp`, `handle()`, `process()` sin contexto obligan a leer la implementación.
- ¿Son consistentes con el dominio y el resto del código? (si el proyecto dice `Asunto`, no introducir `Matter` en un solo archivo).
- Booleanos como pregunta (`isActive`, `hasInvoice`); funciones como verbo; clases como sustantivo.
- Sin abreviaturas crípticas ni codificación de tipos (`strName`, `arrItems`).

### Funciones
- Hacen una sola cosa, en un solo nivel de abstracción. Señal: comentarios que separan "secciones" dentro de una función.
- Tamaño razonable en relación con el proyecto. Más que el número de líneas, importa si se puede describir sin "y" ni "además".
- Pocos parámetros. Más de 3-4, o parámetros booleanos que cambian el comportamiento (`render(true)`), sugieren separar funciones o introducir un objeto.
- Sin efectos secundarios ocultos: una función `getX()` que además escribe en BD o modifica estado global.
- Separación comando/consulta: o cambia estado o devuelve un valor, idealmente no ambas.

### Estructura y flujo
- Anidación profunda (más de 3 niveles) → guard clauses / early return.
- Condicionales complejos sin nombre → extraer a una variable o función con nombre (`isEligibleForDiscount`).
- `switch`/`if-else` sobre tipos que se repite en varios lugares → posible polimorfismo (ver OCP).
- Números y strings mágicos → constantes con nombre.
- Código muerto, comentado o `console.log`/`var_dump`/`dd()` olvidados.

### Duplicación (DRY)
- Lógica de negocio copiada (no solo líneas parecidas). Dos bloques que se parecen pero cambian por razones distintas **no** son duplicación real.
- ¿Ya existe un helper/servicio en el proyecto que hace esto? Búscalo antes de comentar.

### Manejo de errores
- Excepciones tragadas (`catch {}` vacío o que solo loguea y sigue como si nada).
- Retornar `null`/`false`/códigos mágicos donde el proyecto usa excepciones (o viceversa).
- Mensajes de error sin contexto suficiente para depurar.
- Validación de entradas en los bordes del sistema (controllers, handlers, consumidores de colas).

### Comentarios
- Comentarios que repiten lo que dice el código → sobran.
- Comentarios que explican un porqué no obvio → valiosos.
- Comentarios desactualizados respecto al código del PR → `issue`.
- Docblocks/JSDoc en funciones públicas si el proyecto los usa.

### Formato
- Solo si el proyecto no tiene linter/formatter que lo cubra. Si lo tiene, no lo comentes.

## 2. SOLID

### S: Single Responsibility
- Una clase/módulo debe tener una sola razón para cambiar.
- Señales: clase que mezcla acceso a datos + reglas de negocio + presentación/serialización + llamadas HTTP; nombres como `Manager`, `Helper`, `Utils` que crecen sin límite; un PR que agrega a una clase una responsabilidad nueva no relacionada.
- Consecuencia a explicar: cambios en una responsabilidad rompen la otra; tests que requieren mockear medio sistema.

### O: Open/Closed
- Agregar una variante nueva (un país, un tipo de documento, un medio de pago) ¿obliga a modificar varios `switch` dispersos?
- Señal fuerte: el PR agrega un `case` nuevo en 2+ lugares para el mismo concepto.
- No exigir abstracción si solo hay una o dos variantes y nada indica que vengan más.

### L: Liskov Substitution
- Subclases que lanzan `NotImplemented`, ignoran métodos del padre, endurecen precondiciones o cambian el tipo de retorno de forma incompatible.
- Código que pregunta `instanceof` para tratar distinto a un subtipo → la jerarquía no es sustituible.

### I: Interface Segregation
- Interfaces/contratos grandes que obligan a implementar métodos vacíos.
- Componentes (p. ej. React) que reciben un objeto enorme como prop pero usan dos campos.

### D: Dependency Inversion
- Lógica de negocio que instancia directamente dependencias de infraestructura (`new HttpClient()`, `new PDO()`, acceso a singletons/globales) en lugar de recibirlas.
- Consecuencia a explicar: no se puede testear sin red/BD; no se puede cambiar el proveedor.
- Respeta el mecanismo del proyecto (contenedor de DI, factories, inyección por constructor). No propongas un contenedor de DI en un proyecto que no lo usa.

## 3. Testing

- ¿Los tests nuevos cubren el caso base, entradas fuera de rango, colecciones vacías, datos ya procesados y lo que NO debe ocurrir?
- ¿Prueban comportamiento (entrada → salida) o detalles de implementación frágiles?
- ¿Nombres de tests descriptivos? ¿Un concepto por test?
- Mocks excesivos suelen delatar un problema de DIP/SRP en el código bajo prueba.
- Tests eliminados o marcados como skip sin explicación → `question` o `issue`.

## 4. Señales de sobreingeniería (qué NO pedir)

Estas también son problemas de calidad y vale la pena señalarlas en el PR cuando aparecen:

- Interfaces con una sola implementación y sin perspectiva de otra.
- Capas de indirección (factory de factory, strategy con una estrategia) que no aportan.
- Generalización especulativa: parámetros, flags o hooks "por si acaso" (YAGNI).
- Abstracciones que obligan a saltar por 5 archivos para entender un flujo simple.

Y evita pedirlas tú: una sugerencia de patrón debe justificar qué problema actual o inminente resuelve.
