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

## Con y sin miniale (2026-12-10 y 2026-12-11)
`scripts/evals.py` con `claude plugin eval`: cada caso corre 3 veces con miniale y 3 sin él; los jueces votan 3 veces
por respuesta. Puntaje de 0 a 1 = parte de las corridas que pasan.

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

Después de ajustar las reglas 1 y 11 y los revisadores (2026-12-11), una corrida más por caso:

| Caso | Con | Sin | Δ |
| :- | -: | -: | -: |
| delega-fondo | 1.00 | 0.00 | **+1.00** |
| corto-es | 0.80 | 0.40 | +0.40 |
