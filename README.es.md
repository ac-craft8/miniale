# miniale

[Read in English](README.md)

miniale es un complemento (un «plugin», licencia MIT) gratis para **Claude Code**, la IA de Anthropic que trabaja con
los archivos de tu computadora. Es para quien está armando algo y quizá no sabe programar. Cambia cómo te habla Claude
y cómo maneja tus archivos. Nació de las reglas de trabajo de ac.

Estado: **v0.5.0** (2026-12-14). Qué cambió y por qué: `CHANGELOG.md`; diseño: `docs/DESIGN.md`; datos:
`docs/evidencia.md`.

## Qué vas a notar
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

## Qué no hace
- No publica tu app en internet. Trabaja con los archivos de tu computadora.
- No tiene memoria propia. Lo que Claude recuerda de una conversación a otra es la memoria de Claude Code.
- No es garantía. Casi todo son instrucciones escritas que la IA puede pasar por alto, así que revisa lo que te
  entrega. Las revisiones de seguridad son programas chicos que buscan los casos comunes; si una falla, deja pasar.

## Qué necesitas
- **Claude Code v2.1.292 o más nuevo, con un plan de pago** (o créditos de API pagados). miniale es gratis; Claude Code
  no. Cómo instalarlo: <https://code.claude.com/docs/en/overview>.
- **git y Python 3** instalados en tu computadora (git guarda el historial; las revisiones corren con Python).
- Las pruebas automáticas corren en Linux.

## Instalar
Abre una terminal (la ventana donde se escriben comandos) y pega este único comando:
```
claude plugin install miniale --marketplace ac-craft8/miniale --scope user
```
Luego abre una sesión nueva: escribe `claude` dentro de la carpeta de tu proyecto. Los dos plugins de apoyo que
necesita (superpowers y caveman) se instalan solos. Probado el 2026-12-11 en una configuración vacía y sin llave SSH de
GitHub: unos 5 segundos.

Con un Claude Code más viejo, en dos pasos:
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

## Actualizar, apagar, quitar
```
claude plugin marketplace update ac-lab
claude plugin update miniale@ac-lab
```
Luego escribe `/reload-plugins` en una sesión abierta, o abre una nueva. Para apagarlo: `claude plugin disable
miniale@ac-lab`. Para quitarlo: `claude plugin uninstall miniale@ac-lab` (superpowers y caveman pueden quedarse;
quítalos igual).

## Para quien programa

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
- `docs/DESIGN.md` diseño y decisiones · `docs/evidencia.md` los números
- `LICENSE` licencia MIT · `CHANGELOG.md` una entrada por cada cambio, siempre · `todo.md` ideas y pendientes de ac
