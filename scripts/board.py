"""Desenha a placa de circuito do perfil em SVG, uma peca por arquivo.

Uso: python scripts/board.py PASTA_DAS_FONTES PASTA_DE_SAIDA
Fontes (Google Fonts): Sansita-BlackItalic.ttf e SchibstedGrotesk-SemiBold.ttf.
O texto vira curva, entao o SVG nao depende de fonte instalada. A animacao e so CSS.
"""
import math
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
TITLE = TTFont(FONTS / "Sansita-BlackItalic.ttf")
LABEL = TTFont(FONTS / "SchibstedGrotesk-SemiBold.ttf")

MASK, COPPER, DEEP = "#1F55D6", "#3C72EE", "#1846B8"
GOLD, SILK, CHIP, SCREEN, GREY = "#FFC93C", "#FFFFFF", "#1B1C1E", "#0C0D0F", "#5A5D63"
BUS = (104, 124, 144)  # trilhas que passam de uma peca para a outra

CSS = """
@keyframes run{0%{stroke-dashoffset:12}70%,100%{stroke-dashoffset:-101}}
@keyframes blink{0%,60%,100%{opacity:1}70%,90%{opacity:.25}}
@keyframes pop{0%,4%{opacity:0;transform:translateY(10px)}10%,92%{opacity:1;transform:none}98%,100%{opacity:0}}
@keyframes sweep{0%{transform:translateX(0)}60%,100%{transform:translateX(var(--w))}}
@keyframes turn{0%,30%{opacity:1}34%,96%{opacity:0}100%{opacity:1}}
.p{stroke-dasharray:12 200;stroke-dashoffset:12;animation:run 3.6s linear infinite}
.led{animation:blink 2.4s infinite}.pop{animation:pop 7s infinite backwards}
.sw{animation:sweep 7s linear infinite}.turn{animation:turn 6s infinite backwards}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.p{display:none}}
"""


def width(s, size, font):
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in s) * size / font["head"].unitsPerEm


def text(s, x, y, size, fill=SILK, font=LABEL, anchor="start", extra=""):
    k, cmap, glyphs = size / font["head"].unitsPerEm, font.getBestCmap(), font.getGlyphSet()
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * width(s, size, font)
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        name = cmap[ord(c)]
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += font["hmtx"][name][0] * k
    return f'<path fill="{fill}" d="{pen.getCommands()}" {extra}/>'


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def line(pts, pulse=None, w=5, color=COPPER):
    d = "M" + "L".join(f"{x} {y}" for x, y in pts)
    out = f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round"/>'
    if pulse is not None:
        out += (f'<path class="p" pathLength="100" style="animation-delay:{pulse}s" d="{d}" fill="none" '
                f'stroke="{GOLD}" stroke-width="{w}" stroke-linejoin="round"/>')
    return out


def via(x, y, r=9):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{GOLD}"/><circle cx="{x}" cy="{y}" r="{r*.45:.1f}" fill="{DEEP}"/>'


def pins(x, y, w, h, n_side, n_top=0, length=14, thick=12):
    out = ""
    for i in range(n_side):
        py = y + (i + 1) * h / (n_side + 1) - thick / 2
        out += rect(x - length, round(py, 1), length, thick, GOLD, 2) + rect(x + w, round(py, 1), length, thick, GOLD, 2)
    for i in range(n_top):
        px = x + (i + 1) * w / (n_top + 1) - thick / 2
        out += rect(round(px, 1), y - length, thick, length, GOLD, 2) + rect(round(px, 1), y + h, thick, length, GOLD, 2)
    return out


def pop(delay, body):
    return f'<g class="pop" style="animation-delay:{delay}s">{body}</g>'


def svg(name, w, h, title, body, shape=None):
    shape = shape or rect(0, 0, w, h, "#fff")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
        f"<title>{title}</title><style>{CSS}</style>"
        f'<mask id="m"><rect width="{w}" height="{h}" fill="#000"/>{shape}</mask>'
        f'<g mask="url(#m)">{rect(0, 0, w, h, MASK)}{body}</g></svg>', encoding="utf-8")


# ---------------------------------------------------------------- topo
def hero(lang, t):
    W, H = 1000, 456
    b = ""
    cx, cy, s = 706, 92, 208
    # barramento que desce para os chips
    for i, x in enumerate(BUS):
        px, y = cx + 39 + i * 26, 398 - i * 12
        b += line([(px, cy + s), (px, y - 10), (px - 10, y), (x + 10, y), (x, y + 10), (x, H)], i * .35)
    for i, x in enumerate(BUS):
        px, x2 = cx + 143 + i * 26, 500 + x
        y = 440 - i * 12
        b += line([(px, cy + s), (px, y - 8), (px - 8, y), (x2 + 8, y), (x2, y + 8), (x2, H)], .5 + i * .35)
    # trilhas soltas: do processador para as bordas
    for i in range(3):
        y, up = cy + 38 + i * 64, (-1, 1, 1)[i]
        x = 962 - (0, 14, 0)[i]
        b += line([(cx + s, y), (x - 18, y), (x, y + 18 * up), (x, y + 34 * up)], .4 * i, 4) + via(x, y + 40 * up, 7)
    for i in range(3):
        y, x = cy + 38 + i * 26, cx - 34 - i * 16
        b += line([(cx, y), (x + 10, y), (x, y - 10), (x, 42 + i * 14), (x - 10, 32 + i * 14), (400 - i * 90, 32 + i * 14)], .3 + i * .5, 4)
        b += via(394 - i * 90, 32 + i * 14, 7)
    # processador
    b += pins(cx, cy, s, s, 7, 7, 16, 13)
    b += rect(cx, cy, s, s, CHIP, 10) + rect(cx + 24, cy + 24, s - 48, s - 48, "#2B2D31", 8)
    b += f'<circle cx="{cx+17}" cy="{cy+17}" r="5" fill="{GOLD}"/>'
    b += text("JM", cx + s / 2 - 4, cy + 126, 88, GOLD, TITLE, "middle")
    b += text(t["cpu"], cx + s / 2, cy + 158, 17, SILK, LABEL, "middle")
    # nome em ouro exposto
    b += text("João", 72, 208, 111, GOLD, TITLE) + text("Montagner", 68, 304, 111, GOLD, TITLE)
    b += text(t["tag"], 74, 358, 31, SILK)
    # leds
    for i in range(3):
        b += rect(420 + i * 34, 142, 20, 34, "#fff", 4, f'class="led" style="animation-delay:{i*.5}s"')
        b += rect(420 + i * 34, 138, 20, 7, GOLD, 2) + rect(420 + i * 34, 173, 20, 7, GOLD, 2)
    b += text("D1", 421, 200, 15) + text("D2", 455, 200, 15) + text("D3", 489, 200, 15)
    holes = ""
    for x, y in ((34, 34), (966, 34)):
        b += f'<circle cx="{x}" cy="{y}" r="22" fill="{GOLD}"/>'
        holes += f'<circle cx="{x}" cy="{y}" r="12" fill="#000"/>'
    shape = f'<path d="M0 {H}V28Q0 0 28 0H{W-28}Q{W} 0 {W} 28V{H}Z" fill="#fff"/>{holes}'
    svg(f"topo-{lang}", W, H, t["hero_alt"], b, shape)


# ---------------------------------------------------------------- chips
def module(name, lang, ref, title, status, screen, alt, phase):
    W, H = 500, 372
    x, y, w, h = 44, 34, 412, 272
    b = ""
    for i, bx in enumerate(BUS):
        b += line([(bx, 0), (bx, y)], phase + i * .35) + line([(bx, y + h), (bx, H)], phase + 1.4 + i * .35)
        b += rect(bx - 6, y - 12, 12, 12, GOLD, 2) + rect(bx - 6, y + h, 12, 12, GOLD, 2)
    b += pins(x, y, w, h, 9)
    for i in (1, 4, 7):
        py = y + (i + 1) * h / 10
        b += line([(x - 14, py), (14, py), (0, py - 14)], None, 4) + line([(x + w + 14, py), (W - 14, py), (W, py - 14)], None, 4)
    b += rect(x, y, w, h, CHIP, 12) + f'<circle cx="{x+16}" cy="{y+h-16}" r="6" fill="{GREY}"/>'
    b += rect(x + 18, y + 18, w - 36, 166, SCREEN, 8)
    b += f'<g transform="translate({x+18} {y+18})">{screen}</g>'
    size = 46
    while width(title, size, TITLE) > w - 60:
        size -= 1
    b += text(title, x + w / 2, y + 240, size, GOLD, TITLE, "middle")
    b += text(ref, 46, 346, 22) + text(status, 454, 346, 22, SILK, LABEL, "end")
    svg(f"{name}-{lang}", W, H, alt, b)


def scr_signalcut():
    # um quadro largo vira tres verticais com legenda
    def scene(x, y, w, h):
        return (rect(x, y, w, h, "#2F6BFF", 5) + f'<circle cx="{x+w*.7:.0f}" cy="{y+h*.3:.0f}" r="{h*.12:.0f}" fill="{GOLD}"/>'
                f'<path d="M{x} {y+h-4}V{y+h*.72:.0f}L{x+w*.32:.0f} {y+h*.42:.0f}L{x+w*.55:.0f} {y+h*.68:.0f}L{x+w*.75:.0f} {y+h*.52:.0f}L{x+w} {y+h*.8:.0f}V{y+h-4}Z" fill="#fff"/>')
    o = scene(18, 38, 160, 90) + rect(18, 138, 160, 6, "#33363B", 3)
    o += f'<g class="sw" style="--w:157px">{rect(16, 30, 4, 120, GOLD, 2)}</g>'
    for i in range(3):
        x = 204 + i * 56
        body = scene(x, 38, 48, 90) + rect(x + 6, 100, 36, 7, CHIP, 2) + rect(x + 11, 111, 26, 7, CHIP, 2)
        o += pop(.8 + i * 1.3, body)
    return o


def scr_stream():
    o, groups = "", ["", "", ""]
    for i in range(46):
        a = 18 + 46 * abs(math.sin(i * .55) * math.cos(i * .21)) + 12 * abs(math.sin(i * 1.9))
        if i in range(8, 15) or i in range(23, 30) or i in range(36, 43):
            a += 18
        x = 16 + i * 7.6
        bar = lambda c: rect(round(x, 1), round(76 - a / 1.6, 1), 4.6, round(a * 1.25, 1), c, 2)
        o += bar(GREY)
        for g, r in enumerate((range(8, 15), range(23, 30), range(36, 43))):
            if i in r:
                groups[g] += bar(GOLD)
    for g, start in enumerate((8, 23, 36)):
        x = 16 + start * 7.6 - 6
        frame = f'<rect x="{x:.1f}" y="16" width="62" height="122" rx="6" fill="none" stroke="{GOLD}" stroke-width="3"/>'
        tick = f'<path d="M{x+22:.1f} 150l7 7 12-13" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        o += f'<g class="turn" style="animation-delay:{g*2 - 6}s">{groups[g]}{frame}{tick}</g>'
    return o


def scr_chat(t):
    o = (rect(318, 12, 44, 30, MASK, 12) + text(t[0], 340, 33, 18, SILK, LABEL, "middle"))
    row, x = rect(14, 34, round(width(t[1], 18, LABEL)) + 28, 32, "#33363B", 12) + text(t[1], 28, 56, 18), 14
    for label in t[2:5]:
        w = width(label, 17, LABEL) + 26
        row += f'<rect x="{x}" y="74" width="{w:.0f}" height="30" rx="15" fill="none" stroke="{GOLD}" stroke-width="2.5"/>' + text(label, x + 13, 95, 17, GOLD)
        x += round(w) + 8
    o += row
    w = width(t[4], 18, LABEL) + 28
    o += pop(.9, rect(round(362 - w), 112, round(w), 30, MASK, 12) + text(t[4], 348, 133, 18, SILK, LABEL, "end"))
    dots = "".join(f'<circle cx="{34+i*16}" cy="145" r="4.5" fill="#fff" class="led" style="animation-delay:{i*.25}s"/>' for i in range(3))
    return o + pop(2.2, rect(14, 130, 72, 30, "#33363B", 12) + dots)


def scr_gifted(t):
    wave = "".join(rect(64 + i * 9, 44 - h / 2, 5, h, SILK, 2) for i, h in enumerate((10, 22, 14, 30, 18, 34, 12, 26, 16, 30, 10, 20, 12)))
    mic = f'<rect x="33" y="28" width="12" height="20" rx="6" fill="{CHIP}"/><path d="M28 40a11 11 0 0 0 22 0M39 51v7" stroke="{CHIP}" stroke-width="3" fill="none" stroke-linecap="round"/>'
    o = (rect(14, 16, 186, 56, MASK, 28) + f'<circle cx="39" cy="44" r="21" fill="{GOLD}"/>' + mic + wave)
    o += pop(.6, f'<path d="M218 44h34v22m-9-9 9 9 9-9" stroke="{GOLD}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    o += rect(14, 84, 348, 70, SILK, 6) + rect(14, 84, 348, 32, "#D9DCE3", 6)
    for x, s in zip((26, 176, 268), t[:3]):
        o += text(s, x, 107, 18, CHIP)
    for x in (164, 256):
        o += rect(x, 84, 2, 70, "#AEB3BD")
    for i, (x, s) in enumerate(zip((26, 176, 268), t[3:])):
        o += pop(1.2 + i * .5, text(s, x, 143, 18, CHIP))
    return o


# ---------------------------------------------------------------- base
def base(lang, t):
    W, H = 1000, 330
    b = ""
    for i, x in enumerate(BUS):
        for off in (0, 500):
            b += line([(x + off, 0), (x + off, 40)], 2.8 + i * .3)
            b += via(x + off, 44, 8)
    b += text(t["study"], 66, 118, 54, GOLD, TITLE)
    # pentes de memoria: o que esta em estudo
    x = 66
    for i, s in enumerate(t["study_items"]):
        w = round(width(s, 27, LABEL)) + 56
        b += rect(x, 146, w, 62, CHIP, 6)
        n = int((w - 20) // 14)
        for k in range(n):
            b += rect(round(x + (w - n * 14) / 2 + k * 14 + 2, 1), 200, 9, 16, GOLD, 1)
        b += text(s, x + w / 2, 184, 27, SILK, LABEL, "middle")
        b += rect(x + 12, 156, 8, 8, "#6BE38B", 4, f'class="led" style="animation-delay:{i*.4}s"')
        x += w + 22
    # componentes: ferramentas
    x = 1000 - 66
    b += text(t["place"], 934, 104, 20, SILK, LABEL, "end") + text("PLACA JM  REV 2026" if lang == "pt" else "JM BOARD  REV 2026", 934, 76, 20, SILK, LABEL, "end")
    # contatos dourados na borda
    x0 = 90
    while x0 < 910:
        if not 584 < x0 < 634:
            b += rect(x0, 262, 20, 68, GOLD, 3)
            b += line([(x0 + 10, 262), (x0 + 10, 244)], None, 4)
        x0 += 30
    holes = '<rect x="606" y="276" width="24" height="60" rx="4" fill="#000"/>'
    shape = f'<path d="M0 0H{W}V222Q{W} 250 {W-28} 250H924V{H-6}Q924 {H} 918 {H}H82Q76 {H} 76 {H-6}V250H28Q0 250 0 222Z" fill="#fff"/>{holes}'
    svg(f"base-{lang}", W, H, t["base_alt"], b, shape)


T = {
    "pt": dict(cpu="AUTOMAÇÃO E IA", tag="Ferramentas com Python, React e IA",
               hero_alt="João Montagner. Ferramentas com Python, React e IA. Desenho de uma placa de circuito azul com um processador escrito JM.",
               study="Estudando agora", study_items=["ADS na PUCRS", "Algoritmos em C", "Algoritmos em C++"],
               place="FEITA EM SÃO GABRIEL, RS", base_alt="Estudando agora: ADS na PUCRS, algoritmos em C e algoritmos em C++.",
               dev="EM DESENVOLVIMENTO", proto="PROTÓTIPO", bot="TESTE SEM INSTAGRAM", chat="Chatbot Prime Prep",
               alts=["SignalCut: um vídeo largo vira três clipes verticais com legenda.", "AI Stream Editor: trechos de uma onda de áudio são marcados como corte.",
                     "Chatbot Prime Prep: uma conversa por menus.", "Gifted: um áudio vira uma linha de planilha."],
               talk=["oi", "Como posso ajudar?", "Concursos", "Valores", "Matrícula"],
               sheet=["Produto", "Preço", "Data", "Folha A4", "R$ 30", "23/12"]),
    "en": dict(cpu="AUTOMATION, AI", tag="Tools built with Python, React and AI",
               hero_alt="João Montagner. Tools built with Python, React and AI. Drawing of a blue circuit board with a processor labelled JM.",
               study="Studying now", study_items=["PUCRS degree", "Algorithms in C", "Algorithms in C++"],
               place="MADE IN SÃO GABRIEL, BRAZIL", base_alt="Studying now: systems degree at PUCRS, algorithms in C and algorithms in C++.",
               dev="IN DEVELOPMENT", proto="PROTOTYPE", bot="RUNS WITHOUT INSTAGRAM", chat="Prime Prep Chatbot",
               alts=["SignalCut: a wide video becomes three captioned vertical clips.", "AI Stream Editor: parts of an audio wave are marked as clips.",
                     "Prime Prep chatbot: a menu-based conversation.", "Gifted: a voice note becomes a spreadsheet row."],
               talk=["hi", "How can I help?", "Exams", "Prices", "Enroll"],
               sheet=["Product", "Price", "Date", "A4 paper", "R$ 30", "Dec 23"]),
}

for lang, t in T.items():
    hero(lang, t)
    module("signalcut", lang, "U1", "SignalCut", t["dev"], scr_signalcut(), t["alts"][0], 1.2)
    module("ai-stream-editor", lang, "U2", "AI Stream Editor", t["proto"], scr_stream(), t["alts"][1], 1.6)
    module("chatbot", lang, "U3", t["chat"], t["bot"], scr_chat(t["talk"]), t["alts"][2], 2)
    module("gifted", lang, "U4", "Gifted", t["proto"], scr_gifted(t["sheet"]), t["alts"][3], 2.4)
    base(lang, t)
