# Skills para o netPA

Um marketplace de skills para Claude Code, Cowork, Codex, GitHub Copilot e Gemini CLI
que facilitam certas operações no netPA da Universidade Lusófona.
Instala-se uma vez e ficam disponíveis todas as skills podendo ser facilmente atualizáveis.

## Skills

- **[preencher-sumarios](skills/preencher-sumarios/README.md)**: prepara, lança e
  confere os sumários semanais.
- **[pautas-alunos](skills/pautas-alunos/README.md)**: exporta os alunos inscritos e
  preenche as notas nas pautas.

Cada skill tem a sua página, com exemplos de uso, configuração própria e
limitações.

## Instalar

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin marketplace add ULHT-DEISI/lusofona-netpa-skills
claude plugin install lusofona-netpa-skills@lusofona-netpa-skills
```

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add ULHT-DEISI/lusofona-netpa-skills
codex plugin add lusofona-netpa-skills@lusofona-netpa-skills
```

</details>

<details>
<summary><strong>GitHub Copilot</strong> (CLI)</summary>

```bash
copilot plugin marketplace add ULHT-DEISI/lusofona-netpa-skills
copilot plugin install lusofona-netpa-skills@lusofona-netpa-skills
```

Ou só uma skill, só na pasta da cadeira:

```bash
gh skill install ULHT-DEISI/lusofona-netpa-skills <skill>
```

</details>

<details>
<summary><strong>Gemini CLI</strong></summary>

Uma skill de cada vez:

```bash
gemini skills install https://github.com/ULHT-DEISI/lusofona-netpa-skills.git --path skills/<skill>
```

</details>

<details>
<summary><strong>Qualquer outro agente</strong> (Cursor, OpenCode, Windsurf, ...)</summary>

```bash
npx skills@latest add ULHT-DEISI/lusofona-netpa-skills -a <agente>
```

Sem `-a`, o instalador pergunta para que agentes instalar. Precisa de Node.js.

</details>

Precisa de Python 3.11 ou mais recente. Os scripts só usam a biblioteca standard.

## Atualizar

Uma atualização traz as correções e também as skills novas. Depois de atualizar,
reinicie o agente.

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin marketplace update lusofona-netpa-skills
claude plugin update lusofona-netpa-skills@lusofona-netpa-skills
```

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace upgrade lusofona-netpa-skills
codex plugin add lusofona-netpa-skills@lusofona-netpa-skills
```

</details>

<details>
<summary><strong>GitHub Copilot</strong> (CLI)</summary>

```bash
copilot plugin marketplace update lusofona-netpa-skills
copilot plugin update lusofona-netpa-skills@lusofona-netpa-skills
```

Se instalou com `gh skill install`:

```bash
gh skill update --all
```

Skills novas não vêm com o `update`: instale-as com `gh skill install`.

</details>

<details>
<summary><strong>Gemini CLI</strong></summary>

Volte a correr o `gemini skills install` de cada skill.

</details>

<details>
<summary><strong>Qualquer outro agente</strong> (instalado com <code>npx skills</code>)</summary>

```bash
npx skills@latest update
```

Skills novas não vêm com o `update`: volte a correr o `npx skills@latest add`.

</details>

## Configurar (uma vez)

### 1. `netpa.toml`

Copie [`netpa.exemplo.toml`](partilhado/netpa.exemplo.toml) para a pasta da cadeira
com o nome `netpa.toml` e mude (ou peça ao agente que o crie). Todas as skills usam
o mesmo ficheiro:

| Campo | O que pôr |
|---|---|
| `user` | o seu utilizador do netPA |
| `ano_letivo` | o ano letivo no formato do netPA, por exemplo `"202627"` |
| `uc` | o código da UC (o número entre parênteses no netPA); várias: `[7337, 7556]` |
| `semestre` | `"S1"` ou `"S2"` |

Que campos são obrigatórios depende da skill: veja a página de cada uma.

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

### 3. Cada skill

Algumas skills têm configuração própria (por exemplo, o estilo dos sumários): veja
a página de cada uma.

## Limitações comuns

- Os scripts usam as páginas internas do netPA, não uma API oficial. Uma
  atualização do netPA pode estragá-los.
- Correr os scripts pode terminar a sessão do netPA aberta no browser.

## Desenvolvimento

O código de ligação ao netPA é comum a todas as skills. A fonte está em
[`partilhado/netpa.py`](partilhado/netpa.py); cada skill tem uma cópia em
`scripts/netpa.py`, porque os instaladores só copiam a pasta da skill. Depois de
mudar `partilhado/netpa.py`, corra:

```bash
python3 partilhado/sincronizar.py
```

O CI falha se as cópias estiverem desatualizadas.

Para publicar uma versão nova, suba o `version` em
[`.claude-plugin/plugin.json`](.claude-plugin/plugin.json): os comandos de
`plugin update` só veem uma atualização quando a versão muda.

### Acrescentar uma skill

1. Crie `skills/<nome>/` com:
   - `SKILL.md`: as instruções para o agente (em inglês), com `name` e
     `description` no cabeçalho;
   - `README.md`: a página para quem usa (o que faz, como pedir, configuração
     própria, ficheiros, limitações);
   - `agents/openai.yaml`: nome e descrição curta para o Codex.
2. Corra `python3 partilhado/sincronizar.py` para copiar o código comum.
3. Acrescente uma linha à lista de [Skills](#skills), com link para o `README.md`
   da skill.

O CI falha se uma skill não tiver `README.md` ou não estiver na lista.

## Licença

MIT - ver [LICENSE](LICENSE).
