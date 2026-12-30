#!/usr/bin/env python3
"""Gera o site do Baulo (GitHub Pages) a partir dos textos legais do app.

A fonte da verdade sao os arquivos .md em basta-flutter/docs/legal/ (os mesmos
que o app mostra). Mudou um texto la? Rode de novo:

    python3 ferramentas/gerar.py ../basta-flutter

Sem bibliotecas extras: o conversor abaixo entende so o que os textos usam
(# titulo, ## secao, - item, tabelas com |, **negrito** e [link](arquivo.md)).
"""
import html, re, shutil, sys
from pathlib import Path

APP = Path(sys.argv[1] if len(sys.argv) > 1 else "../basta-flutter").resolve()
SITE = Path(__file__).resolve().parent.parent
LEGAL = APP / "docs" / "legal"

IDIOMAS = ["pt", "es", "it", "en"]
NOMES = {"pt": "Português", "es": "Español", "it": "Italiano", "en": "English"}
ROTULOS = {
    "pt": {"termos": "Termos de Uso", "privacidade": "Política de Privacidade", "inicio": "Início",
           "desc": "App de bem-estar digital que ajuda você a bloquear e limitar os apps que mais distraem.",
           "pontos": ["Sem cadastro", "Sem anúncios", "Não coleta seus dados", "Tudo fica no seu celular"],
           "breve": "Em breve no Android", "contato": "Contato", "legal": "Documentos"},
    "es": {"termos": "Términos de Uso", "privacidade": "Política de Privacidad", "inicio": "Inicio",
           "desc": "App de bienestar digital que te ayuda a bloquear y limitar las apps que más distraen.",
           "pontos": ["Sin registro", "Sin anuncios", "No recopila tus datos", "Todo se queda en tu teléfono"],
           "breve": "Próximamente en Android", "contato": "Contacto", "legal": "Documentos"},
    "it": {"termos": "Termini di Utilizzo", "privacidade": "Informativa sulla Privacy", "inicio": "Home",
           "desc": "App di benessere digitale che ti aiuta a bloccare e limitare le app che distraggono di più.",
           "pontos": ["Nessuna registrazione", "Nessuna pubblicità", "Non raccoglie i tuoi dati", "Tutto resta sul tuo telefono"],
           "breve": "Presto su Android", "contato": "Contatti", "legal": "Documenti"},
    "en": {"termos": "Terms of Use", "privacidade": "Privacy Policy", "inicio": "Home",
           "desc": "A digital wellbeing app that helps you block and limit the apps that distract you the most.",
           "pontos": ["No sign-up", "No ads", "Does not collect your data", "Everything stays on your phone"],
           "breve": "Coming soon to Android", "contato": "Contact", "legal": "Documents"},
}
EMPRESA = "TEPUIS SAUDE DIGITAL LTDA · CNPJ 70.792.888/0001-28 · Boa Vista – RR, Brasil"
EMAIL = "appbaulo@gmail.com"


def arquivo(doc, idioma):
    return f"{doc}.html" if idioma == "pt" else f"{doc}.{idioma}.html"


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    def link(m):
        url = m.group(2)
        if url.endswith(".md"):
            url = url[:-3] + ".html"
        externo = url.startswith("http")
        alvo = ' target="_blank" rel="noopener"' if externo else ""
        return f'<a href="{html.escape(url)}"{alvo}>{m.group(1)}</a>'
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, t)
    t = re.sub(r"(?<![\"/>])(https://[^\s<)]+[^\s<).,])", r'<a href="\1" target="_blank" rel="noopener">\1</a>', t)
    return t


def md_para_html(texto):
    saida, par, itens, tabela = [], [], [], []
    titulo = ""

    def fechar():
        nonlocal par, itens, tabela
        if par:
            saida.append("<p>" + inline(" ".join(par)) + "</p>")
            par = []
        if itens:
            saida.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in itens) + "</ul>")
            itens = []
        if tabela:
            linhas = [[c.strip() for c in l.strip().strip("|").split("|")] for l in tabela]
            linhas = [l for l in linhas if not all(re.fullmatch(r":?-+:?", c) for c in l)]
            cab, corpo = linhas[0], linhas[1:]
            h = "<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in cab) + "</tr></thead>"
            b = "".join("<tr>" + "".join(f'<td data-rotulo="{html.escape(re.sub(r"\*\*", "", cab[i]) if i < len(cab) else "")}">{inline(c)}</td>'
                                         for i, c in enumerate(l)) + "</tr>" for l in corpo)
            saida.append(f'<div class="tabela"><table>{h}<tbody>{b}</tbody></table></div>')
            tabela = []

    for linha in texto.splitlines():
        if not linha.strip():
            fechar(); continue
        if linha.startswith("# "):
            fechar(); titulo = linha[2:].strip()
            saida.append(f"<h1>{inline(titulo)}</h1>"); continue
        if linha.startswith("## "):
            fechar(); saida.append(f"<h2>{inline(linha[3:].strip())}</h2>"); continue
        if linha.lstrip().startswith("|"):
            if par or itens:
                fechar()
            tabela.append(linha); continue
        if linha.startswith("- "):
            if par or tabela:
                fechar()
            itens.append(linha[2:].strip()); continue
        if itens and linha.startswith(" "):
            itens[-1] += " " + linha.strip(); continue
        if itens or tabela:
            fechar()
        par.append(linha.strip())
    fechar()
    return titulo, "\n".join(saida)


def pagina(titulo, idioma, corpo, trocar_idioma, descricao):
    r = ROTULOS[idioma]
    idiomas = " ".join(
        f'<a href="{href}"{" aria-current=\"page\"" if i == idioma else ""} lang="{i}">{NOMES[i]}</a>'
        for i, href in trocar_idioma)
    return f"""<!DOCTYPE html>
<html lang="{'pt-BR' if idioma == 'pt' else idioma}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(descricao)}">
<link rel="icon" type="image/png" href="img/baulo.png">
<link rel="stylesheet" href="estilo.css">
</head>
<body>
<header class="topo">
  <a class="marca" href="{'index.html' if idioma == 'pt' else f'index.{idioma}.html'}"><img src="img/baulo.png" alt="" width="40" height="40"> BAULO</a>
  <nav class="idiomas" aria-label="Idioma / Language">{idiomas}</nav>
</header>
<main>
{corpo}
</main>
<footer>
  <p>{EMPRESA}</p>
  <p>{r['contato']}: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p><a href="{arquivo('termos-de-uso', idioma)}">{r['termos']}</a> · <a href="{arquivo('politica-de-privacidade', idioma)}">{r['privacidade']}</a></p>
</footer>
</body>
</html>
"""


def gerar():
    # Arquivos copiados do app (logo e fonte, com a licenca da fonte).
    (SITE / "img").mkdir(exist_ok=True)
    (SITE / "fontes").mkdir(exist_ok=True)
    shutil.copy(APP / "assets/images/mimico.png", SITE / "img/baulo.png")
    shutil.copy(APP / "assets/fonts/Silkscreen-Bold.ttf", SITE / "fontes/Silkscreen-Bold.ttf")
    shutil.copy(APP / "assets/fonts/OFL-Silkscreen.txt", SITE / "fontes/OFL-Silkscreen.txt")

    for doc in ["termos-de-uso", "politica-de-privacidade"]:
        for i in IDIOMAS:
            origem = LEGAL / (f"{doc}.md" if i == "pt" else f"{doc}.{i}.md")
            titulo, corpo = md_para_html(origem.read_text(encoding="utf-8"))
            trocar = [(x, arquivo(doc, x)) for x in IDIOMAS]
            r = ROTULOS[i]
            nome = r["termos"] if doc == "termos-de-uso" else r["privacidade"]
            (SITE / arquivo(doc, i)).write_text(
                pagina(f"{nome} · Baulo", i, f'<article class="doc">\n{corpo}\n</article>', trocar, r["desc"]),
                encoding="utf-8")

    for i in IDIOMAS:
        r = ROTULOS[i]
        pontos = "".join(f"<li>{p}</li>" for p in r["pontos"])
        corpo = f"""<section class="capa">
  <img class="logo" src="img/baulo.png" alt="Baulo" width="160" height="160">
  <h1 class="nome">BAULO</h1>
  <p class="sub">{'BAULO BLOQUEIA APPS' if i == 'pt' else {'es': 'BAULO BLOQUEA APPS', 'it': 'BAULO BLOCCA LE APP', 'en': 'BAULO BLOCKS APPS'}[i]}</p>
  <p class="desc">{r['desc']}</p>
  <ul class="pontos">{pontos}</ul>
  <p class="selo">{r['breve']}</p>
</section>
<section class="docs">
  <h2>{r['legal']}</h2>
  <a class="botao" href="{arquivo('termos-de-uso', i)}">{r['termos']}</a>
  <a class="botao" href="{arquivo('politica-de-privacidade', i)}">{r['privacidade']}</a>
</section>"""
        nome = "index.html" if i == "pt" else f"index.{i}.html"
        trocar = [(x, "index.html" if x == "pt" else f"index.{x}.html") for x in IDIOMAS]
        (SITE / nome).write_text(pagina("Baulo", i, corpo, trocar, r["desc"]), encoding="utf-8")
    print("ok: site gerado em", SITE)


if __name__ == "__main__":
    gerar()
