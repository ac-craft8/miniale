# Gold Rules de ac, por capas

Fuente: cabecera de `blimseyBot/bots/grid.py`, rama `v098-newest-coins` (31 reglas de validación y 13 de edición, en
palabras de ac), más lo que ac agregó el 2026-12-03 («siempre mantener un changelog»; si el código usa APIs, registrar
cuánto se usa cada una) y el 2026-12-11 («que no comparta información confidencial»: regla A-CF). Repartidas por capas
el 2026-12-03 (ac eligió la opción a: por capas).

- `capa_a.md` **A · todo repo** (con código o sin él): se cumple en cada cambio de cualquier repo.
- `capa_b.md` **B · código** (cualquier programa): se suma a A cuando el cambio toca código.
- `capa_c.md` **C · blimsey** (solo el repo blimsey/blimseyBot): datos para un futuro pack; NUNCA se carga en otro repo.

Cómo se usan: la skill `miniale:gold-rules` (`skills/gold-rules/SKILL.md`) lee A siempre, B si se toca código y C solo
dentro de blimsey. Cada regla conserva su número de origen para mapearla de vuelta: `B26 (oro 26)` es la regla 26,
`A-E4 (oro E4)` la regla de edición E4. Una regla con texto generalizado lleva entre paréntesis la redacción de blimsey;
el texto original completo de esas reglas vive en `capa_c.md`.

Calificación (como en blimsey): cada regla ✅ / ❌ / -- con fecha `yyyy-mm-dd`. Se hace siempre, pero en el chat no
salen números de regla ni marcas: lo que falle se dice en palabras llanas, salvo que el usuario pida los números.
Comprobación mecánica: A-CF la cuida
`scripts/guardia_secretos.py` al hacer commit (solo llaves, contraseñas y archivos .env; correos y datos personales van
solo en el texto de la regla); las demás, aún no (siguiente paso, tras la revisión de ac).
