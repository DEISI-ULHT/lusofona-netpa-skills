#!/usr/bin/env python3
"""
Lançar sumários no netPA (Universidade Lusófona) a partir de um ficheiro TOML.

Uso:
    python3 sumarios.py listar [--todos]   (--todos inclui as já lançadas, com o título)
    python3 sumarios.py lancar semana.toml [--simular | --confirmar]

Configuração em netpa.toml (user, password, ano_letivo, uc opcional),
procurado na pasta atual e acima; ver assets/netpa.exemplo.toml.
A ligação ao netPA está em netpa.py (cópia de partilhado/netpa.py).

Só usa a biblioteca standard do Python (3.11+).
"""

import argparse
import datetime as dt
import fnmatch
import html
import json
import re
import sys
import tomllib
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from netpa import carregar_config, correr, ler_formulario, ligar  # noqa: E402

TIPOS = {
    "teórica": "1", "teorica": "1",
    "teórico-prática": "2", "teorico-pratica": "2",
    "prática": "3", "pratica": "3",
    "seminário": "4", "seminario": "4",
    "laboratorial": "5",
}
NOMES_TIPOS = {"1": "Teórica", "2": "Teórico-prática", "3": "Prática", "4": "Seminário", "5": "Laboratorial"}


# --------------------------------------------------------------------------- netPA

def obter_aulas(netpa, ano_letivo):
    q = urllib.parse.urlencode({
        "limit": -1, "page": 1, "start": 0, "codeLetivo": ano_letivo,
        "modecoordenacaocursoactive": "false", "modegestaoucactive": "false",
        "codeEstado": "null", "codeInstituicao": "null", "codePeriodo": "null",
        "codeTipoOcupacao": "null", "dataInicio": "null", "dataFim": "null",
        "pesquisaLivre": "null", "codeDiscip": "null", "codeCurso": "null",
        "codeTurmaUnica": "null", "codeTurma": "null", "_listingInstanceID": "",
    })
    dados = json.loads(netpa.abrir("ajax/listaraulas/aulas?" + q))
    return [Aula(a) for a in dados["result"]]

def lancar_sumario(netpa, aula, presencas, tipo, resumo, texto_html, bibliografia="", observacoes="", link=""):
    pagina = netpa.abrir(aula.link_lancar)
    campos = ler_formulario(pagina, "createUpdateSumario")
    if campos is None:
        raise RuntimeError("formulário de sumário não encontrado (a aula ainda está aberta para lançamento?)")
    # o nº de inscritos não vem no HTML (lá aparece 0); a página pede-o por ajax: "presenças:faltas:inscritos"
    totais = json.loads(netpa.abrir("ajax/MarcarFaltasAlunos/totalPresencas", {
        "modegestaoucactive": "false", "campoReferencia": campos["campoReferencia"],
        "dateOcupacao": campos["dtOcupacao"], "nrOcupacao": campos["nrOcupacao"],
        "nrDetalhe": campos["nrDetalhe"],
    }, {"X-Requested-With": "XMLHttpRequest"}))
    inscritos = str(totais["result"]).split(":")[-1]
    presencas = inscritos if presencas is None else str(presencas)
    if not presencas.isdigit() or int(presencas) <= 0:
        raise RuntimeError(f"nº de presenças inválido ({presencas!r}); indique 'presencas' no ficheiro")
    campos.update({
        "nrTotalAlunos": inscritos,
        "nrPresencas": presencas,
        "tipoAula": tipo,
        "tipoAulaDesc": NOMES_TIPOS[tipo],
        "titulo": resumo,
        "descricao": texto_html,
        "bibliografia": bibliografia,
        "observacoes": observacoes,
        "linkAula": link,
        # o JS do netPA copia a etiqueta do botão clicado para este campo; vazio = o servidor não grava
        "submitAction": "Lançar",
    })
    netpa.abrir("page?stage=createeditsumario", campos)
    return presencas


class Aula:
    def __init__(self, j):
        self.j = j
        self.id = j["ID"]
        self.data = dt.datetime.strptime(j["DT_OCUPACAO"], "%d-%m-%Y").date()
        self.hora = j["horaCalcField"]
        self.uc_turma = j["DS_DISCIP_TURMA"]          # "Nome da UC (123) / LD01XXXX01"
        self.uc, _, self.turma = self.uc_turma.rpartition(" / ")
        self.cod_uc = self.id.split(":")[4]
        self.estado = j["estadoCalcField"]
        # Título do sumário já lançado; pode vir com HTML e entidades.
        resumo = html.unescape(re.sub(r"<[^>]+>", " ", j.get("resumoCalcField") or ""))
        self.resumo = " ".join(resumo.split())
        m = re.search(r'href="(page\?stage=CreateEditSumario[^"]+)"[^>]*title="Lançar"', j["accaoCalcField"])
        self.link_lancar = html.unescape(m.group(1)) if m else None

    @property
    def por_lancar(self):
        return self.link_lancar is not None

    def __str__(self):
        return f"{self.data:%Y-%m-%d %a} {self.hora:13} {self.uc_turma:42} {self.estado}"


def texto_para_html(texto):
    texto = texto.strip()
    if not texto.startswith("<"):  # se não for já HTML
        texto = "\n".join(f"<p>{html.escape(l.strip(), quote=False)}</p>" for l in texto.splitlines() if l.strip())
    # como o CKEditor do netPA: tudo o que não é ASCII vai como entidade (ⁿ, →, − sobrevivem a uma BD Latin-1)
    return texto.encode("ascii", "xmlcharrefreplace").decode("ascii")


def cmd_listar(args):
    cfg = carregar_config()
    aulas = [a for a in obter_aulas(ligar(cfg), cfg["ano_letivo"]) if da_uc(a, cfg)]
    if not args.todos:
        aulas = [a for a in aulas if a.estado != "Lançado"]
    for a in sorted(aulas, key=lambda a: (a.data, a.hora)):
        print(a)
        if a.resumo:
            print(f"    {a.resumo}")
    faltou = [a for a in aulas if a.estado == "Faltou"]
    if faltou:
        print(f"\n⚠️  {len(faltou)} aula(s) marcadas 'Faltou' (prazo expirado). "
              "Estas já não se podem lançar: é preciso pedir extensão de lançamento no netPA.")


def da_uc(aula, cfg):
    """Se o netpa.toml tiver 'uc', só interessam as aulas dessa UC (uma pasta por cadeira)."""
    if "uc" not in cfg:
        return True
    ucs = cfg["uc"] if isinstance(cfg["uc"], list) else [cfg["uc"]]
    return any(str(u) in (aula.cod_uc, aula.uc) for u in ucs)


def corresponde(aula, s):
    if not any(fnmatch.fnmatch(aula.turma, p) for p in s.get("turmas", ["*"])):
        return False
    if "uc" in s and str(s["uc"]) not in (aula.cod_uc, aula.uc):
        return False
    if "datas" in s and aula.data.isoformat() not in [str(d) for d in s["datas"]]:
        return False
    return True


def cmd_lancar(args):
    cfg = carregar_config()
    with open(args.ficheiro, "rb") as f:
        semana = tomllib.load(f)

    de = dt.date.fromisoformat(str(semana["de"]))
    ate = dt.date.fromisoformat(str(semana.get("ate", de + dt.timedelta(days=6))))
    sumarios = semana.get("sumario", [])
    for i, s in enumerate(sumarios, 1):
        tipo = TIPOS.get(str(s.get("tipo", "")).lower())
        if not tipo:
            sys.exit(f"Sumário {i}: 'tipo' tem de ser um de {', '.join(NOMES_TIPOS.values())}")
        s["_tipo"] = tipo
        for campo in ("resumo", "texto"):
            if not str(s.get(campo, "")).strip():
                sys.exit(f"Sumário {i}: falta '{campo}'")
        if len(s["resumo"].strip()) > 100:
            sys.exit(f"Sumário {i}: 'resumo' tem {len(s['resumo'].strip())} caracteres (máximo 100 no netPA)")

    netpa = ligar(cfg)
    aulas = [a for a in obter_aulas(netpa, cfg["ano_letivo"]) if de <= a.data <= ate and da_uc(a, cfg)]
    aulas.sort(key=lambda a: (a.data, a.hora))

    plano, sem_sumario, fechadas = [], [], []
    for a in aulas:
        if not a.por_lancar:
            if a.estado != "Lançado":
                fechadas.append(a)
            continue
        candidatos = [s for s in sumarios if corresponde(a, s)]
        if len(candidatos) == 1:
            plano.append((a, candidatos[0]))
        elif not candidatos:
            sem_sumario.append(a)
        else:
            sys.exit(f"Aula {a} corresponde a mais do que um sumário; use 'turmas', 'uc' ou 'datas' para desambiguar.")

    # a mesma secção aplicada duas vezes à mesma turma é quase certamente um engano
    vistos = {}
    for a, s in plano:
        chave = (id(s), a.turma)
        if chave in vistos:
            sys.exit(f"A turma {a.turma} tem duas aulas nesta semana ({vistos[chave]:%d-%m} e {a.data:%d-%m}) "
                     "com o mesmo sumário. Separe-as com 'datas = [...]'.")
        vistos[chave] = a.data

    print(f"Semana {de:%d-%m-%Y} a {ate:%d-%m-%Y}\n")
    if plano:
        print("A lançar:")
        for a, s in plano:
            pres = s.get("presencas", "nº inscritos")
            print(f"  {a.data:%a %d-%m} {a.hora}  {a.uc_turma}\n"
                  f"      {NOMES_TIPOS[s['_tipo']]} | {s['resumo']} | presenças: {pres}")
    if sem_sumario:
        print("\nPor lançar mas sem sumário no ficheiro (ignoradas):")
        for a in sem_sumario:
            print("  ", a)
    if fechadas:
        print("\n⚠️  Já fora de prazo: precisam de pedido de extensão no netPA:")
        for a in fechadas:
            print("  ", a)
    if not plano:
        print("\nNada para lançar.")
        return
    if args.simular:
        print("\n(simulação: nada foi enviado)")
        return

    if args.confirmar:
        print(f"\nA lançar {len(plano)} sumário(s) (--confirmar).")
    elif input(f"\nLançar {len(plano)} sumário(s)? [s/N] ").strip().lower() not in ("s", "sim", "y"):
        print("Cancelado.")
        return

    for a, s in plano:
        try:
            pres = lancar_sumario(netpa, a, s.get("presencas"), s["_tipo"], s["resumo"].strip(),
                                texto_para_html(s["texto"]), s.get("bibliografia", ""),
                                s.get("observacoes", ""), s.get("link", ""))
            print(f"  enviado  {a.data:%d-%m} {a.turma} (presenças {pres})")
        except Exception as e:
            print(f"  ERRO     {a.data:%d-%m} {a.turma}: {e}")

    # confirma no próprio netPA
    estado = {x.id: x for x in obter_aulas(netpa, cfg["ano_letivo"])}
    print("\nEstado no netPA:")
    falhas = 0
    for a, _ in plano:
        novo = estado.get(a.id)
        ok = novo is not None and not novo.por_lancar
        falhas += not ok
        print(f"  {'✓' if ok else '✗'} {a.data:%d-%m} {a.turma:12} {novo.estado if novo else '?'}")
    if falhas:
        sys.exit(f"\n{falhas} sumário(s) não ficaram lançados. Verifique no browser.")


def main():
    p = argparse.ArgumentParser(description="Lançar sumários no netPA")
    sub = p.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("listar", help="lista aulas por lançar / fora de prazo")
    l.add_argument("--todos", action="store_true", help="inclui as já lançadas, com o título de cada sumário")
    l.set_defaults(func=cmd_listar)
    s = sub.add_parser("lancar", help="lança os sumários de um ficheiro de semana")
    s.add_argument("ficheiro")
    s.add_argument("--simular", action="store_true", help="mostra o que faria, sem enviar")
    s.add_argument("--confirmar", action="store_true", help="não pede confirmação (já foi dada noutro lado)")
    s.set_defaults(func=cmd_lancar)
    args = p.parse_args()
    correr(args.func, args)


if __name__ == "__main__":
    main()
