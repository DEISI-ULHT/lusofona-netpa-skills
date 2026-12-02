# Problemas comuns

**"Login falhou"**: the user or password in `netpa.toml` is wrong, or the password was changed. Ask the user to fix it themselves. Never ask for the password in chat.

**"Não consegui ligar ao netPA"**: the sandbox has no network access to `secretaria.virtual.ensinolusofona.pt`. Tell the user that domain has to be allowed in the app's network settings for Cowork, then try again. Do not try other hosts.

**"Estas pautas ainda não foram abertas"**: netPA only gives a pauta its code after the teacher creates it. Tell the user to open the UC's list of Pautas in the browser and press "Criar" in the Ação column for each pauta listed, then run again.

**"Não há pautas de ..."**: wrong UC code, semester or época, or the pautas for that época don't exist yet (e.g. 2ª época before the season opens). Check with the user; try without `semestre` so both are searched.

**"Alunos inscritos em mais do que uma destas pautas"**: with `2E`, a student can be in the 2ª época and in the melhoria or recurso pauta at the same time. Narrow it down with `--turmas`, or split the grades file by época.

**`✗` for a student**: netPA refused that grade (e.g. the pauta was already launched, or the student's situation changed). Tell the user to check that student in the browser. Do not repeat blindly.

**User logged out of netPA in the browser**: running the script seems to end the user's browser session (netPA probably allows one session per user). This is harmless. Mention it if the user is working in netPA at the same time.

## How the script talks to netPA (for debugging)

Base `https://secretaria.virtual.ensinolusofona.pt/netpa/`:
- login: POST `ajax?stage=loginstage` (`_user`, `_pass`, `_formsubmitstage=loginstage`, `_formsubmitname=login`, `ajax_mode=true`)
- pautas: GET `ajax/escolherpauta/list?selecteditem=<ano>-<S1|S2>-<uc>&page=1&start=0&limit=-1`. Each row has `descAvaliaCaoCalc` (época, e.g. `1-99 - Final Frequência`, `2ª Época`, `4-99 - Melhoria`, `15-99 - Época de Recurso`, `26-99 - Época Especial`), `codeTurma`, and `codePauta` only once the pauta was created.
- students: GET `ajax/lancarnotas/alunosPauta?codePauta=<code>&page=1&start=0&limit=-1`. Each row has `id` (internal id in this pauta), `id_codeAluno` (número), `alunos_individuo_nome`, `cursoCalc`, `id_codeCurso` (`630` = external student).
- fill in a grade: PUT `ajax/lancarnotas/alunosPauta/<id>?codePauta=<code>` with JSON `{"numberNota": N, "dateNota": "dd/mm/yyyy", "altPeloDoc": "D", "id": "<id>"}`. Approved (N >= 10) adds `tableStatus_codeStatus: "2"`, `tableStaepo_codeStaEpo: "3"`. Sem elementos sends no `numberNota`, with `tableStatus_codeStatus: "11"`, `tableStaepo_codeStaEpo: "12"`.
