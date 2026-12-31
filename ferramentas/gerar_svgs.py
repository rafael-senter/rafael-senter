"""Gera as imagens animadas (SVG) do README de perfil do GitHub.

O GitHub não roda JavaScript nem CSS no README, mas mostra SVG com animação CSS dentro.
O texto vira desenho (path), para não depender de fonte instalada em quem abre.
Fontes (OFL): Archivo (títulos condensados), Plus Jakarta Sans e Inter, copiadas do site.

Uso: python3 ferramentas/gerar_svgs.py   (escreve em svg/)
"""
from functools import lru_cache
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

RAIZ = Path(__file__).resolve().parent.parent
FONTES = Path.home() / "projetos/rafael-marca/site/fontes"
SAIDA = RAIZ / "svg"

TINTA, DESTAQUE, BRANCO = "#0b0b0d", "#ffd84d", "#fafafa"
CINZA, CINZA2, CLARO = "#a1a1aa", "#71717a", "#f4f4f5"


@lru_cache(None)
def fonte(nome):
    arq = {"display": "display.woff2", "titulo": "titulo.woff2", "texto": "texto.woff2", "texto600": "texto.woff2"}[nome]
    f = TTFont(FONTES / arq)
    if nome == "display":
        f = instantiateVariableFont(f, {"wght": 800, "wdth": 72})
    elif nome == "texto":
        f = instantiateVariableFont(f, {"wght": 400})
    elif nome == "texto600":
        f = instantiateVariableFont(f, {"wght": 600})
    return f


def largura(txt, nome, tam, esp=0.0):
    f = fonte(nome)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), cmap[ord(" ")])][0] for c in txt) * tam / upm + esp * tam * max(len(txt) - 1, 0)


def texto(txt, x, y, nome, tam, cor, ancora="start", esp=0.0, classe="", estilo=""):
    """Texto como <path>. y = linha de base."""
    f = fonte(nome)
    cmap, hmtx, upm, gs = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm, f.getGlyphSet()
    k = tam / upm
    w = largura(txt, nome, tam, esp)
    x0 = x - w / 2 if ancora == "middle" else x - w if ancora == "end" else x
    partes, cx = [], x0
    for c in txt:
        g = cmap.get(ord(c), cmap[ord(" ")])
        pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        d = pen.getCommands()
        if d:
            partes.append(d)
        cx += hmtx[g][0] * k + esp * tam
    attrs = f' class="{classe}"' if classe else ""
    attrs += f' style="{estilo}"' if estilo else ""
    return f'<path{attrs} fill="{cor}" d="{" ".join(partes)}"><title>{escape(txt)}</title></path>'


BASE_CSS = """
.sobe{animation:sobe .8s cubic-bezier(.23,1,.32,1) both}
.marca{transform-box:fill-box;transform-origin:left center;animation:marca .7s cubic-bezier(.23,1,.32,1) both}
.surge{animation:surge .6s cubic-bezier(.23,1,.32,1) both}
@keyframes sobe{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
@keyframes marca{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes surge{from{opacity:0;transform:translateY(10px) scale(.97)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def svg(w, h, corpo, css="", rotulo=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(rotulo)}">'
            f"<style>{BASE_CSS}{css}</style>{corpo}</svg>\n")


def atraso(s):
    return f"animation-delay:{s:.2f}s"


def fundo_escuro(w, h, r=28):
    return (f'<defs><radialGradient id="luz" cx="50%" cy="0%" r="70%"><stop offset="0" stop-color="{DESTAQUE}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{DESTAQUE}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#141417"/><stop offset="1" stop-color="{TINTA}"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#chao)"/><rect width="{w}" height="{h}" rx="{r}" fill="url(#luz)"/>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{r}" fill="none" stroke="#fff" stroke-opacity=".08"/>')


def linha_titulo(partes, cx, y, tam, t0, cor=BRANCO):
    """partes = [(texto, destacado)], centralizado em cx; destaque = caixa amarela atrás."""
    esp = -0.005
    sep = largura(" ", "display", tam)
    total = sum(largura(t, "display", tam, esp) for t, _ in partes) + sep * (len(partes) - 1)
    x, out = cx - total / 2, []
    for t, dest in partes:
        w = largura(t, "display", tam, esp)
        if dest:
            out.append(f'<rect class="marca" style="{atraso(t0 + .35)}" x="{x - tam*.08:.1f}" y="{y - tam*.84:.1f}" width="{w + tam*.16:.1f}" height="{tam*1.0:.1f}" fill="{DESTAQUE}"/>')
            out.append(texto(t, x, y, "display", tam, TINTA, esp=esp))
        else:
            out.append(texto(t, x, y, "display", tam, cor, esp=esp))
        x += w + sep
    return f'<g class="sobe" style="{atraso(t0)}">{"".join(out)}</g>'


# ---------------------------------------------------------------- capa
def capa():
    W, H = 1280, 560
    c = [fundo_escuro(W, H, 32)]
    # assinatura
    pw = largura("Rafael Senter", "titulo", 19) + largura("  ·  sistemas, sites e IA", "texto", 18) + 56
    px = W / 2 - pw / 2
    c.append(f'<g class="surge" style="{atraso(.05)}"><rect x="{px:.1f}" y="58" width="{pw:.1f}" height="44" rx="22" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-opacity=".1"/>'
             f'<circle cx="{px+24:.1f}" cy="80" r="6" fill="#22c55e"><animate attributeName="opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></circle>'
             + texto("Rafael Senter", px + 40, 87, "titulo", 19, BRANCO)
             + texto("  ·  sistemas, sites e IA", px + 40 + largura("Rafael Senter", "titulo", 19), 87, "texto", 18, CINZA) + "</g>")
    c.append(linha_titulo([("SUA", 0), ("EMPRESA", 0), ("RODANDO", 0)], W / 2, 222, 104, .2))
    c.append(linha_titulo([("SEM", 1), ("DEPENDER", 1), ("DE", 1), ("VOCÊ", 1)], W / 2, 330, 104, .4))
    c.append(linha_titulo([("PARA", 0), ("TUDO.", 0)], W / 2, 438, 104, .6))
    c.append(f'<g class="sobe" style="{atraso(1.0)}">' + texto("Sistemas, sites e IA feitos do jeito da sua empresa. Sócio-fundador da Valem.", W / 2, 500, "texto", 21, CINZA, "middle") + "</g>")
    return svg(W, H, "".join(c), rotulo="Rafael Senter: sua empresa rodando sem depender de você para tudo. Sistemas, sites e IA feitos do jeito da sua empresa. Sócio-fundador da Valem.")


# ---------------------------------------------------------------- botões
def botao(rotulo, nome, destaque=False):
    tam = 17
    w = int(largura(rotulo, "texto600", tam) + 44)
    fundo, cor, borda = (DESTAQUE, TINTA, DESTAQUE) if destaque else (TINTA, BRANCO, "#2a2a2e")
    corpo = (f'<rect x=".5" y=".5" width="{w-1}" height="47" rx="23.5" fill="{fundo}" stroke="{borda}"/>'
             + texto(rotulo, w / 2, 30, "texto600", tam, cor, "middle"))
    (SAIDA / f"botao-{nome}.svg").write_text(svg(w, 48, corpo, rotulo=rotulo))


# ---------------------------------------------------------------- cabeçalho de seção
def cabecalho(nome, olho, partes):
    """Duas versões: texto escuro (tema claro do GitHub) e texto claro (tema escuro)."""
    for tema, cor in (("claro", TINTA), ("escuro", BRANCO)):
        _cabecalho(nome, olho, partes, tema, cor)


def _cabecalho(nome, olho, partes, tema, cor):
    W, H = 1280, 150
    c = [f'<g class="sobe">' + texto(olho.upper(), W / 2, 34, "texto600", 15, CINZA2, "middle", esp=.18) + "</g>"]
    c.append(linha_titulo(partes, W / 2, 118, 72, .15, cor=cor))
    (SAIDA / f"titulo-{nome}-{tema}.svg").write_text(svg(W, H, "".join(c), rotulo=f"{olho}: " + " ".join(t for t, _ in partes)))


# ---------------------------------------------------------------- Valem: conversa que se monta
def valem():
    W, H = 1280, 600
    c = [fundo_escuro(W, H)]
    c.append(texto("VALEM GESTÃO IMOBILIÁRIA", 64, 78, "texto600", 15, CINZA2, esp=.16))
    c.append(texto("CRM para imobiliárias com", 64, 128, "titulo", 36, BRANCO))
    c.append(texto("agente de IA no WhatsApp.", 64, 172, "titulo", 36, BRANCO))
    linhas = ["Atende o cliente a qualquer hora,", "qualifica antes de oferecer imóvel", "e marca a visita na agenda", "do corretor."]
    for i, l in enumerate(linhas):
        c.append(texto(l, 64, 226 + i * 32, "texto", 20, CINZA))
    c.append(f'<rect x="64" y="378" width="210" height="38" rx="19" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-opacity=".1"/>'
             f'<circle cx="86" cy="397" r="5" fill="#22c55e"/>' + texto("Em produção · v0.50", 100, 403, "texto600", 15, BRANCO))
    c.append(texto("Sócio-fundador", 64, 470, "texto600", 17, DESTAQUE))
    # palco da conversa (loop de 12 s)
    px, py, pw, ph = 600, 56, 616, 488
    c.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="24" fill="#16171b" stroke="#fff" stroke-opacity=".07"/>')
    msgs = [("cli", "Oi! Ainda tem o apê de 2 quartos no centro?"),
            ("ia", "Tem sim. Até quanto você quer pagar por mês?"),
            ("cli", "Até R$ 2 mil."),
            ("ia", "Cabe. Posso marcar a visita sábado, 10h, com o corretor?"),
            ("cli", "Pode!")]
    y = py + 36
    css = ""
    for i, (quem, t) in enumerate(msgs):
        tam = 18
        tw = largura(t, "texto", tam)
        bw, bh = tw + 36, 50 if quem == "cli" else 68
        bx = px + pw - 28 - bw if quem == "cli" else px + 28
        fundo, cor = (DESTAQUE, TINTA) if quem == "cli" else ("#24252b", BRANCO)
        ini, fim = i * 1.4 + .3, 10.6
        a, b = ini / 12 * 100, fim / 12 * 100
        css += (f"@keyframes m{i}{{0%,{a:.1f}%{{opacity:0;transform:translateY(12px)}}{a+4:.1f}%,{b:.1f}%{{opacity:1;transform:none}}"
                f"{min(b+4, 100):.1f}%,100%{{opacity:0;transform:none}}}}.m{i}{{animation:m{i} 12s cubic-bezier(.23,1,.32,1) infinite}}")
        g = f'<g class="m{i}"><rect x="{bx:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="18" fill="{fundo}"/>'
        if quem == "ia":
            g += texto("Assistente · agora", bx + 18, y + 24, "texto", 13, CINZA2)
            g += texto(t, bx + 18, y + 50, "texto", tam, cor)
        else:
            g += texto(t, bx + 18, y + 31, "texto", tam, cor)
        c.append(g + "</g>")
        y += bh + 14
    # selo final
    sel = "Visita marcada na agenda do corretor"
    sw = largura(sel, "texto600", 16) + 40
    a = (len(msgs) * 1.4 + .5) / 12 * 100
    css += (f"@keyframes sel{{0%,{a:.1f}%{{opacity:0;transform:scale(.9)}}{a+4:.1f}%,88.3%{{opacity:1;transform:none}}92%,100%{{opacity:0}}}}"
            ".sel{transform-box:fill-box;transform-origin:center;animation:sel 12s cubic-bezier(.23,1,.32,1) infinite}")
    c.append(f'<g class="sel"><rect x="{px + pw/2 - sw/2:.1f}" y="{y + 6}" width="{sw:.1f}" height="40" rx="20" fill="#22c55e" fill-opacity=".14" stroke="#22c55e" stroke-opacity=".5"/>'
             + texto(sel, px + pw / 2, y + 32, "texto600", 16, "#4ade80", "middle") + "</g>")
    c.append(texto("Exemplo com dados de demonstração", px + pw / 2, py + ph - 18, "texto", 13, CINZA2, "middle"))
    (SAIDA / "valem.svg").write_text(svg(W, H, "".join(c), css, "Valem Gestão Imobiliária: CRM para imobiliárias com agente de IA no WhatsApp. Exemplo de conversa em que a IA qualifica o cliente e marca a visita."))


# ---------------------------------------------------------------- Doma OS: módulos que acendem
def doma():
    W, H = 1280, 520
    c = [f'<rect width="{W}" height="{H}" rx="28" fill="{CLARO}"/><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="28" fill="none" stroke="#000" stroke-opacity=".06"/>']
    c.append(texto("DOMA OS", 64, 78, "texto600", 15, CINZA2, esp=.16))
    c.append(texto("O sistema interno da", 64, 128, "titulo", 36, TINTA))
    c.append(texto("equipe Doma.", 64, 172, "titulo", 36, TINTA))
    for i, l in enumerate(["Tudo o que a equipe usa por dentro,", "mais as automações do dia a dia.", "Não é o ERP Doma."]):
        c.append(texto(l, 64, 226 + i * 32, "texto", 20, "#52525b"))
    c.append(f'<rect x="64" y="346" width="234" height="38" rx="19" fill="#fff" stroke="#000" stroke-opacity=".08"/>'
             f'<circle cx="86" cy="365" r="5" fill="#16a34a"/>' + texto("Em produção · 17 módulos", 100, 371, "texto600", 15, TINTA))
    c.append(texto("Desenvolvedor do sistema", 64, 440, "texto600", 17, "#a16207"))
    mods = [("Suporte", "IA sugere a resposta"), ("Implantação", "cliente novo, etapa por etapa"),
            ("Financeiro", "cobranças ligadas ao ERP"), ("Tarefas", "automações com aprovação"),
            ("Marketing", "da ideia ao conteúdo"), ("Produtos", "para os clientes da Doma"),
            ("Integrações", "com o ERP, quando precisa"), ("Sob medida", "funções da equipe")]
    x0, y0, cw, ch, gap = 600, 56, 296, 92, 16
    css = ""
    for i, (t, s) in enumerate(mods):
        col, lin = i % 2, i // 2
        x, y = x0 + col * (cw + gap), y0 + lin * (ch + gap)
        ini = .3 + i * .35
        css += f".d{i}{{animation:surge .6s cubic-bezier(.23,1,.32,1) {ini:.2f}s both}}"
        c.append(f'<g class="d{i}"><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="20" fill="#fff" stroke="#000" stroke-opacity=".07"/>'
                 f'<circle cx="{x+28}" cy="{y+34}" r="6" fill="{DESTAQUE}"/>'
                 + texto(t, x + 46, y + 41, "titulo", 21, TINTA) + texto(s, x + 22, y + 72, "texto", 16, "#71717a") + "</g>")
    (SAIDA / "doma.svg").write_text(svg(W, H, "".join(c), css, "Doma OS: o sistema interno da equipe Doma. Suporte, implantação, financeiro, tarefas, marketing, produtos, integrações com o ERP e funções sob medida. Não é o ERP Doma."))


# ---------------------------------------------------------------- projetos
def projetos():
    W, H = 1280, 330
    itens = [("CUMPRO", "Tarefas, agenda e rotinas ligadas à IA. Nada muda sem o meu sim.", "uso diário", "#22c55e"),
             ("Kit de sites", "Site completo em um comando: SEO, testes no celular e prévia.", "3 sites em dez/2026", "#22c55e"),
             ("Gestão rural com IA", "Agentes de IA para nutrição animal e o dia a dia da fazenda.", "em construção", DESTAQUE),
             ("Plugins de IA", "Comandos para o Claude Code: testes guiados, PRD e regras de negócio.", "em uso", "#22c55e")]
    cw, ch, gap = 302, 330, 24
    c, css = [], ""
    for i, (t, d, st, cor) in enumerate(itens):
        x = i * (cw + gap) + 2
        css += f".p{i}{{animation:surge .7s cubic-bezier(.23,1,.32,1) {.15 + i*.2:.2f}s both}}"
        g = (f'<g class="p{i}"><rect x="{x}" y="8" width="{cw - 4}" height="{ch}" rx="24" fill="{TINTA}" stroke="#fff" stroke-opacity=".08"/>'
             f'<text x="{x+28}" y="78" font-family="monospace" font-size="15" fill="{CINZA2}">0{i+1}</text>'
             + texto(t, x + 28, 136, "titulo", 26, BRANCO))
        # quebra a descrição em linhas de ~28 caracteres
        palavras, linhas, l = d.split(), [], ""
        for p in palavras:
            if largura((l + " " + p).strip(), "texto", 18) > cw - 60:
                linhas.append(l); l = p
            else:
                l = (l + " " + p).strip()
        linhas.append(l)
        for j, ln in enumerate(linhas):
            g += texto(ln, x + 28, 182 + j * 28, "texto", 18, CINZA)
        sw = largura(st, "texto600", 14) + 44
        g += (f'<rect x="{x+28}" y="{ch - 56}" width="{sw:.1f}" height="34" rx="17" fill="#fff" fill-opacity=".05" stroke="#fff" stroke-opacity=".1"/>'
              f'<circle cx="{x+46}" cy="{ch - 39}" r="5" fill="{cor}"/>' + texto(st, x + 58, ch - 34, "texto600", 14, BRANCO))
        c.append(g + "</g>")
    (SAIDA / "projetos.svg").write_text(svg(W, H + 16, "".join(c), css, "Projetos próprios: CUMPRO, kit de sites, gestão rural com IA e plugins para Claude Code."))


# ---------------------------------------------------------------- método
def metodo():
    W, H = 1280, 330
    passos = [("Entender", "o processo que mais|pesa, com o dono."), ("Escrever", "o processo e os|números que provam."),
              ("Construir", "mostrando funcionando|a cada etapa."), ("Colocar a IA", "só no que se repete,|com teste.")]
    c = [fundo_escuro(W, H)]
    y = 110
    x0, x1 = 160, W - 160
    passo = (x1 - x0) / 3
    c.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#2a2a2e" stroke-width="2"/>')
    c.append(f'<line class="trilho" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{DESTAQUE}" stroke-width="2" stroke-dasharray="{x1-x0}"/>')
    css = f".trilho{{animation:trilho 2.2s cubic-bezier(.23,1,.32,1) .3s both}}@keyframes trilho{{from{{stroke-dashoffset:{x1-x0}}}to{{stroke-dashoffset:0}}}}"
    for i, (t, d) in enumerate(passos):
        x = x0 + i * passo
        css += f".s{i}{{animation:surge .6s cubic-bezier(.23,1,.32,1) {.3 + i*.55:.2f}s both}}"
        c.append(f'<g class="s{i}"><circle cx="{x:.1f}" cy="{y}" r="26" fill="{DESTAQUE}"/>'
                 + texto(str(i + 1), x, y + 9, "titulo", 24, TINTA, "middle")
                 + texto(t, x, y + 82, "titulo", 26, BRANCO, "middle"))
        for j, ln in enumerate(d.split("|")):
            c[-1] += texto(ln, x, y + 120 + j * 28, "texto", 18, CINZA, "middle")
        c[-1] += "</g>"
    (SAIDA / "metodo.svg").write_text(svg(W, H, "".join(c), css, "Como eu trabalho: entender, escrever, construir e colocar a IA só no que se repete."))


if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "capa.svg").write_text(capa())
    valem(); doma(); projetos(); metodo()
    cabecalho("rodando", "O que eu construí", [("SISTEMAS", 0), ("QUE", 0), ("ESTÃO", 1), ("RODANDO.", 1)])
    cabecalho("projetos", "Projetos próprios", [("O", 0), ("QUE", 0), ("EU", 0), ("USO", 1), ("TODO", 1), ("DIA.", 1)])
    cabecalho("metodo", "Como eu trabalho", [("QUATRO", 0), ("PASSOS,", 0), ("SEM", 1), ("MÁGICA.", 1)])
    for r, n, d in [("Ver o meu site", "site", True), ("Falar no WhatsApp", "whatsapp", False), ("Instagram", "instagram", False), ("LinkedIn", "linkedin", False)]:
        botao(r, n, d)
    for p in sorted(SAIDA.glob("*.svg")):
        print(f"{p.name:24} {p.stat().st_size//1024:>4} KB")
