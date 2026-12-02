#!/usr/bin/env python3
"""
Pautas no netPA (Universidade Lusófona): alunos inscritos e preenchimento de notas.

Uso:
    python3 pautas.py listar    --epoca FF
    python3 pautas.py inscritos --epoca FF [--csv ficheiro.csv]
    python3 pautas.py notas notas.csv --epoca FF [--simular | --confirmar]

Opções comuns: --uc 7337[,7556] e --semestre S1|S2 (por omissão, 'uc' e
'semestre' do netpa.toml; sem semestre, procura nos dois) e --turmas (padrão
das turmas, por omissão "T*": as pautas são das turmas teóricas).

As notas ficam só preenchidas: o professor confere e lança a pauta no netPA.

Configuração em netpa.toml (user, password, ano_letivo, uc, semestre),
procurado na pasta atual e acima; ver assets/netpa.exemplo.toml.
A ligação ao netPA está em netpa.py (cópia de partilhado/netpa.py).

Só usa a biblioteca standard do Python (3.11+).
"""

import argparse
import datetime as dt
import fnmatch
import sys
import urllib.error
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from netpa import carregar_config, correr, ligar  # noqa: E402

# Épocas como aparecem no netPA (campo descAvaliaCaoCalc das pautas)
EPOCAS = {
    "FF": ["1-99 - Final Frequência"],
    "2E": ["2ª Época", "4-99 - Melhoria", "15-99 - Época de Recurso"],
    "EE": ["26-99 - Época Especial"],
}
CURSO_EXTERNO = "630"  # alunos externos (sem curso na Lusófona)
NOTA_REPROVADO = 7     # "reprovado" no ficheiro de notas é lançado com esta nota


# --------------------------------------------------------------------------- netPA

class Pauta:
    def __init__(self, uc, semestre, j):
        self.uc = uc
        self.semestre = semestre
        self.epoca = j["descAvaliaCaoCalc"]
        self.turma = str(j.get("codeTurma") or "")
        self.codigo = str(j.get("codePauta") or "")  # vazio = a pauta ainda não foi aberta
        self.alunos = []

    @property
    def aberta(self):
        return bool(self.codigo)

    def __str__(self):
        return f"UC {self.uc} {self.semestre}  {self.turma:12} {self.epoca}"


class Aluno:
    def __init__(self, pauta, j):
        self.pauta = pauta
        self.numero = str(j["id_codeAluno"])
        self.nome = str(j.get("alunos_individuo_nome") or "")
        self.curso = str(j.get("cursoCalc") or "")
        self.id = str(j["id"])  # identificador interno do aluno nesta pauta
        self.externo = str(j.get("id_codeCurso")) == CURSO_EXTERNO
        self.j = j


def obter_pautas(netpa, ano_letivo, semestres, ucs, epocas, turmas):
    pautas = []
    for uc in ucs:
        for semestre in semestres:
            q = urllib.parse.urlencode({"selecteditem": f"{ano_letivo}-{semestre}-{uc}",
                                        "page": 1, "start": 0, "limit": -1})
            for j in netpa.abrir_json("ajax/escolherpauta/list?" + q).get("result", []):
                if j.get("descAvaliaCaoCalc") in epocas:
                    p = Pauta(uc, semestre, j)
                    if fnmatch.fnmatch(p.turma, turmas):
                        pautas.append(p)
    return pautas


def obter_alunos(netpa, pauta):
    q = urllib.parse.urlencode({"codePauta": pauta.codigo, "page": 1, "start": 0, "limit": -1})
    return [Aluno(pauta, j) for j in netpa.abrir_json("ajax/lancarnotas/alunosPauta?" + q).get("result", [])]


def preencher_nota(netpa, aluno, nota):
    """Preenche (não lança) a nota de um aluno. 'nota' é um inteiro 0-20 ou "sem elementos"."""
    corpo = {"dateNota": dt.date.today().strftime("%d/%m/%Y"), "altPeloDoc": "D", "id": aluno.id}
    if nota == "sem elementos":
        corpo.update({"tableStatus_codeStatus": "11", "tableStaepo_codeStaEpo": "12"})
    else:
        corpo["numberNota"] = nota
        if nota >= 10:  # aprovado
            corpo.update({"tableStatus_codeStatus": "2", "tableStaepo_codeStaEpo": "3"})
    q = urllib.parse.urlencode({"codePauta": aluno.pauta.codigo})
    resposta = netpa.abrir(f"ajax/lancarnotas/alunosPauta/{urllib.parse.quote(aluno.id)}?{q}",
                           metodo="PUT", json_corpo=corpo)
    if '"success":false' in resposta.replace(" ", ""):
        raise RuntimeError(f"o netPA recusou: {resposta[:200]}")


# --------------------------------------------------------------------------- comum

def ucs_de(args, cfg):
    valor = args.uc if args.uc else cfg.get("uc")
    if valor is None or valor == "":
        sys.exit("Indique a UC: --uc <código> ou 'uc' no netpa.toml (o número entre parênteses no netPA).")
    lista = valor if isinstance(valor, list) else str(valor).split(",")
    ucs = [str(u).strip() for u in lista if str(u).strip()]
    for u in ucs:
        if not u.isdigit():
            sys.exit(f"UC inválida: {u!r}. Use o código numérico da UC (o número entre parênteses no netPA).")
    return ucs


def semestres_de(args, cfg):
    valor = (args.semestre or str(cfg.get("semestre", ""))).upper()
    if not valor:
        return ["S1", "S2"]
    if valor not in ("S1", "S2"):
        sys.exit(f"Semestre inválido: {valor!r}. Use S1 ou S2.")
    return [valor]


def carregar_pautas(args, exigir_abertas=True):
    """Liga ao netPA e devolve (cfg, netpa, pautas com os alunos). Se faltar criar alguma, termina (ou não, para listar)."""
    cfg = carregar_config()
    ucs, semestres = ucs_de(args, cfg), semestres_de(args, cfg)
    netpa = ligar(cfg)
    pautas = obter_pautas(netpa, cfg["ano_letivo"], semestres, ucs, EPOCAS[args.epoca], args.turmas)
    if not pautas:
        sys.exit(f"Não há pautas de {args.epoca} para a UC {', '.join(ucs)} em {cfg['ano_letivo']} "
                 f"({'/'.join(semestres)}, turmas {args.turmas}). Confirme o código da UC, o semestre e a época.")
    fechadas = [p for p in pautas if not p.aberta]
    if fechadas and exigir_abertas:
        sys.exit("Estas pautas ainda não foram abertas no netPA:\n"
                 + "\n".join(f"  {p}" for p in fechadas)
                 + "\nCrie-as no browser: na lista de Pautas da UC, 'Criar' na coluna Ação de cada uma. Depois volte a correr.")
    for p in pautas:
        if p.aberta:
            p.alunos = obter_alunos(netpa, p)
    return cfg, netpa, pautas


# --------------------------------------------------------------------------- comandos

def cmd_listar(args):
    _, _, pautas = carregar_pautas(args, exigir_abertas=False)
    for p in pautas:
        if not p.aberta:
            print(f"{p}  pauta por criar (no browser: 'Criar' na coluna Ação da lista de Pautas)")
            continue
        externos = sum(a.externo for a in p.alunos)
        extra = f" ({externos} externos)" if externos else ""
        print(f"{p}  pauta {p.codigo}  {len(p.alunos)} alunos{extra}")
    print(f"\nTotal: {sum(len(p.alunos) for p in pautas)} alunos inscritos.")


def cmd_inscritos(args):
    cfg, _, pautas = carregar_pautas(args)
    if args.csv:
        destino = Path(args.csv)
    else:
        semestres = "-".join(sorted({p.semestre for p in pautas}))
        ucs = "-".join(dict.fromkeys(p.uc for p in pautas))
        destino = Path(f"alunosInscritos-{cfg['ano_letivo']}-{semestres}-{ucs}-{args.epoca}.csv")
    linhas = [f"{a.numero};{a.nome};{p.turma}" for p in pautas for a in p.alunos]
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"{len(linhas)} alunos inscritos exportados para {destino.resolve()}")
    print("Formato: numero;nome;turma (sem cabeçalho).")


def ler_notas(ficheiro):
    """Lê 'numero;nota' por linha. Devolve {numero: nota}, com nota inteira 0-20 ou "sem elementos"."""
    notas, erros = {}, []
    texto = Path(ficheiro).read_text(encoding="utf-8-sig")
    for n, linha in enumerate(texto.splitlines(), 1):
        if not linha.strip():
            continue
        partes = [x.strip() for x in linha.split(";")]
        numero = partes[0]
        if not numero.isdigit():
            if n == 1:
                continue  # cabeçalho
            erros.append(f"linha {n}: número de aluno inválido ({numero!r})")
            continue
        valor = partes[1] if len(partes) > 1 else ""
        if not valor:
            erros.append(f"linha {n}: aluno {numero} sem nota. Se não teve avaliação, tire-o do ficheiro "
                         "(fica 'inscrito sem avaliação'); se quer mesmo 'sem elementos', escreva-o")
            continue
        if valor.lower() == "sem elementos":
            nota = "sem elementos"
        elif valor.lower() == "reprovado":
            nota = NOTA_REPROVADO
        elif valor.isdigit() and 0 <= int(valor) <= 20:
            nota = int(valor)
        else:
            erros.append(f"linha {n}: nota inválida para {numero} ({valor!r}); use 0 a 20, "
                         "'reprovado' ou 'sem elementos'")
            continue
        if numero in notas:
            erros.append(f"linha {n}: aluno {numero} repetido")
            continue
        notas[numero] = nota
    if erros:
        sys.exit(f"Erros em {ficheiro}:\n  " + "\n  ".join(erros))
    if not notas:
        sys.exit(f"{ficheiro} não tem notas.")
    return notas


def cmd_notas(args):
    notas = ler_notas(args.ficheiro)
    _, netpa, pautas = carregar_pautas(args)

    inscritos = {}
    for p in pautas:
        for a in p.alunos:
            inscritos.setdefault(a.numero, []).append(a)
    repetidos = {n: v for n, v in inscritos.items() if len(v) > 1 and n in notas}
    if repetidos:
        sys.exit("Alunos inscritos em mais do que uma destas pautas; corra só com a pauta certa (--turmas):\n"
                 + "\n".join(f"  {n}: " + ", ".join(f"{a.pauta.turma} {a.pauta.epoca}" for a in v)
                             for n, v in repetidos.items()))

    plano = [(inscritos[n][0], nota) for n, nota in notas.items() if n in inscritos]
    nao_inscritos = {n: nota for n, nota in notas.items() if n not in inscritos}
    sem_nota = [v[0] for n, v in inscritos.items() if n not in notas]

    epocas = ", ".join(dict.fromkeys(p.epoca for p in pautas))
    print(f"Pautas: {epocas}; turmas {', '.join(dict.fromkeys(p.turma for p in pautas))}\n")
    if plano:
        print(f"A preencher ({len(plano)}):")
        for a, nota in sorted(plano, key=lambda x: (x[0].pauta.turma, x[0].nome)):
            print(f"  {a.numero}  {a.nome[:45]:45} {a.pauta.turma:12} {nota}")
    com_nota = {n: nota for n, nota in nao_inscritos.items() if nota != "sem elementos"}
    if com_nota:
        print(f"\n⚠️  Têm nota no ficheiro mas NÃO estão inscritos nestas pautas ({len(com_nota)}), ignorados:")
        for n, nota in com_nota.items():
            print(f"  {n}  nota {nota}")
    if len(nao_inscritos) > len(com_nota):
        print(f"\n{len(nao_inscritos) - len(com_nota)} aluno(s) com 'sem elementos' no ficheiro não estão "
              "inscritos (ignorados).")
    if sem_nota:
        print(f"\n⚠️  Inscritos sem nota no ficheiro ({len(sem_nota)}); ficam como estão no netPA:")
        for a in sorted(sem_nota, key=lambda a: (a.pauta.turma, a.nome)):
            print(f"  {a.numero}  {a.nome[:45]:45} {a.pauta.turma}")

    numericas = [nota for _, nota in plano if nota != "sem elementos"]
    aprovados = sum(nota >= 10 for nota in numericas)
    print(f"\nResumo: {aprovados} aprovados, {len(numericas) - aprovados} reprovados, "
          f"{len(plano) - len(numericas)} sem elementos.")
    if not plano:
        print("\nNada para preencher.")
        return
    if args.simular:
        print("\n(simulação: nada foi enviado)")
        return
    if args.confirmar:
        print(f"\nA preencher {len(plano)} nota(s) (--confirmar).")
    elif input(f"\nPreencher {len(plano)} nota(s)? [s/N] ").strip().lower() not in ("s", "sim", "y"):
        print("Cancelado.")
        return

    falhas = 0
    for a, nota in plano:
        try:
            preencher_nota(netpa, a, nota)
            print(f"  ✓ {a.numero}  {nota}")
        except (urllib.error.HTTPError, RuntimeError) as e:
            falhas += 1
            print(f"  ✗ {a.numero}  {nota}: {e}")
    print(f"\n{len(plano) - falhas} nota(s) preenchidas, {falhas} com erro.")
    print("As notas estão só preenchidas. Para ficarem lançadas, abra a pauta no netPA, "
          "confira e carregue em Lançar.")
    if falhas:
        sys.exit(1)


def main():
    comum = argparse.ArgumentParser(add_help=False)
    comum.add_argument("--epoca", required=True, choices=sorted(EPOCAS),
                       help="FF (final de frequência), 2E (2ª época, melhoria e recurso) ou EE (época especial)")
    comum.add_argument("--uc", help="código(s) da UC, separados por vírgulas (por omissão, 'uc' do netpa.toml)")
    comum.add_argument("--semestre", help="S1 ou S2 (por omissão, 'semestre' do netpa.toml, ou os dois)")
    comum.add_argument("--turmas", default="T*", help='padrão das turmas (por omissão "T*")')

    p = argparse.ArgumentParser(description="Pautas no netPA: alunos inscritos e notas")
    sub = p.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("listar", parents=[comum], help="lista as pautas e quantos alunos têm")
    l.set_defaults(func=cmd_listar)
    i = sub.add_parser("inscritos", parents=[comum], help="exporta os alunos inscritos para CSV (numero;nome;turma)")
    i.add_argument("--csv", help="ficheiro de destino (por omissão alunosInscritos-<ano>-<sem>-<uc>-<época>.csv)")
    i.set_defaults(func=cmd_inscritos)
    n = sub.add_parser("notas", parents=[comum], help="preenche as notas de um CSV (numero;nota)")
    n.add_argument("ficheiro")
    n.add_argument("--simular", action="store_true", help="mostra o que faria, sem enviar")
    n.add_argument("--confirmar", action="store_true", help="não pede confirmação (já foi dada noutro lado)")
    n.set_defaults(func=cmd_notas)
    args = p.parse_args()
    correr(args.func, args)


if __name__ == "__main__":
    main()
