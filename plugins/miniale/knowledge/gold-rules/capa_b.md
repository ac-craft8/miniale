# Capa B · código

Se suma a la capa A cuando el cambio toca código (cualquier programa). Texto de ac (cabecera de blimsey `grid.py`),
generalizado solo donde nombraba rutas o nombres de blimsey. Calificación: ✅ / ❌ / -- con fecha yyyy-mm-dd.

## Validación (cada programa)
- B1 (oro 1): Every line is 79 characters or less
- B2 (oro 2): One mission: one task, one sentence in "Mission"
- B3 (oro 3): One cycle; title says: one-shot (exits) or daemon
- B4 (oro 4): 100% importable: import writes, opens, starts nothing
- B6 (oro 6): Fresh start: RAM is disposable; what lasts is a file
- B10 (oro 10): Own JSON-lines log; nothing important only in print
- B11 (oro 11): No silent exits: every exit leaves a final log line with why (blimsey: a run_end)
- B12 (oro 12): Exit 0 = finished by itself; 1 = failed or stopped
- B13 (oro 13): Production outputs stay bounded; archive/ is exempt
- B14 (oro 14): Output folders are created before the first write
- B15 (oro 15): API errors never silent: provider, op, status; no keys
- B16 (oro 16): A smoke test exists, runs offline, PASS (blimsey: --smoke-test)
- B17 (oro 17): Comments and docstrings in English
- B18 (oro 18): Official header: sections in order, matches the code
- B21 (oro 21): Every def has a one-line explanation (docstring)
- B23 (oro 23): A script has at most 1500 lines
- B25 (oro 25): No swallowed exceptions: each one leaves a log line
- B26 (oro 26): API use is appended to a file
  (ac 2026-12-03: if code uses APIs, log how much each one is used so it can be monitored; goes with B15)
- B27 (oro 27): RAM stays bounded: every cache has a cap or clears
- B28 (oro 28): Outputs are written once per cycle, only on change
- B29 (oro 29): Read first, write least: a quiet cycle writes nothing
- B30 (oro 30): No output or archive name is ever used twice
- B31 (oro 31): Power-cut safe: a file is written to a temp file and renamed; a job of several steps leaves a .lock
  checkpoint (deleted when done) and resumes from it; an unreadable file or a missing checkpoint means start again from
  the source

## Edición que toca código (un diff de solo comentarios se salta estas tres)
- B-E8 (oro E8): Isolated PoC first, never on live state, secrets or production data (blimsey: seats/, wallets, data/)
- B-E9 (oro E9): Tests: compile + import, smoke, unit, integration, regression; performance too for a daemon; mutants
  must die where a harness exists
- B-E12 (oro E12): Restart the process (with the repo's own restart recipe); a one-shot picks up the new file on its
  next pass
