# Desenvolvimento

## Código partilhado

O código de ligação ao netPA é comum a todas as skills. A fonte está em
[`partilhado/netpa.py`](partilhado/netpa.py); cada skill tem uma cópia em
`scripts/netpa.py`, porque os instaladores só copiam a pasta da skill. Depois de
mudar `partilhado/netpa.py`, corra:

```bash
python3 partilhado/sincronizar.py
```


## Versões

Cada mudança em `skills/`, `partilhado/` ou `.claude-plugin/` que chega ao `main`
tem de subir o `version` em [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json):
os comandos de `plugin update` só veem uma atualização quando a versão muda. Mudanças
só nos `README.md` das skills não contam.

## Acrescentar uma skill

1. Crie `skills/<nome>/` com:
   - `SKILL.md`: as instruções para o agente (em inglês), com `name` (igual ao
     nome da pasta) e `description` no cabeçalho;
   - `README.md`: a página para quem usa (o que faz, como pedir, configuração
     própria, ficheiros, limitações);
   - `agents/openai.yaml`: nome e descrição curta para o Codex.
2. Corra `python3 partilhado/sincronizar.py` para copiar o código comum.
3. Acrescente uma linha à lista de [Skills](README.md#skills), com link para o `README.md`
   da skill.

## Verificações

O CI ([`verificar.yml`](.github/workflows/verificar.yml)) falha se:

- as cópias de `partilhado/netpa.py` estiverem desatualizadas;
- um script não compilar;
- o cabeçalho de um `SKILL.md` não for YAML válido (o que faria os instaladores
  ignorarem a skill sem aviso), ou o `name` não for igual ao nome da pasta;
- uma skill não tiver `README.md` ou não estiver na lista do README;
- a versão não tiver subido (ver [Versões](#versões)).

Para verificar antes do push:

```bash
npm install --no-save --no-package-lock yaml@2
node partilhado/verificar_skills.mjs
python3 partilhado/verificar_versao.py origin/main
```
