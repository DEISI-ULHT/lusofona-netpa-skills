# preencher-sumarios

Prepara, lança e confere os sumários semanais no netPA.

## Como usar

Na pasta de uma cadeira, basta dizer **"preenche os sumários"**. O agente:

1. vê no netPA que aulas estão por lançar;
2. escreve os sumários (teóricas e práticas) a partir dos materiais da cadeira:
   plano, slides, fichas;
3. mostra-os e **só lança depois de dizer que sim**;
4. confirma no netPA que ficaram lançados.

Também pode perguntar **"que sumários já lancei?"** ou **"que sumários faltam?"**:
o agente mostra as aulas lançadas, com o título de cada sumário, e as que faltam.

## Configurar

Além do [`netpa.toml` e da password](../../README.md#configurar-uma-vez), comuns a
todas as skills:

- **`uc`** é opcional: sem ele, o agente vê todas as cadeiras.
- **O seu estilo** (opcional, recomendado): copie
  [`estilo.exemplo.md`](assets/estilo.exemplo.md) para a pasta da cadeira como
  `sumarios/estilo.md` e ponha lá alguns sumários que já lançou e notas sobre as
  suas turmas. O agente segue esse estilo. Sem ele, usa regras genéricas.

## Onde ficam as coisas

```
<pasta da cadeira>/
├── netpa.toml            # configuração pessoal (não partilhar, fora do git)
└── sumarios/
    ├── estilo.md         # o seu estilo e notas das turmas
    └── 2026-10-05.toml   # um ficheiro por semana: o registo do que foi lançado
```

## Limitações

- Aulas em **Faltou** (fora de prazo) não podem ser lançadas pela web: é preciso
  pedir extensão no netPA ou lançar pela app móvel. O agente pode escrever o
  texto para colar lá.
- Se o netPA tiver 0 inscritos numa turma, recusa as presenças por defeito; o
  agente pergunta quantos alunos estiveram.
