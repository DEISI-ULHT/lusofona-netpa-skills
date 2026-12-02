# netpa-sumarios

Skills para Claude Code, Cowork, Codex, GitHub Copilot e Gemini CLI que tratam do
netPA da Universidade Lusófona a partir da pasta de cada cadeira:

- **`preencher-sumarios`**: prepara e lança os sumários semanais.
- **`pautas-alunos`**: exporta os alunos inscritos e preenche as notas nas pautas.

## Sumários

Na pasta de uma cadeira, basta dizer **"preenche os sumários"**. O agente:
1. vê no netPA que aulas estão por lançar;
2. escreve os sumários (teóricas e práticas) a partir dos materiais da cadeira:
   plano, slides, fichas;
3. mostra-os e **só lança depois de dizer que sim**;
4. confirma no netPA que ficaram lançados.

Também pode perguntar **"que sumários já lancei?"** ou **"que sumários faltam?"**:
o agente mostra as aulas lançadas, com o título de cada sumário, e as que faltam.

## Pautas e alunos

Na pasta de uma cadeira, peça por exemplo:

- **"exporta os alunos inscritos de época normal"**: o agente grava um CSV
  `numero;nome;turma` com os inscritos nas pautas das turmas teóricas.
- **"lança estas notas de 2ª época"**: com um CSV `numero;nota` (nota de 0 a 20,
  `reprovado` ou `sem elementos`), ou com as notas noutro formato, que o agente
  converte. O agente mostra o que vai preencher, avisa de alunos com nota que não
  estão inscritos e de inscritos sem nota, e **só preenche depois de dizer que sim**.

As notas ficam **só preenchidas**: para ficarem lançadas, abra a pauta no netPA,
confira e carregue em Lançar. Épocas: `FF` (final de frequência), `2E` (2ª época,
melhoria e recurso) e `EE` (época especial).

## Instalar

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin marketplace add parroz/netpa-sumarios
claude plugin install netpa-sumarios@netpa-sumarios
```

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add parroz/netpa-sumarios
codex plugin add netpa-sumarios@netpa-sumarios
```

</details>

<details>
<summary><strong>GitHub Copilot</strong> (CLI)</summary>

```bash
copilot plugin marketplace add parroz/netpa-sumarios
copilot plugin install netpa-sumarios@netpa-sumarios
```

Ou, só na pasta da cadeira:

```bash
gh skill install parroz/netpa-sumarios preencher-sumarios
gh skill install parroz/netpa-sumarios pautas-alunos
```

</details>

<details>
<summary><strong>Gemini CLI</strong></summary>

```bash
gemini skills install https://github.com/parroz/netpa-sumarios.git --path skills/preencher-sumarios
gemini skills install https://github.com/parroz/netpa-sumarios.git --path skills/pautas-alunos
```

Para atualizar, volte a correr o comando.

</details>

Precisa de Python 3.11 ou mais recente. Os scripts só usam a biblioteca standard.

## Configurar (uma vez)

### 1. `netpa.toml`

Copie [`netpa.exemplo.toml`](partilhado/netpa.exemplo.toml) para a pasta da cadeira
com o nome `netpa.toml` e mude (ou peça ao agente que o crie). As duas skills usam
o mesmo ficheiro:

| Campo | O que pôr |
|---|---|
| `user` | o seu utilizador do netPA |
| `ano_letivo` | o ano letivo no formato do netPA, por exemplo `"202627"` |
| `uc` | o código da UC (o número entre parênteses no netPA); várias: `[7337, 7556]`. Nos sumários é opcional (sem ele, vê todas as cadeiras); nas pautas é obrigatório |
| `semestre` | opcional, só para as pautas: `"S1"` ou `"S2"` (sem ele, procura nos dois) |

O ficheiro também pode ficar numa pasta acima de todas as cadeiras, ou em
`~/.config/netpa/netpa.toml`.

### 2. Password

**No Mac**, guarde-a no Keychain, no seu terminal (pede a password sem a mostrar):

```bash
security add-generic-password -s netpa -a <seu-utilizador> -w
```

**No Cowork** (sem Keychain), escreva `password = "..."` no `netpa.toml`. Nesse
caso a pasta não pode estar partilhada nem no git. Nunca dê a password ao agente
no chat.

O Cowork tem de ter acesso à rede para `secretaria.virtual.ensinolusofona.pt`.

### 3. O seu estilo (opcional, recomendado)

Copie [`estilo.exemplo.md`](skills/preencher-sumarios/assets/estilo.exemplo.md) para a pasta da cadeira como
`sumarios/estilo.md` e ponha lá alguns sumários que já lançou e notas sobre as
suas turmas. O agente segue esse estilo. Sem ele, usa regras genéricas.

## Onde ficam as coisas

```
<pasta da cadeira>/
├── netpa.toml            # configuração pessoal (não partilhar, fora do git)
├── sumarios/
│   ├── estilo.md         # o seu estilo e notas das turmas
│   └── 2026-10-05.toml   # um ficheiro por semana: o registo do que foi lançado
├── alunosInscritos-202627-S1-7337-FF.csv   # inscritos exportados (dados pessoais)
└── notas-FF.csv          # notas a preencher: numero;nota (dados pessoais)
```

## Limitações

- Aulas em **Faltou** (fora de prazo) não podem ser lançadas pela web: é preciso
  pedir extensão no netPA ou lançar pela app móvel.
- Se o netPA tiver 0 inscritos numa turma, recusa as presenças por defeito; o
  agente pergunta quantos alunos estiveram.
- As pautas têm de ser criadas no browser antes de exportar inscritos ou
  preencher notas ("Criar" na coluna Ação da lista de Pautas).
- As notas ficam só preenchidas; o lançamento da pauta é sempre feito no browser.
- Os scripts usam as páginas internas do netPA, não uma API oficial. Uma
  atualização do netPA pode estragá-los.
- Correr os scripts pode terminar a sessão do netPA aberta no browser.

## Desenvolvimento

O código de ligação ao netPA e o modelo de `netpa.toml` são comuns às duas
skills. A fonte está em [`partilhado/`](partilhado/); cada skill tem uma cópia
(`scripts/netpa.py`, `assets/netpa.exemplo.toml`), porque os instaladores só
copiam a pasta da skill. Depois de mudar um ficheiro em `partilhado/`, corra:

```bash
python3 partilhado/sincronizar.py
```

O CI falha se as cópias estiverem desatualizadas.

## Licença

MIT - ver [LICENSE](LICENSE).
