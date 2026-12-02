#!/usr/bin/env python3
"""
Copia os ficheiros partilhados para dentro de cada skill.

Cada skill tem de ser autónoma: os instaladores (marketplaces de plugins,
gh skill install, gemini skills install) copiam só a pasta da skill, e o Codex
não preserva symlinks. Por isso o código comum vive aqui, numa única fonte, e é
copiado para cada skill.

Uso (na raiz do repositório):
    python3 partilhado/sincronizar.py              # copia
    python3 partilhado/sincronizar.py --verificar  # só verifica; falha se houver diferenças
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PARTILHADO = RAIZ / "partilhado"

# ficheiro partilhado -> caminho dentro de cada skill
FICHEIROS = {
    "netpa.py": "scripts/netpa.py",
    "netpa.exemplo.toml": "assets/netpa.exemplo.toml",
}


def main():
    verificar = "--verificar" in sys.argv[1:]
    skills = sorted(p.parent for p in (RAIZ / "skills").glob("*/SKILL.md"))
    diferentes = []
    for skill in skills:
        for origem, destino in FICHEIROS.items():
            conteudo = (PARTILHADO / origem).read_bytes()
            alvo = skill / destino
            if alvo.exists() and alvo.read_bytes() == conteudo:
                continue
            diferentes.append(alvo.relative_to(RAIZ))
            if not verificar:
                alvo.parent.mkdir(parents=True, exist_ok=True)
                alvo.write_bytes(conteudo)
    if verificar and diferentes:
        sys.exit("Desatualizados (corra python3 partilhado/sincronizar.py):\n  "
                 + "\n  ".join(map(str, diferentes)))
    for f in diferentes:
        print(f"atualizado: {f}")
    if not diferentes:
        print("Tudo sincronizado.")


if __name__ == "__main__":
    main()
