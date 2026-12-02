---
name: pautas-alunos
description: Exports the students enrolled in a class and fills in their grades in the netPA pautas (grade sheets), Universidade Lusófona's academic system, for the class this project belongs to. Use when the user wants the list of enrolled students ("exporta os alunos inscritos", "quem está inscrito?", "export the enrolled students"), wants to load or post grades ("lança as notas", "preenche a pauta", "carrega as notas no netPA", "upload the grades"), or asks about the pautas of a época (final de frequência, 2ª época, recurso, melhoria, época especial).
---

# Pautas e alunos no netPA

List the pautas of this class, export the enrolled students, and fill in grades from a CSV. The netPA work is done by a bundled script; your job is to pick the right UC, semester and época, prepare the grades file, get the user's approval, and run it.

Everything this skill needs ships in its own folder, the one that contains this `SKILL.md`: `scripts/pautas.py` (with `scripts/netpa.py`, the netPA connection), `assets/` (templates for the user) and `references/` (your notes). Paths below are relative to that folder.

Run the script from the project folder, so it finds the user's `netpa.toml` there, calling it by its absolute path: `python3 <skill folder>/scripts/pautas.py`. Write the real path into each command; don't rely on a shell variable from an earlier command.

## Hard rules

- **Never fill in grades without explicit approval in chat** of the plan shown by `--simular`. Run with `--confirmar` only after the user says yes to that plan. A changed grades file means a new `--simular` and a new yes.
- **The script only fills in grades; it never launches (lança) the pauta.** After filling in, tell the user to open the pauta in netPA, check it, and press Lançar themselves. Never claim the grades are launched.
- **Never read, print, cat or quote `netpa.toml`**: it holds the user's password. Only check that it exists (`ls`). Never put the password on a command line.
- Student lists and grades are personal data. Keep them in the project folder, don't paste whole lists in chat unless asked, and if the project is a git repo, suggest keeping the CSVs out of it (`.gitignore`).

## Workflow

### 1. Check setup

Look for `netpa.toml` in the project folder (or a parent). If it's missing, stop and explain the one-time setup: copy `assets/netpa.exemplo.toml` into the project folder as `netpa.toml` and fill in `user`, `ano_letivo`, `uc` (the UC code, the number in parentheses in netPA) and, optionally, `semestre` (`"S1"` or `"S2"`). You may write these yourself if the user tells you; never write the password. If the project is a git repo and `netpa.toml` isn't ignored, add it to `.gitignore`.

The password:
- **On the user's Mac** (any local agent): leave `password` out of `netpa.toml`; the script reads it from the macOS Keychain (service `netpa`). If the Keychain has no entry, the script fails at login. Ask the user to run `security add-generic-password -s netpa -a <user> -w` in their own terminal.
- **Cowork (sandbox, no Keychain):** the user writes `password = "..."` into `netpa.toml` themselves; never take it in chat.

If `netpa.toml` has no `uc`, pass `--uc <code>` (several: `--uc 7337,7556`). Without `semestre`, the script looks in S1 and S2.

### 2. Pick the época

Every command needs `--epoca`:
- `FF`: final de frequência (época normal)
- `2E`: 2ª época, which also covers melhoria and época de recurso
- `EE`: época especial

If the user doesn't say which, ask. Don't guess from the date.

By default only theory turmas (`T*`) are used, because the pautas live there. Use `--turmas` to change that (e.g. `--turmas "TD01*"`).

### 3. Run what the user asked for

**List the pautas** (which exist, how many students each):

```bash
python3 <skill folder>/scripts/pautas.py listar --epoca FF
```

**Export the enrolled students** to a CSV (`numero;nome;turma`, no header). The default name is `alunosInscritos-<ano>-<semestre>-<uc>-<época>.csv` in the project folder; `--csv <file>` to choose another:

```bash
python3 <skill folder>/scripts/pautas.py inscritos --epoca FF
```

Report the count and the file path. Show the list only if asked.

**Fill in grades**: see step 4.

If the script says a pauta hasn't been created yet, tell the user to create it in the browser (in the UC's list of Pautas, "Criar" in the Ação column), then run again. The script can't create pautas.

### 4. Fill in grades

The grades file is a CSV with one student per line, `numero;nota`, no header needed:

```
22204080;14
22402961;reprovado
22501165;sem elementos
```

- `nota` is an integer 0 to 20, `reprovado` (filled in as 7), or `sem elementos`.
- Students without any assessment should **not** be in the file: they stay "inscrito sem avaliação". Don't add them as `sem elementos` unless the user asks.
- If the user gives you grades in another form (a Moodle export, a spreadsheet, a list in chat), build this file in the project folder, e.g. `notas-<época>.csv`. Round only as the user says; if grades have decimals and no rule was given, ask.

Simulate:

```bash
python3 <skill folder>/scripts/pautas.py notas notas-FF.csv --epoca FF --simular
```

Show the user, compactly: how many grades will be filled in, the approved/failed/sem elementos summary, and every warning, especially:
- students with a grade who are **not enrolled** in these pautas (they are skipped; often a wrong número, the wrong época, or a student in another UC);
- enrolled students **with no grade** in the file (they stay as they are in netPA; ask the user whether that's expected).

Ask for a yes or for corrections. Only after an explicit yes:

```bash
python3 <skill folder>/scripts/pautas.py notas notas-FF.csv --epoca FF --confirmar
```

The script prints `✓`/`✗` per student. Report the result as-is, then remind the user that the grades are only filled in: they still have to open the pauta in netPA, check it and press Lançar. If any `✗`, tell the user to check those students in the browser; do not retry blindly.

## Errors

See `references/problemas.md` for login failures, network errors, pautas not created, and netPA changes.
