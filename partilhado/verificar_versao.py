#!/usr/bin/env python3
"""
Verifica que a versão do plugin subiu quando as skills mudaram.

Os comandos `plugin update` (Claude Code, Codex, Copilot) só veem uma
atualização quando o `version` de .claude-plugin/plugin.json muda. Se um
conjunto de commits mexer no que os utilizadores instalam (skills/,
partilhado/ ou .claude-plugin/) sem subir a versão, quem já tem o plugin
instalado não recebe as mudanças.

Uso (na raiz do repositório):
    python3 partilhado/verificar_versao.py <commit-base>

Compara <commit-base> com o HEAD. Mudanças só em README.md de skills não
contam: não mudam o comportamento.
"""

import json
import subprocess
import sys

PLUGIN = ".claude-plugin/plugin.json"
CAMINHOS = ("skills/", "partilhado/", ".claude-plugin/")


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def versao(commit):
    texto = git("show", f"{commit}:{PLUGIN}")
    return json.loads(texto)["version"]


def como_tuplo(v):
    try:
        return tuple(int(x) for x in v.split("."))
    except ValueError:
        sys.exit(f"Versão inválida em {PLUGIN}: {v!r}. Use MAIOR.MENOR.CORREÇÃO, por exemplo 0.6.0.")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = sys.argv[1]

    mudados = [f for f in git("diff", "--name-only", base, "HEAD").splitlines()
               if f.startswith(CAMINHOS) and not f.endswith("/README.md")]
    if not mudados:
        print("Nada que os utilizadores instalem mudou: a versão não precisa de subir.")
        return

    antes, agora = versao(base), versao("HEAD")
    if como_tuplo(agora) <= como_tuplo(antes):
        sys.exit(f"Mudaram ficheiros que os utilizadores instalam, mas a versão em {PLUGIN} "
                 f"não subiu (era {antes}, é {agora}):\n  " + "\n  ".join(mudados)
                 + f"\nSuba o `version` em {PLUGIN}.")
    print(f"Versão {antes} -> {agora}.")


if __name__ == "__main__":
    main()
