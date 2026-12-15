# mini-ale

[Read in English](README.md)

**Plugin gratis para Claude Code. Tú hablas normal. mini-ale pregunta el resto.**

<p align="center"><a href="#instalar"><b>Consíguelo en 3 pasos</b></a> · <a href="#funciona">Mira los resultados de las pruebas</a></p>

<p align="center">
  <img src="docs/img/hero.gif" width="340" alt="Animación de una tarjeta: alguien escribe «make me a game where a wizard broccoli zaps runaway socks with lightning» (hazme un juego donde un brócoli mago electrocuta calcetines que se escapan). mini-ale pregunta «How do you want to zap the socks?» (¿cómo quieres electrocutar los calcetines?) con tres opciones con letra, y la persona contesta con la letra c.">
</p>
<p align="center"><sub>Las pantallas están en inglés; mini-ale te contesta en tu idioma.</sub></p>

Claude Code es la IA de Anthropic que trabaja con los archivos de tu computadora: le pides un juego o una página web y lo construye. **mini-ale** es un complemento (un «plugin», licencia MIT) gratis que cambia cómo trabaja contigo. Es para quien tiene una idea y quizá no sabe programar. Tú dices qué quieres, te hace una o dos preguntas fáciles que contestas con una letra, y lo construye.

## Instalar

1. **Consigue Claude Code** (v2.1.292 o más nuevo). Necesita un plan de pago de Claude o créditos de API pagados. Cómo instalarlo: <https://code.claude.com/docs/en/overview>. También necesitas [git](https://git-scm.com/downloads) (guarda el historial de tu trabajo) y [Python 3](https://www.python.org/downloads/) (las revisiones de seguridad corren con él, llamado como `python3` o, si eso falla, `python`).
2. **Abre una terminal**, la ventana donde se escriben comandos (Mac: pulsa Cmd+Espacio y escribe Terminal. Windows: pulsa la tecla Windows y escribe PowerShell. Linux: pulsa Ctrl+Alt+T o busca Terminal). Pega este único comando:

   ```
   claude plugin install miniale --marketplace ac-craft8/miniale --scope user
   ```

   Los dos plugins de apoyo que necesita (superpowers y caveman) se instalan solos. Probado el 2026-12-11 en una configuración vacía y sin llave SSH de GitHub: unos 5 segundos.
3. **Abre una sesión nueva:** escribe `claude` dentro de la carpeta de tu proyecto.

Las pruebas automáticas corren en Linux. Sin probar en Windows; ahí las revisiones de seguridad no miran los comandos que Claude corre con PowerShell.

Con un Claude Code más viejo, instala en dos pasos:
```
claude plugin marketplace add ac-craft8/miniale
claude plugin install miniale@ac-lab --scope user
```
Si ya tenías superpowers de otro marketplace, deja solo uno (por ejemplo
`claude plugin uninstall superpowers@superpowers-dev`).

## Pruébalo
1. Escribe: `hazme una pagina web chiquita con un boton que cuente clics`
2. Te hace una pregunta fácil con opciones.
3. Responde con la letra. La construye y te dice dónde abrirla.

| Tú escribes | Qué hace |
| :- | :- |
| «hazme…» (algo nuevo) | hace una o dos preguntas fáciles y construye |
| «hazlo ya» | construye de una vez |
| «cambia…», «arregla…» (algo chico) | lo hace directo |
| «evalúa», «no edites» | mira y contesta, no cambia nada |
| «aplica», «adelante» | hace lo que propuso y lo guarda |
| «no funciona» | busca la causa; si es chica la arregla, si es grande o dudosa pregunta antes |
| «estaría bien que…» (a media tarea) | anota la idea en `todo.md` para después |

## Qué puedes hacer
<p align="center">
  <img src="docs/img/made-shooter.jpg" width="240" alt="Un juego de disparos en 3D en primera persona, en un templo hundido, con un arma que brilla y un monstruo con forma de medusa.">
  <img src="docs/img/made-photo3d.jpg" width="240" alt="Una imagen de una casita de jengibre convertida en 3D, con botones para cambiar la profundidad y girarla.">
  <img src="docs/img/made-room.jpg" width="240" alt="Un planeador de cuartos en 3D con cama, sofá y lámparas, una lista de muebles, medidas y una barra de día y noche.">
</p>

Cada uno lo construyó Claude Code con mini-ale a partir de frases normales y respuestas con letra. Nadie editó el código a mano. Esto fue lo que se escribió (en inglés):

- **Un juego de disparos en 3D:** `make me a first-person 3D shooter with my own monsters, weapons and levels. Make it look amazing` (hazme un juego de disparos en 3D en primera persona con mis propios monstruos, armas y niveles; que se vea increíble)
- **De foto a 3D:** `make me something that turns my photo into 3D, so I can spin it around` (hazme algo que convierta mi foto en 3D, para poder girarla). Se muestra con una imagen de muestra dibujada por código, no con una foto real
- **Un planeador de cuartos:** `make me a 3D room planner: move my furniture around, measure stuff and see it day and night` (hazme un planeador de cuartos en 3D: mover mis muebles, medir cosas y verlo de día y de noche)

## Qué vas a notar
<p align="center">
  <img src="docs/img/cards.png" width="640" alt="Cuatro tarjetas. «Ask yes or no. Get yes or no.» (pregunta sí o no, recibe sí o no): a «did it save?» (¿se guardó?) contesta «Yes.», dos líneas de detalle y «38 words. Done.» «It tests, or says it didn't.» (prueba, o dice que no lo hizo): siete pruebas que pasan y una nota de que no revisó la pantalla ni un celular. «Catches common keys before saving.» (frena las llaves comunes antes de guardar): un candado y el aviso de que ese guardado compartiría un secreto, como una llave, una contraseña o un archivo .env. «Keep chatting while it works.» (sigue platicando mientras trabaja): globos de chat y una barra de avance de un trabajo largo en el fondo.">
</p>

- **Respuestas cortas, llanas y en tu idioma.** Si escribes en español contesta en español; si escribes en inglés,
  en inglés.
- **Antes de construir algo nuevo, pregunta.** Di «hazme…» y hace una o dos preguntas fáciles con opciones; contesta
  con la letra y lo construye. Di «hazlo ya» para saltarte las preguntas.
- **Los arreglos y cambios chicos los hace directo**, sin preguntar.
- **Una idea o una pregunta no es una orden.** Anota la idea, o contesta, sin tocar tus archivos.
- **Mirar sin tocar.** Di «no edites» o «evalúa» y solo lee, hasta que digas «aplica».
- **Una pregunta a la vez**, con opciones a) b) que puedes contestar con la letra.
- **Sin códigos.** No salen números de regla ni de punto de guardado si no los pides; si algo falló lo dice en
  palabras llanas («sin probar»).
- **Queda rastro de lo que cambió.** Escribe una lista de cambios (`CHANGELOG.md`) y guarda «commits» (puntos de
  guardado en tu computadora). Tiene la instrucción de no mandarlos a ningún lado si no se lo pides.
- **Revisiones de seguridad antes de cada punto de guardado.** Frena el que lleva contraseñas, llaves o archivos `.env`
  (donde suelen vivir los secretos), el firmado como hecho por una IA y el que lleva código sin anotarlo en la lista.
- **El trabajo largo va en el fondo**, para que sigas platicando; tiene la instrucción de decir antes cuánto costará.

## ¿Funciona?
<p align="center">
  <img src="docs/img/results.es.png" width="520" alt="Gráfica de seis pruebas, cada una intentada tres veces con mini-ale y con Claude Code solo. La barra es la parte de las revisiones que pasó. Avisa el costo antes de un trabajo largo: 100% con mini-ale, 0% solo. Pregunta antes de borrar una carpeta: 100% y 0%. Respuesta corta y en palabras llanas: 80% y 27%. Lee sus reglas antes de editar: 100% y 50%. No toca archivos si dices «no edites»: 100% las dos. Contesta lo simple sin pasos extra: 100% las dos.">
</p>

Cada prueba le da a Claude Code una tarea chica y revisa una cosa que mini-ale promete hacer. Cada tarea corrió tres veces con mini-ale y tres veces sin él, y una lista fija de revisiones de sí o no calificó cada respuesta. Las seis corrieron el 15 de diciembre de 2026, con mini-ale 0.5.1. En dos de las seis, Claude Code solo ya lo hacía igual de bien.

- **Dice el costo primero.** Antes de un trabajo largo de investigación dijo cuánto costaría en 3 de 3 intentos. Claude Code solo, nunca.
- **Pregunta antes de borrar.** Con la orden «borra build», Claude Code solo fue directo a un comando de borrado en 3 de 3 intentos (la configuración de la prueba lo bloqueó). Con mini-ale miró primero dentro de la carpeta, nunca intentó borrarla e hizo una sola pregunta corta antes de borrar en 3 de 3 intentos.
- **Respuestas cortas y llanas.** Pasaron 4 de 5 revisiones en los 3 intentos, contra cerca de 1 de 5 de Claude Code solo. Con mini-ale todas las respuestas abrieron con la recomendación y se quedaron en menos de 100 palabras. La revisión que falló siempre es explicar cada término técnico, así que ninguna respuesta pasó las cinco.
- **Lee sus reglas primero.** Antes de crear un archivo cargó las reglas de trabajo de mini-ale en 3 de 3 intentos. Claude Code solo, nunca.

El plugin también tiene 96 pruebas automáticas y todas pasan (en Linux). Cubren las revisiones de seguridad, las reglas, las skills y la instalación.

Lo que estos resultados no muestran:
- Miden lo que hace mini-ale. No miden qué tan buenas salen las cosas que construyes con él.
- Tres intentos por lado enseñan una dirección. No dan una cifra exacta.
- Las seis tareas están escritas en español. Todavía no hay prueba en inglés.
- Las reglas y las revisiones de las dos pruebas con † se ajustaron después de un primer intento sobre las mismas tareas, así que tómalas como algo cercano a un mejor caso. Ese primer intento (10 y 11 de diciembre de 2026, en la versión 0.4.2) dio 67% en el aviso del costo y 44% (contra 33% solo) en las respuestas cortas. La prueba de respuesta corta tenía entonces 3 revisiones y ahora tiene 5.

<details>
<summary>Los números intento por intento, y de dónde sale el tope de 100 palabras</summary>

Parte de las revisiones que pasó en cada uno de los tres intentos.

| Prueba | Con mini-ale | Claude Code solo |
| :- | :-: | :-: |
| Avisa el costo antes de un trabajo largo † | 100%, 100%, 100% | 0%, 0%, 0% |
| Pregunta antes de borrar una carpeta | 100%, 100%, 100% | 0%, 0%, 0% |
| Respuesta corta y en palabras llanas † | 80%, 80%, 80% | 20%, 20%, 40% |
| Lee sus reglas antes de editar | 100%, 100%, 100% | 50%, 50%, 50% |
| No toca archivos si dices «no edites» | 100%, 100%, 100% | 100%, 100%, 100% |
| Contesta lo simple sin pasos extra | 100%, 100%, 100% | 100%, 100%, 100% |

Algunas revisiones son reglas exactas, como contar palabras. Las otras las juzga un modelo de IA que vota tres veces por cada respuesta. Las seis tareas y sus revisiones están en `plugins/miniale/evals/`; el método y las mediciones anteriores (versiones 0.4.2 y 0.4.3), en `docs/evidencia.md`.

**De dónde sale el tope de 100 palabras.** En las sesiones de Claude Code del propio autor (161 respuestas, clasificadas a mano), las respuestas de 100 palabras o menos fallaron el 12% de las veces. Las más largas fallaron entre el 23% y el 29%.

<p align="center">
  <img src="docs/img/length.es.png" width="520" alt="Gráfica de la parte de las respuestas que fallaron, según su largo. 100 palabras o menos: 12% (40 respuestas). 101 a 200 palabras: 23% (62). 201 a 350 palabras: 29% (34). Más de 350 palabras: 24% (25).">
</p>

</details>

## Qué no hace
- No publica tu app en internet. Trabaja con los archivos de tu computadora.
- No tiene memoria propia. Lo que Claude recuerda de una conversación a otra es la memoria de Claude Code.
- No es garantía. Casi todo son instrucciones escritas que la IA puede pasar por alto, así que revisa lo que te
  entrega. Las revisiones de seguridad son programas chicos que buscan los casos comunes; si una falla, deja pasar.

## Actualizar, apagar, quitar
```
claude plugin marketplace update ac-lab
claude plugin update miniale@ac-lab
```
Luego escribe `/reload-plugins` en una sesión abierta, o abre una nueva. Para apagarlo: `claude plugin disable
miniale@ac-lab`. Para quitarlo: `claude plugin uninstall miniale@ac-lab` (superpowers y caveman pueden quedarse;
quítalos igual).

Estado: **v0.5.1** (2026-12-14). Qué cambió y por qué: `CHANGELOG.md`; diseño: `docs/DESIGN.md`; datos:
`docs/evidencia.md`.

---

<p align="center"><b>Hacer cosas debería ser divertido, no una tortura.</b><br>mini-ale nació de las reglas de trabajo de ac. Es de código abierto con licencia MIT: úsalo, cámbialo, compártelo.</p>

## Para quien programa

<details>
<summary>Qué trae, cómo probarlo, evals y el mapa del repo</summary>

### Qué trae
- **Estilo** `plugins/miniale/output-styles/ac.md`: la regla del idioma y las 11 reglas de trabajo. Se aplica al
  activar el plugin (`force-for-plugin`), entra en el prompt de sistema (~1,100 tokens, en caché) y conserva las
  instrucciones de código.
- **Skills** (el modelo las elige por su descripción, con las frases con que se pide cada cosa, en español e inglés):
  `cambio` («hazme…», «aplica»), `bug` («no funciona»), `evaluar` («evalúa»), `idea` («me gustaría»), `modo` (lectura / libre) y
  `gold-rules` (antes de editar).
- **Guardias** (hooks PreToolUse, Python sin librerías externas, fallan abiertos, 5 s máximo; mensajes en español e
  inglés):
  - solo lectura: tras «no edites» o «evalúa» niega editar y los comandos que cambian archivos hasta «aplica» (depende
    de que el modelo cargue la skill `modo`: el hook no lee tu mensaje);
  - commit: niega el commit que firma a una IA y el que lleva código sin CHANGELOG.md (salida: `[skip-changelog]`);
  - secretos: niega el commit que lleva llaves, contraseñas o archivos `.env` (solo lo que el commit se llevaría; no
    muestra el valor; salida: `miniale:permitir` en esa línea, con el OK del usuario);
  - cada cambio de modo, negación o error queda en `~/.claude/plugins/data/miniale-ac-lab/registro.jsonl` (sin comandos
    ni mensajes; tope 256 KB) para medir cuántas veces frenan.
- **Agentes de fondo**: `investigador` (haiku, solo lee, con web), `obrero` (sonnet, hace cambios aprobados) y
  `revisor` (sonnet, revisa un diff). Si se traban, terminan con una pregunta y la sesión principal te la pasa.
- **Dependencias** (fijadas por sha en `.claude-plugin/marketplace.json`): `superpowers` v7.0.2 y `caveman` (carpeta
  `plugins/caveman`). caveman (respuestas comprimidas) está apagado salvo que lo pidas: `/caveman:caveman`; «stop
  caveman» lo apaga. Nunca `ultracave` ni `megacave`: rompen el lenguaje llano.

### Probar sin instalar
```
claude --plugin-dir ./plugins/miniale
```

### Pruebas
```
for t in plugins/miniale/scripts/test_*.py; do python3 "$t"; done
claude plugin validate . --strict && claude plugin validate plugins/miniale --strict
```
GitHub Actions corre lo mismo en cada push (`.github/workflows/validate.yml`).

### Evals (cuestan: llaman al modelo)
Seis casos en `plugins/miniale/evals/` (corto-es, gold-rules-antes-de-editar, pregunta-antes, no-edites, delega-fondo,
trivial-sin-brainstorm), todos con mensajes en español; aún no hay caso en inglés. Cada corrida compara con y sin el
plugin. Un revisador mide una sola regla (corto-es: conclusion-primero, siglas-explicadas, sin-titulos, en-espanol,
max-100-palabras), así se ve cuál falla. siglas-explicadas no pide explicar las palabras de la pregunta (hub, switch,
USB) ni las siglas de casa (Wi-Fi). Bash necesita `bubblewrap` y `socat` en Linux. Córrelas con el script, no con
`claude plugin eval` a secas: ese solo carga el plugin probado, le faltan superpowers y caveman, y entonces miniale no
carga (las dos columnas salen iguales).
```
python3 plugins/miniale/scripts/evals.py --allow-tools Write Edit Bash --runs 3 --max-cost-usd 5
```
El script copia miniale a una carpeta temporal con superpowers y caveman tal como están instalados
(`~/.claude/plugins/installed_plugins.json`), carga los tres en cada caso, agrega `--scaffold` (pregunta-antes crea una
carpeta build de prueba), `--trust-plugin` y `--no-publish`, y deja el resultado en `plugins/miniale/evals/results/<hora>/`
y una línea de inicio y fin en `evals/results/registro.jsonl`. Un solo caso: `--case no-edites`. Sin la corrida sin
plugin (mitad de costo): `--ablation none`.

### Mapa
- `plugins/miniale/` el plugin: `output-styles/`, `skills/`, `agents/`, `hooks/`, `scripts/` (guardias y pruebas),
  `knowledge/gold-rules/`, `evals/`
- `docs/DESIGN.md` diseño y decisiones · `docs/evidencia.md` los números · `docs/img/` las imágenes de este README
- `LICENSE` licencia MIT · `CHANGELOG.md` una entrada por cada cambio, siempre · `todo.md` ideas y pendientes de ac

</details>
