# Capa C · blimsey

Solo para el repo blimsey/blimseyBot: datos para un futuro pack (`packs/miniale-blimsey`). NUNCA se carga en otro repo.
Texto de ac tal cual (cabecera de `blimseyBot/bots/grid.py`, rama v098-newest-coins). Calificación: ✅ / ❌ / -- con
fecha yyyy-mm-dd.

- C-Meta (oro Goal): Goal (blimsey only): run on a Raspberry Pi, very fast and stable. We handle crypto. Philosophy: the
  fewest outputs possible; use the program's own log; if some data grows, it gets its own file then (not before).

## Validación
- C5 (oro 5): 100% independent: imports no other program of the repo
- C7 (oro 7): No fsync
- C8 (oro 8): Owns its outputs: only this script writes them
- C9 (oro 9): Shared files are named in docs/seats_contract.md
- C19 (oro 19): docs/<file>_readme.md exists and is current
- C20 (oro 20): data/ holds only its own log, plus archive/ and mints/
- C22 (oro 22): README.md section of this program is current
- C24 (oro 24): Smoke test lives in docs/st/, not in the program

## Edición
- C-E5 (oro E5): datetime.utcnow() stays as is
- C-E10 (oro E10): Run the file's test matrix (EDITING_MANUAL section 2)

## Texto original de blimsey de las reglas generalizadas en A y B
- C-E8 (blimsey, de oro E8): Isolated PoC first, never on seats/, wallets or data/
- C-E12 (blimsey, de oro E12): Restart the process (EDITING_MANUAL 1.5); a one-shot picks up the new file on its next
  pass
- C-E13 (blimsey, de oro E13): Update docs/<file>_readme.md, README.md and CHANGELOG.md
- C-E7 (blimsey, de oro E7): When done, re-grade the validation rules above (Pass and Date)
- C-B11 (blimsey, de oro 11): No silent exits: every exit leaves a run_end with why
- C-B16 (blimsey, de oro 16): --smoke-test exists, runs offline, PASS

## Nota de ac (no es Gold Rule)
Memoria de blimsey: vive en Jarvis (`~/memorias/blimsey/`); léela al trabajar en blimsey y actualízala ahí, sin
copiarla desde ni hacia blimsey. (Traída de la tarjeta de Jarvis, commit c390a1b.)
