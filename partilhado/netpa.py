"""
Ligação ao netPA (Universidade Lusófona) partilhada pelos scripts das skills:
sessão HTTP, login, configuração (netpa.toml) e password.

Fonte única: partilhado/netpa.py na raiz do repositório. As cópias em
skills/*/scripts/netpa.py são geradas por partilhado/sincronizar.py; não as edite.

Só usa a biblioteca standard do Python (3.11+).
"""

import getpass
import http.cookiejar
import json
import os
import subprocess
import sys
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE = "https://secretaria.virtual.ensinolusofona.pt/netpa/"
AQUI = Path(__file__).resolve().parent


# --------------------------------------------------------------------------- http

class NetPA:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.opener.addheaders = [("User-Agent", "netpa-skills/1.0")]

    def abrir(self, caminho, dados=None, cabecalhos=None, metodo=None, json_corpo=None):
        """Pedido ao netPA. 'dados' vai como formulário; 'json_corpo' como JSON. Devolve o texto da resposta."""
        cabecalhos = dict(cabecalhos or {})
        corpo = None
        if json_corpo is not None:
            corpo = json.dumps(json_corpo).encode("utf-8")
            cabecalhos["Content-Type"] = "application/json; charset=utf-8"
        elif dados is not None:
            corpo = urllib.parse.urlencode(dados).encode("utf-8")
        pedido = urllib.request.Request(BASE + caminho, data=corpo, headers=cabecalhos, method=metodo)
        with self.opener.open(pedido, timeout=60) as r:
            return r.read().decode("utf-8", errors="replace")

    def abrir_json(self, caminho, **kw):
        return json.loads(self.abrir(caminho, **kw))

    def login(self, user, password):
        self.abrir("page")  # obtém o JSESSIONID
        resposta = self.abrir(
            "ajax?stage=loginstage",
            {"_user": user, "_pass": password, "_formsubmitstage": "loginstage",
             "_formsubmitname": "login", "ajax_mode": "true"},
            {"X-Requested-With": "XMLHttpRequest"},
        )
        if '"success":true' not in resposta.replace(" ", ""):
            sys.exit("Login falhou. Verifique o utilizador e a password.")


class _FormParser(HTMLParser):
    def __init__(self, nome):
        super().__init__(convert_charrefs=True)
        self.nome, self.dentro, self.campos, self.encontrado = nome, False, {}, False
        self._textarea = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form" and (a.get("id") == self.nome or a.get("name") == self.nome):
            self.dentro = self.encontrado = True
        elif self.dentro and tag == "input" and a.get("name") and a.get("type", "text") not in ("submit", "button"):
            self.campos[a["name"]] = a.get("value", "")
        elif self.dentro and tag == "textarea" and a.get("name"):
            self._textarea = a["name"]
            self.campos[a["name"]] = ""

    def handle_data(self, data):
        if self._textarea:
            self.campos[self._textarea] += data

    def handle_endtag(self, tag):
        if tag == "textarea":
            self._textarea = None
        elif tag == "form" and self.dentro:
            self.dentro = False


def ler_formulario(pagina, nome):
    """Campos (input e textarea) do formulário com esse id ou name, ou None se não existir."""
    p = _FormParser(nome)
    p.feed(pagina)
    return p.campos if p.encontrado else None


# --------------------------------------------------------------------------- config

def encontrar_config():
    """NETPA_CONFIG, ou netpa.toml na pasta atual ou acima, ou ~/.config/netpa/netpa.toml, ou config.toml junto ao script."""
    if os.environ.get("NETPA_CONFIG"):
        return Path(os.environ["NETPA_CONFIG"])
    pasta = Path.cwd().resolve()
    for p in [pasta, *pasta.parents]:
        if (p / "netpa.toml").exists():
            return p / "netpa.toml"
    for f in (Path.home() / ".config" / "netpa" / "netpa.toml", AQUI / "config.toml"):
        if f.exists():
            return f
    return None


def carregar_config():
    ficheiro = encontrar_config()
    if ficheiro is None:
        sys.exit("Falta netpa.toml (com user e ano_letivo) na pasta da cadeira. "
                 "Veja assets/netpa.exemplo.toml na skill.")
    with open(ficheiro, "rb") as f:
        cfg = tomllib.load(f)
    for campo in ("user", "ano_letivo"):
        if not cfg.get(campo):
            sys.exit(f"{ficheiro}: falta '{campo}'")
    return cfg


def obter_password(cfg):
    if cfg.get("password"):
        return cfg["password"]
    user = cfg["user"]
    if os.environ.get("NETPA_PASSWORD"):
        return os.environ["NETPA_PASSWORD"]
    try:  # Keychain do macOS
        r = subprocess.run(["security", "find-generic-password", "-s", "netpa", "-a", user, "-w"],
                           capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except FileNotFoundError:
        pass
    return getpass.getpass(f"Password netPA para {user}: ")


def ligar(cfg):
    netpa = NetPA()
    netpa.login(cfg["user"], obter_password(cfg))
    return netpa


def correr(funcao, args):
    """Corre o comando, com uma mensagem útil se não houver rede para o netPA."""
    try:
        funcao(args)
    except urllib.error.HTTPError as e:
        sys.exit(f"O netPA respondeu com erro HTTP {e.code} a {e.url}. "
                 "Pode ser uma falha temporária, ou o netPA mudou.")
    except urllib.error.URLError as e:
        sys.exit(f"Não consegui ligar ao netPA ({BASE}): {e.reason}. "
                 "Se estiver num ambiente com rede restrita, o domínio "
                 "secretaria.virtual.ensinolusofona.pt tem de estar permitido.")
