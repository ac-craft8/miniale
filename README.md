# miniale

Plugin de Claude Code (licencia MIT): un asistente para programar que le sirve a cualquiera. Contesta corto, llano y en español,
no edita sin la orden del usuario, deja CHANGELOG en cada commit, nunca firma como IA y manda el trabajo largo a agentes
de fondo. Nació de las reglas de trabajo de ac.

Estado: **v0.4.5** (2026-12-11). Qué cambió y por qué: `docs/DESIGN.md`; los datos: `docs/evidencia.md`.

## Qué trae
- **Estilo** `plugins/miniale/output-styles/ac.md`: las 11 reglas de trabajo (nacieron de las de ac). Se aplica solo al
  activar el plugin (`force-for-plugin`), entra en el prompt de sistema (~800 tokens, en caché) y conserva las
  instrucciones de código.
- **Skills** (el modelo las elige por su descripción, con las frases con que el usuario pide cada cosa): `cambio`
  («aplica»), `bug` («no funciona»), `evaluar` («evalúa»), `idea` («me gustaría»), `modo` (lectura / libre) y
  `gold-rules` (antes de editar).
- **Guardias** (hooks PreToolUse, Python sin librerías externas, fallan abiertos, 5 s máximo):
  - solo lectura: tras «no edites» o «evalúa» niega editar y los comandos que cambian archivos hasta «aplica»;
  - commit: niega el commit que firma a una IA y el que lleva código sin CHANGELOG.md (salida: `[skip-changelog]`);
  - secretos: niega el commit que lleva llaves, contraseñas o archivos `.env` (solo lo que el commit se llevaría; no
    muestra el valor; salida: `miniale:permitir` en esa línea, con el OK del usuario);
  - cada cambio de modo, negación o error queda en `~/.claude/plugins/data/miniale-ac-lab/registro.jsonl` (sin comandos
    ni mensajes; tope 256 KB) para medir cuántas veces frenan.
- **Agentes de fondo**: `investigador` (haiku, solo lee, con web), `obrero` (sonnet, hace cambios aprobados) y
  `revisor` (sonnet, revisa un diff). Si se traban, terminan con «PREGUNTA: … a) b)» y la sesión principal se la pasa
  al usuario.
- **Dependencias** (se instalan solas, fijadas por sha en `.claude-plugin/marketplace.json`): `superpowers` v7.0.2 y
  `caveman` (carpeta `plugins/caveman`, apagado salvo que el usuario lo pida).

## Instalar (un solo comando)
Necesitas Claude Code v2.1.292 o más nuevo (`claude --version`). Nada más: superpowers y caveman se instalan solos.
```
claude plugin install miniale --marketplace ac-craft8/miniale --scope user
```
Abre una sesión nueva y listo. Probado el 2026-12-11 en una configuración vacía y sin llave SSH de GitHub: instala
miniale y sus 2 dependencias en unos 5 segundos.

Con un Claude Code más viejo, en dos pasos:
```
claude plugin marketplace add ac-craft8/miniale
claude plugin install miniale@ac-lab --scope user
```
Si ya tenías superpowers de otro marketplace, deja solo uno (por ejemplo
`claude plugin uninstall superpowers@superpowers-dev`).

## Actualizar
```
claude plugin marketplace update ac-lab
claude plugin update miniale@ac-lab
```
Luego `/reload-plugins` en una sesión abierta, o abre una nueva.

## caveman (respuestas comprimidas)
Apagado por defecto. Para prenderlo escribe `/caveman:caveman` o pide «modo caveman»; para apagarlo, «stop caveman».
Nunca `ultracave` ni `megacave`: rompen el español llano.

## Probar sin instalar
```
claude --plugin-dir ./plugins/miniale
```

## Pruebas
```
for t in plugins/miniale/scripts/test_*.py; do python3 "$t"; done
claude plugin validate . --strict && claude plugin validate plugins/miniale --strict
```
GitHub Actions corre lo mismo en cada push (`.github/workflows/validate.yml`).

## Evals (cuestan: llaman al modelo)
Seis casos en `plugins/miniale/evals/` (corto-es, gold-rules-antes-de-editar, pregunta-antes, no-edites, delega-fondo,
trivial-sin-brainstorm). Cada corrida compara con y sin el plugin. Un revisador mide una sola regla (corto-es:
conclusion-primero, siglas-explicadas, sin-titulos, en-espanol, max-100-palabras), así se ve cuál falla.
siglas-explicadas no pide explicar las palabras de la pregunta (hub, switch, USB) ni las siglas de casa (Wi-Fi). Bash necesita `bubblewrap` y `socat` en Linux.
Córrelas con el script, no con `claude plugin eval` a secas: ese solo carga el plugin probado, le faltan superpowers y
caveman, y entonces miniale no carga (las dos columnas salen iguales).
```
python3 plugins/miniale/scripts/evals.py --allow-tools Write Edit Bash --runs 3 --max-cost-usd 5
```
El script copia miniale a una carpeta temporal con superpowers y caveman tal como están instalados
(`~/.claude/plugins/installed_plugins.json`), carga los tres en cada caso, agrega `--scaffold` (pregunta-antes crea una
carpeta build de prueba), `--trust-plugin` y `--no-publish`, y deja el resultado en `plugins/miniale/evals/results/<hora>/`
y una línea de inicio y fin en `evals/results/registro.jsonl`. Un solo caso: `--case no-edites`. Sin la corrida sin
plugin (mitad de costo): `--ablation none`.

## Mapa
- `plugins/miniale/` el plugin: `output-styles/`, `skills/`, `agents/`, `hooks/`, `scripts/` (guardias y pruebas),
  `knowledge/gold-rules/`, `evals/`
- `docs/DESIGN.md` diseño y decisiones · `docs/evidencia.md` los números
- `LICENSE` licencia MIT · `CHANGELOG.md` una entrada por cada cambio, siempre · `todo.md` ideas y pendientes de ac
