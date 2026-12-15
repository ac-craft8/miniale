# miniale: diseño

Qué hace cada pieza y por qué. Los números que respaldan las decisiones están en `docs/evidencia.md`; el detalle de
cada cambio, en `CHANGELOG.md`.

## Idea
Un asistente para programar que contesta corto y llano en el idioma en que le escriben, no edita sin orden, deja CHANGELOG en cada commit, nunca firma
como IA y manda el trabajo largo a agentes de fondo para que la terminal quede libre. Las reglas salieron de medir
sesiones reales de trabajo: qué respuestas fallaban y por qué.

## Piezas
- **Estilo como output style** (`output-styles/ac.md`, `force-for-plugin: true`, `keep-coding-instructions: true`): va
  en el prompt de sistema, en caché, sin hook ni recordatorio en cada mensaje (un recordatorio por hook se acumula en
  la charla: cada mensaje pagaba ~125 palabras más). Son 11 reglas, cada una con su dato:
  - tope de **100 palabras**: la tasa de falla es 12 % con ≤100 palabras, 23 % con 101-200 y 29 % con 201-350; un tope
    de «2 líneas» no se cumplía (52 % lo pasaba);
  - Sí / No / Casi primero; supuestos dichos antes de construir (7 fallas por supuesto equivocado);
  - una pregunta por mensaje, en texto plano con letras, nunca el diálogo AskUserQuestion (una vez llegó vacío);
  - cierre de una línea: qué quedó · qué falta · dónde verlo (3 fallas por no decir el estado);
  - trabajo de ~15+ herramientas a un agente de fondo, con el costo escrito en el chat antes de llamarlo (antes, 0 de
    10 agentes avisaban el costo);
  - sin «otras opciones» no pedidas (alargaban la respuesta a 115-117 palabras).
  Además dice cómo usar superpowers dentro de estas reglas y deja caveman apagado. ~680 palabras (~1,100 tokens).
- **Idioma** (párrafo aparte en el estilo, antes de las 11 reglas): se contesta en el idioma del último mensaje, con
  las frases fijas en ese idioma (en inglés Yes / No / Almost, «ready?», «apply», «don't edit»); docs, CHANGELOG y
  commits siguen el idioma del repo (si es nuevo, el del usuario). Las reglas siguen escritas en español. El párrafo
  lleva además una frase en inglés (el español de las reglas no dice nada del idioma de la persona). Medido el
  2026-12-14 en preguntas cortas en inglés: sin la frase 2 de 8 salieron en español; con ella, 1 de 11. No está
  resuelto del todo. Skills y agentes se describen en inglés y llevan las frases de los dos idiomas; los mensajes de
  las guardias van en español e inglés porque un script no sabe en qué idioma escribe la persona.
- **Cuándo pregunta antes de construir** (regla 4, decisión del usuario 2026-12-14): algo nuevo (app, página,
  programa, función), aunque sea orden directa, lleva 1 o 2 preguntas fáciles con letras; contestadas, construye sin
  otra confirmación. «Hazlo ya» las salta. Arreglos y cambios chicos van directo, también una falla chica con la
  causa vista (skill bug).
- **Sin códigos para la persona**: no salen números de regla ni de commit salvo que los pida. Las Gold Rules se
  siguen calificando; lo que falle se dice en palabras llanas («sin probar»).
- **Skills por intención**: cambio, bug, evaluar, idea y modo. La descripción lleva las frases con que se piden
  («aplica» o «apply», «sigue sin funcionar» o «still not working», «evalúa», «me gustaría»), así el modelo elige la
  que toca sin un lector aparte.
- **Gold Rules por capas** (`knowledge/gold-rules/`, skill gold-rules): capa A en todo repo, capa B si el cambio toca
  código, capa C solo en el proyecto de origen de las reglas. Se cargan antes de editar y de cada commit, así su texto
  no se paga en cada mensaje. Cada regla está en una sola capa y conserva su número de origen.
- **Guardia de solo lectura**: la skill modo corre `scripts/modo.py` y guarda lectura / libre por sesión en
  `${CLAUDE_PLUGIN_DATA}/modo/`; `guardia_lectura.py` (PreToolUse) niega Edit, Write, NotebookEdit y el Bash que cambia
  archivos mientras dure la lectura. Límite: depende de que el modelo cargue la skill al oír «no edites»; el hook no
  lee el mensaje.
- **Guardia de commit**: `guardia_commit.py` niega el commit con co-autor IA y el que lleva código sin CHANGELOG.md
  (solo en repos con CHANGELOG.md en la raíz; salida `[skip-changelog]`).
- **Guardia de secretos**: `guardia_secretos.py` niega el `git commit` que compartiría un secreto (regla A-CF de las
  Gold Rules). Mira solo lo que el commit se llevaría: lo preparado (la copia del índice), las rutas de `git commit
  <rutas>`, lo rastreado con `-a` y lo que agrega cada `git add` del mismo comando. Frena por nombre (`.env` y `.env.*`
  salvo `.env.example`, `.sample`, `.template` y `.dist`; llaves SSH; `.netrc`; `.pgpass`; `.p12`; `.pfx`) y por contenido
  de texto de hasta 1 MB (bloque de llave privada, llaves con prefijo conocido, cadena de conexión con contraseña,
  contraseña o token asignado a un literal). Marcadores (`your`, `changeme`, `${...}`), lecturas del entorno y textos de
  interfaz pasan; una línea con `miniale:permitir` se salta, solo con el OK del usuario. El mensaje dice el tipo y
  archivo:línea, nunca el valor. Correos y datos personales no tienen candado: van solo en el texto de la regla. Tope de
  5000 archivos y 4 s: lee primero el código propio y al final las librerías descargadas (node_modules, venv…); si se
  pasa, deja pasar y lo anota.
- **Registro** (`scripts/registro.py`): modo y guardias anotan cada cambio de modo, cada negación y cada excepción
  tragada en `${CLAUDE_PLUGIN_DATA}/registro.jsonl` (tope 256 KB, sin comandos ni mensajes), para medir cuánto frenan.
- **Agentes de fondo**: investigador (haiku, solo lee, con web), obrero (sonnet, cambios aprobados, precarga
  gold-rules) y revisor (sonnet, revisa un diff). No pueden preguntar con un diálogo: terminan con
  «PREGUNTA: … a) b)», la sesión principal pasa una sola pregunta al usuario y retoma al agente con SendMessage.
- **Dependencias sin copiar código**: el marketplace lista superpowers (tag v7.0.2, MIT) y caveman (carpeta
  `plugins/caveman` de JuliusBrussee/caveman, Apache-2.0), las dos fijadas por sha; `plugin.json` las declara y se
  instalan solas. Probado en una instalación aislada: miniale + 2 dependencias.
- **Evals** (`plugins/miniale/evals/`, 6 casos): miden la conducta con y sin el plugin; cuestan, se corren a mano.
  **CI**: `claude plugin validate --strict` y las pruebas de Python en cada push.

## Seguridad
- Los hooks corren como el usuario y fuera del sandbox: scripts cortos de Python, solo librería estándar, sin red,
  5 s máximo. Fallan abiertos (si dudan, no bloquean) y dicen en una línea por qué bloquean y cómo saltarlo.
- Los hooks y la skill modo llaman `python3` y, si falla, `python`: en Windows `python3` puede ser el atajo de la
  Microsoft Store, que sale con error y Claude Code dejaba pasar todo. El script devuelve siempre 0, así que con un
  `python3` que funciona corre una sola vez (la segunda no tendría stdin). Depende de que el atajo no lea la entrada ni
  escriba en la salida (el reporte 57946 de anthropics/claude-code dice que no escribe nada). Sin probar en Windows.
  Falta: los candados no miran la herramienta PowerShell, que en Windows suele ser la principal.
- La repo no lleva datos crudos de sesiones, claves, correos, IPs ni datos de hardware.
- El plugin nunca hace push por su cuenta: el push lo ordena el usuario.

## Pendiente
- Comprobación mecánica por Gold Rule (hoy el modelo las califica al terminar; solo A-CF tiene candado).
- Medidor de respuesta al cerrar el turno (largo, tablas, más de una pregunta), primero solo registrando.
- Lista de pendientes con ids y estado, y cola de preguntas de los agentes.
