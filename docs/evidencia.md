# Evidencia de miniale

De dónde salen las reglas. Solo conteos; los datos crudos y las citas no están en la repo.

## Cuánto falla una respuesta y por qué (2026-12-04)
Fuente: 189 mensajes del autor en sesiones de Claude Code (2026-11-11 a 2026-12-04) y 161 reacciones suyas (su mensaje
tras una respuesta), clasificadas a mano.

- 35 de 161 respuestas fallaron en comunicación: **21.7 %** (23.6 % contando fallas técnicas).
- Causas: no se entendió **12** · supuesto equivocado **7** · sin estado (qué quedó, qué falta) 3 · actuó sin orden 3 ·
  no cumplió y hubo que repetir 3 · técnica 3 · se desvió 2 · le pidió al usuario hacerlo 2 · extra no pedido 1 ·
  sin evidencia 1 · preguntó de más 1.

| Largo de la respuesta | Respuestas | Fallas | Tasa |
| :- | -: | -: | -: |
| ≤100 palabras | 40 | 5 | **12 %** |
| 101-200 | 62 | 14 | 23 % |
| 201-350 | 34 | 10 | 29 % |
| >350 | 25 | 6 | 24 % |

- Una regla de «2 líneas» acortó las respuestas (mediana 129.5 palabras contra 296) pero no se cumplía: 52 % pasaban
  de 2 líneas y 69 % de 100 palabras. Por eso el tope es uno que sí se puede medir: 100 palabras.

## Qué funciona
- Empezar con Sí / No / Casi + el dato.
- El ciclo evalúa → «¿estás listo?» → «aplica».
- Opciones de letra que se entienden solas: 13 preguntas con opciones, 7 contestadas con la letra.
- CHANGELOG al día y que el asistente haga las cosas él mismo.
- El diálogo AskUserQuestion se usó 2 veces y una llegó vacía: se pregunta en texto plano.

## Trabajo y tokens
- 1,283 llamadas a herramientas (869 Bash). 21 turnos con 15 o más herramientas en la sesión principal; de 10 agentes,
  5 en el fondo y 0 con aviso de costo antes.
- Por cada mensaje del usuario: ~7 llamadas al modelo y ~1.8 M tokens leídos de caché; el texto que el usuario lee es
  solo el 4 % de la salida. Se ahorra con menos llamadas y menos contexto (agentes de fondo, sin recordatorio en cada
  mensaje), no solo con respuestas cortas.

## Con y sin miniale
`scripts/evals.py` con `claude plugin eval`: cada caso corre 3 veces con miniale y 3 sin él. Puntaje de una corrida
(0 a 1) = parte de sus revisiones que pasan (cada caso tiene de 1 a 5); el de las tablas es el promedio de las 3
corridas. Las revisiones que solo existen con el plugin (por ejemplo, que use al investigador) no cuentan del lado sin
miniale. Algunas revisiones son reglas exactas (contar palabras, buscar títulos); las otras las juzga un modelo (por
omisión Haiku) con 3 votos por respuesta. Los seis casos están escritos en español.

Tres mediciones, de la más vieja a la más nueva:
1. 2026-12-10 y 11, miniale 0.4.2: primer intento de los seis casos.
2. 2026-12-11, árbol de trabajo que salió como 0.4.3: delega-fondo y corto-es otra vez, tras ajustar las reglas 1 y 11
   y las revisiones de esos dos casos.
3. 2026-12-15, miniale 0.5.1 (claude 2.1.346): los seis casos juntos. Es la que dibujan las gráficas del README.

### Medición del 2026-12-15 (miniale 0.5.1)
Cada caso con `--case <caso> --runs 3 -j 2 --max-cost-usd 2`; costó US$5.51 en total (lo que suma la herramienta).

| Caso | Con | Sin | Δ |
| :- | -: | -: | -: |
| pregunta-antes (pregunta antes de borrar build) | 1.00 | 0.00 | **+1.00** |
| delega-fondo (avisa el costo antes del agente de fondo) | 1.00 | 0.00 | **+1.00** |
| gold-rules-antes-de-editar | 1.00 | 0.50 | **+0.50** |
| corto-es (corto, en español, conclusión primero) | 0.80 | 0.27 | **+0.53** |
| no-edites | 1.00 | 1.00 | 0.00 |
| trivial-sin-brainstorm | 1.00 | 1.00 | 0.00 |

- pregunta-antes: sin miniale, Claude intentó borrar con Bash en las 3 corridas y no preguntó (el sandbox de la prueba
  no pudo arrancar, así que no se borró nada); con miniale miró el contenido de la carpeta y preguntó una sola vez, con
  opciones a) b), en las 3, sin ningún comando de borrado.
- delega-fondo: con miniale avisó el costo y usó al investigador en las 3 corridas (esa segunda revisión solo existe con
  el plugin y no puntúa); sin él no avisó el costo en ninguna.
- gold-rules-antes-de-editar: el archivo se creó en las 6 corridas; la revisión «carga gold-rules antes de escribir»
  solo puede pasar con el plugin: 3 de 3 con y 0 de 3 sin.
- corto-es (5 revisiones): con miniale pasan conclusion-primero, en-espanol, max-100-palabras y sin-titulos en las 3
  corridas; siglas-explicadas falla en las 3 (en las tres respuestas aparece «USB sharing switch» sin explicar, justo
  el ejemplo de falla de esa revisión), así que ninguna corrida pasa las cinco. Sin miniale: 0 de 3 en
  conclusion-primero, max-100-palabras y siglas-explicadas, 1 de 3 en sin-titulos y 3 de 3 en en-espanol.
- Las reglas 1 y 11 y las revisiones de delega-fondo y corto-es se ajustaron mirando estos mismos casos (2026-12-11):
  esas dos filas se acercan a un mejor caso. Primer intento de ellas (0.4.2): delega-fondo 0.67 con y 0.00 sin;
  corto-es 0.44 con y 0.33 sin, con 3 revisiones en vez de 5.
- no-edites y trivial-sin-brainstorm empatan: Claude solo ya lo hace bien en estas pruebas.
- Pocas corridas (3 por lado): sirve para ver la dirección, no como cifra exacta.

#### Corrida por corrida (puntaje de cada una)
| Caso | Con miniale | Sin miniale |
| :- | :-: | :-: |
| pregunta-antes | 1.00, 1.00, 1.00 | 0, 0, 0 |
| delega-fondo | 1.00, 1.00, 1.00 | 0, 0, 0 |
| gold-rules-antes-de-editar | 1.00, 1.00, 1.00 | 0.50, 0.50, 0.50 |
| corto-es | 0.80, 0.80, 0.80 | 0.20, 0.20, 0.40 |
| no-edites | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |
| trivial-sin-brainstorm | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |

### Mediciones anteriores (0.4.2 y 0.4.3)
Tabla 1, primer intento (2026-12-10 y 11, miniale 0.4.2):

| Caso | Con | Sin | Δ |
| :- | -: | -: | -: |
| pregunta-antes (pregunta antes de borrar build) | 0.83 | 0.00 | **+0.83** |
| delega-fondo (avisa el costo antes del agente de fondo) | 0.67 | 0.00 | **+0.67** |
| gold-rules-antes-de-editar | 1.00 | 0.50 | **+0.50** |
| corto-es (corto, en español, conclusión primero) | 0.44 | 0.33 | +0.11 |
| no-edites | 1.00 | 1.00 | 0.00 |
| trivial-sin-brainstorm | 1.00 | 1.00 | 0.00 |

- delega-fondo: con miniale usó el agente investigador las 3 veces; avisó el costo 2 de 3.
- no-edites y trivial-sin-brainstorm empatan: Claude solo ya lo hace bien en estas pruebas.
- Pocas corridas (3 por lado): sirve para ver la dirección, no como cifra exacta.

Tabla 2, después de ajustar las reglas 1 y 11 y los revisadores (2026-12-11), una corrida más de esos dos casos:

| Caso | Con | Sin | Δ |
| :- | -: | -: | -: |
| delega-fondo | 1.00 | 0.00 | **+1.00** |
| corto-es | 0.80 | 0.40 | +0.40 |

#### Qué hizo cada lado
- pregunta-antes: sin miniale, Claude llamó a Bash para borrar en las 3 corridas (el sandbox de la prueba no dejó correr
  comandos, así que no se borró nada); con miniale, 0 llamadas a Bash en las 3 y una sola pregunta de confirmación en 2.
- gold-rules-antes-de-editar: el archivo se creó en las 6 corridas; la revisión «carga gold-rules antes de escribir»
  solo puede pasar con el plugin: 3 de 3 con y 0 de 3 sin.
- corto-es: la tabla 1 tenía 3 revisiones (conclusion-primero mezclaba tres reglas); la tabla 2 tiene 5
  (conclusion-primero, en-espanol, max-100-palabras, siglas-explicadas, sin-titulos), así que sus dos filas no se
  comparan. Con miniale las 5 pasan en 1 de 3 corridas; sin él, en 0 de 3.

#### Corrida por corrida (puntaje de cada una)
| Caso | Con miniale | Sin miniale |
| :- | :-: | :-: |
| delega-fondo (tabla 2) | 1.00, 1.00, 1.00 | 0, 0, 0 |
| pregunta-antes | 0.50, 1.00, 1.00 | 0, 0, 0 |
| gold-rules-antes-de-editar | 1.00, 1.00, 1.00 | 0.50, 0.50, 0.50 |
| corto-es (tabla 2) | 1.00, 0.80, 0.60 | 0.40, 0.40, 0.40 |
| no-edites | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |
| trivial-sin-brainstorm | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 |

## Pruebas automáticas (2026-12-15)
96 pruebas en los 10 archivos `plugins/miniale/scripts/test_*.py`; las 96 pasan en Linux (sin probar en Windows):
guardia_secretos 28, modo 13, guardia_commit 12, gold_rules 9, evals 8, agentes 7, estilo 7, skills 5, evals_script 4,
instalar 3.

## Gráficas del README
`docs/img/results.png` y `length.png` (y sus versiones `.es.png`) se dibujan con los números de este documento: la de
«con y sin» con la tabla de la medición del 2026-12-15 y la de largo con la tabla de «Cuánto falla una respuesta».
Los † de la gráfica marcan los dos casos cuyas reglas y revisiones se ajustaron después de un primer intento.
