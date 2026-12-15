---
name: pautas-alunos
description: Exports the students enrolled in a class and fills in their grades in the netPA pautas (grade sheets), Universidade Lusófona's academic system, for the class this project belongs to. Use when the user wants the list of enrolled students ("exporta os alunos inscritos", "quem está inscrito?", "export the enrolled students"), wants to load or post grades ("lança as notas", "preenche a pauta", "carrega as notas no netPA", "upload the grades"), or asks about the pautas of a época (final de frequência, 2ª época, recurso, melhoria, época especial).
---

# Pautas e alunos no netPA

List the pautas of this class, export the enrolled students, and fill in grades. The netPA work is done by a bundled
script; your job is to pick the right UC, semester and época, translate between the user's files and the script's, get
the user's approval, and run it.

Everything this skill needs ships in its own folder, the one that contains this `SKILL.md`: `scripts/pautas.py`, with
`scripts/netpa.py`, the netPA connection.

Run the script from the project folder, so it finds the user's `netpa.toml` there, calling it by its absolute path:
`python3 <skill folder>/scripts/pautas.py`. Write the real path into each command; don't rely on a shell variable from
an earlier command.

## Formats

The user's files have no fixed format. Grades may come as a CSV with any columns and separator, a spreadsheet, a Moodle
or Drop Project export, a PDF, or a list in chat; the enrolled students may be wanted as CSV, a spreadsheet, Markdown,
or anything else. The script, on the other hand, only reads and writes JSON (described below). Your job is to translate
between the two:

- **Convert with code, not by retyping.** When the data is in a file, write a short script that reads it and writes the
  JSON (or reads the script's JSON and writes the user's format). Retyping a list of students invites transcription
  errors. Only type the data yourself when it came as a short list in chat.
- **Match the user's format when there is one.** Writing into an existing file (e.g. their class spreadsheet), keep its
  columns, separator, encoding and header. Otherwise, use what they asked for. If they didn't say, ask which format and
  columns they want.
- **Never guess a mapping.** If it's not clear which column holds the student number or the grade, or how a value maps
  to a grade (decimals, letter grades, "F", blank cells), ask before writing the JSON.
- Intermediate JSON files are working files: put them in the project folder and delete them when done, unless the user
  wants to keep them.

## Hard rules

- **Never fill in grades without explicit approval in chat** of the plan shown by `--simular`. Run with `--confirmar`
  only after the user says yes to that plan. Changed grades mean a new `--simular` and a new yes.
- **The script only fills in grades; it never launches (lança) the pauta.** After filling in, tell the user to open the
  pauta in netPA, check it, and press Lançar themselves. Never claim the grades are launched.
- **Never read, print, cat or quote `netpa.toml`**: it holds the user's password. Only check that it exists (`ls`).
  Never put the password on a command line.
- Student lists and grades are personal data. Keep them in the project folder, don't paste whole lists in chat unless
  asked, and if the project is a git repo, suggest keeping those files out of it (`.gitignore`).

## Workflow

### 1. Check setup

Look for `netpa.toml` in the project folder (or a parent). If it's missing, ask the user for the values and write
`netpa.toml` in the project folder (or in a parent folder shared by all the user's classes) with these fields:

```toml
user = "pXXXX"          # netPA user: the institutional e-mail without @ulusofona.pt
ano_letivo = "202627"   # 2026/27 -> "202627"
uc = 7337               # the UC code, the number in parentheses in netPA; several: [7337, 7556]
semestre = "S1"         # optional: "S1" or "S2"; without it, both are searched
```

Never write the password. If the project is a git repo and `netpa.toml` isn't ignored, add it to
`.gitignore`.

The password:

- **On the user's Mac** (any local agent): leave `password` out of `netpa.toml`; the script reads it from the macOS
  Keychain (service `netpa`). If the Keychain has no entry, the script fails at login. Ask the user to run
  `security add-generic-password -s netpa -a <user> -w` in their own terminal.
- **Cowork (sandbox, no Keychain):** the user writes `password = "..."` into `netpa.toml` themselves; never take it in
  chat.

If `netpa.toml` has no `uc`, pass `--uc <code>` (several: `--uc 7337,7556`). Without `semestre`, the script looks in S1
and S2.

### 2. Pick the época

Every command needs `--epoca`:

- `FF`: final de frequência (época normal)
- `2E`: 2ª época, which also covers melhoria and época de recurso
- `EE`: época especial

If the user doesn't say which, ask. Don't guess from the date.

By default only theory turmas (`T*`) are used, because the pautas live there. Use `--turmas` to change that (e.g.
`--turmas "TD01*"`).

### 3. Run what the user asked for

**List the pautas** (which exist, how many students each):

```bash
python3 <skill folder>/scripts/pautas.py listar --epoca FF
```

**Export the enrolled students**: the script writes them to a JSON file:

```bash
python3 <skill folder>/scripts/pautas.py inscritos --epoca FF --saida inscritos.json
```

```json
{
  "ano_letivo": "202627",
  "epoca": "FF",
  "alunos": [
    {
      "numero": "22204080",
      "nome": "...",
      "turma": "T01",
      "curso": "...",
      "externo": false,
      "uc": "7337",
      "semestre": "S1",
      "pauta": "1-99 - Final Frequência"
    }
  ]
}
```

`externo` marks students from outside the Lusófona (no course there). Then convert to what the user asked for (see
"Formats"), with only the fields they want. Report the count and the file path. Show the list only if asked.

**Fill in grades**: see step 4.

If the script says a pauta hasn't been created yet, tell the user to create it in the browser (in the UC's list of
Pautas, "Criar" in the Ação column), then run again. The script can't create pautas.

### 4. Fill in grades

Convert the user's grades (see "Formats") into a JSON list, one object per student, e.g. `notas-FF.json`:

```json
[
  {
    "numero": "22204080",
    "nota": 14
  },
  {
    "numero": "22402961",
    "nota": "reprovado"
  },
  {
    "numero": "22501165",
    "nota": "sem elementos"
  }
]
```

- `nota` is an integer 0 to 20, `"reprovado"` (filled in as 7), or `"sem elementos"`.
- Students without any assessment should **not** be in the list: they stay "inscrito sem avaliação". Don't add them as
  `"sem elementos"` unless the user asks.
- Round only as the user says; if grades have decimals and no rule was given, ask.

Simulate:

```bash
python3 <skill folder>/scripts/pautas.py notas notas-FF.json --epoca FF --simular
```

Show the user, compactly: how many grades will be filled in, the approved/failed/sem elementos summary, and every
warning, especially:

- students with a grade who are **not enrolled** in these pautas (they are skipped; often a wrong número, the wrong
  época, or a student in another UC);
- enrolled students **with no grade** (they stay as they are in netPA; ask the user whether that's expected).

Ask for a yes or for corrections. Only after an explicit yes:

```bash
python3 <skill folder>/scripts/pautas.py notas notas-FF.json --epoca FF --confirmar
```

The script prints `✓`/`✗` per student. Report the result as-is, then remind the user that the grades are only filled in:
they still have to open the pauta in netPA, check it and press Lançar. If any `✗`, tell the user to check those students
in the browser; do not retry blindly.

## Errors

**"Login falhou"**: the user or password in `netpa.toml` is wrong, or the password was changed. Ask the user to fix it
themselves. Never ask for the password in chat.

**"Não consegui ligar ao netPA"**: the sandbox has no network access to `secretaria.virtual.ensinolusofona.pt`. Tell the
user that domain has to be allowed in the app's network settings for Cowork, then try again. Do not try other hosts.

**"Estas pautas ainda não foram abertas"**: netPA only gives a pauta its code after the teacher creates it. Tell the
user to open the UC's list of Pautas in the browser and press "Criar" in the Ação column for each pauta listed, then run
again.

**"Não há pautas de ..."**: wrong UC code, semester or época, or the pautas for that época don't exist yet (e.g. 2ª
época before the season opens). Check with the user; try without `semestre` so both are searched.

**"Alunos inscritos em mais do que uma destas pautas"**: with `2E`, a student can be in the 2ª época and in the melhoria
or recurso pauta at the same time. Narrow it down with `--turmas`, or split the grades file by época.

**`✗` for a student**: netPA refused that grade (e.g. the pauta was already launched, or the student's situation
changed). Tell the user to check that student in the browser. Do not repeat blindly.

**User logged out of netPA in the browser**: running the script seems to end the user's browser session (netPA probably
allows one session per user). This is harmless. Mention it if the user is working in netPA at the same time.

### How the script talks to netPA (for debugging)

Base `https://secretaria.virtual.ensinolusofona.pt/netpa/`:

- login: POST `ajax?stage=loginstage` (`_user`, `_pass`, `_formsubmitstage=loginstage`, `_formsubmitname=login`,
  `ajax_mode=true`)
- pautas: GET `ajax/escolherpauta/list?selecteditem=<ano>-<S1|S2>-<uc>&page=1&start=0&limit=-1`. Each row has
  `descAvaliaCaoCalc` (época, e.g. `1-99 - Final Frequência`, `2ª Época`, `4-99 - Melhoria`, `15-99 - Época de Recurso`,
  `26-99 - Época Especial`), `codeTurma`, and `codePauta` only once the pauta was created.
- students: GET `ajax/lancarnotas/alunosPauta?codePauta=<code>&page=1&start=0&limit=-1`. Each row has `id` (internal id
  in this pauta), `id_codeAluno` (número), `alunos_individuo_nome`, `cursoCalc`, `id_codeCurso` (`630` = external
  student).
- fill in a grade: PUT `ajax/lancarnotas/alunosPauta/<id>?codePauta=<code>` with JSON
  `{"numberNota": N, "dateNota": "dd/mm/yyyy", "altPeloDoc": "D", "id": "<id>"}`. Approved (N >= 10) adds
  `tableStatus_codeStatus: "2"`, `tableStaepo_codeStaEpo: "3"`. Sem elementos sends no `numberNota`, with
  `tableStatus_codeStatus: "11"`, `tableStaepo_codeStaEpo: "12"`.
