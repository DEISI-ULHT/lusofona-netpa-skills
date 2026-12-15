# pautas-alunos

Exporta os alunos inscritos e preenche as notas nas pautas do netPA.

## Como usar

Na pasta de uma cadeira, peça por exemplo:

- **"exporta os alunos inscritos de época normal"**: o agente grava um CSV
  `numero;nome;turma` com os inscritos nas pautas das turmas teóricas.
- **"lança estas notas de 2ª época"**: com um CSV `numero;nota` (nota de 0 a 20,
  `reprovado` ou `sem elementos`), ou com as notas noutro formato, que o agente
  converte. O agente mostra o que vai preencher, avisa de alunos com nota que não
  estão inscritos e de inscritos sem nota, e **só preenche depois de dizer que sim**.

As notas ficam **só preenchidas**: para ficarem lançadas, abra a pauta no netPA,
confira e carregue em Lançar.

Épocas: `FF` (final de frequência), `2E` (2ª época, melhoria e recurso) e `EE`
(época especial).

## Configurar

Além do [`netpa.toml` e da password](../../README.md#configurar-uma-vez), comuns a
todas as skills:

- **`uc`** é obrigatório.
- **`semestre`** é opcional: `"S1"` ou `"S2"`. Sem ele, o agente procura nos dois.

## Onde ficam as coisas

```
<pasta da cadeira>/
├── netpa.toml                              # configuração pessoal (não partilhar, fora do git)
├── alunosInscritos-202627-S1-7337-FF.csv   # inscritos exportados (dados pessoais)
└── notas-FF.csv                            # notas a preencher: numero;nota (dados pessoais)
```

Os CSV têm dados pessoais: se a pasta estiver no git, deixe-os de fora
(`.gitignore`).

## Limitações

- As pautas têm de ser criadas no browser antes de exportar inscritos ou
  preencher notas ("Criar" na coluna Ação da lista de Pautas).
- As notas ficam só preenchidas; o lançamento da pauta é sempre feito no browser.
