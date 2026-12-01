#!/usr/bin/env python3
"""Genera el sitio estático de IM3D Arquitectura en ./site a partir de data.json.

Estética: la del Portafolio IM3D 2026 — fondo blanco, PT Mono, grises casi negros,
fotos a todo lo ancho con una franja blanca de rótulo y fichas tipográficas.

Uso:   python3 gen.py            (escribe en fuente/site)
       cp -r site/. ..           (copia el resultado a la raíz del repositorio)
Requiere Pillow solo para crear las tiras del índice (img/tiras); sin Pillow usa la foto completa.
"""
import json, os, re, shutil, html

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
OUT = os.path.join(ROOT, "site")
CDN = "https://dkemhji6i1k0x.cloudfront.net/000_clients/913095/"
DOMAIN = "www.im3darquitectura.com"
TINTA = "#1f1f1f"

data = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))

# --------------------------------------------------------------------------
# Imágenes (url remota -> ruta local)
images = {}
PREVIEW = os.environ.get("PREVIEW") == "1"   # usar las imágenes remotas (solo para previsualizar)
def img(name, folder="page"):
    local = f"img/{name}"
    images[local] = CDN + f"{folder}/{name}"
    return images[local] if PREVIEW else "/" + local

LOGO = "/img/logo-im3d.png"                      # logo en su color original, para fondo blanco
img("913095UH02ypYh.png", "file")               # (logo blanco anterior: se conserva en img/)
FAVICON_ICO = img("32x32-91309542cNJvja.ico", "file")
FAVICON_PNG = img("196x196-91309542cNJvja.jpg", "file")

T = {
    "es": dict(
        items=[("INICIO", "/"), ("PROYECTOS", "/proyectos/"), ("ESTUDIO", "/estudio/"), ("CONTACTO", "/contacto/"), ("EN", "/home/")],
        footer="© 2025 IM3D Arquitectura | TODOS LOS DERECHOS RESERVADOS", lang="es",
        desc="Estudio de Arquitectura e interiorismo especializado en visualización 3D",
        inicio="/", proyectos="/proyectos/", contacto="/contacto/",
        hero="ESTUDIO DE ARQUITECTURA", hero_sub="INTERIORISMO · VISUALIZACIÓN 3D",
        ver_proyectos="VER PROYECTOS", ver_proyecto="VER PROYECTO", ver_todos="VER TODOS LOS PROYECTOS",
        proyectos_t="PROYECTOS", proyecto="PROYECTO", n_proy="PROYECTOS",
        ubicacion="UBICACIÓN", anterior="ANTERIOR", siguiente="SIGUIENTE", todos="TODOS LOS PROYECTOS",
        intro="Estudio de arquitectura e interiorismo especializado en visualización 3D.",
        contacto_t="CONTACTO", enviado="Gracias, tu mensaje fue enviado.", sede="Envigado, Antioquia · Colombia",
        nf="Página no encontrada", menu="Menú",
    ),
    "en": dict(
        items=[("HOME", "/home/"), ("PROJECTS", "/projects/"), ("STUDIO", "/studio/"), ("CONTACT", "/contact/"), ("ES", "/")],
        footer="© 2025 IM3D Arquitectura | ALL RIGHTS RESERVED.", lang="en",
        desc="Architecture and interior design studio specialized in 3D visualization",
        inicio="/home/", proyectos="/projects/", contacto="/contact/",
        hero="ARCHITECTURE STUDIO", hero_sub="INTERIOR DESIGN · 3D VISUALIZATION",
        ver_proyectos="VIEW PROJECTS", ver_proyecto="VIEW PROJECT", ver_todos="VIEW ALL PROJECTS",
        proyectos_t="PROJECTS", proyecto="PROJECT", n_proy="PROJECTS",
        ubicacion="LOCATION", anterior="PREVIOUS", siguiente="NEXT", todos="ALL PROJECTS",
        intro="Architecture and interior design studio specialized in 3D visualization.",
        contacto_t="CONTACT", enviado="Thank you, your message was sent.", sede="Envigado, Antioquia · Colombia",
        nf="Page not found", menu="Menu",
    ),
}
EN_PAGES = {"home", "projects", "studio", "contact"}
def lang_of(uri):
    return "en" if (uri in EN_PAGES or uri.endswith("-en")) else "es"

# Rótulos de las portadas del inicio (por nombre de archivo): casa, ubicación y página del proyecto
# (el último dato es el punto de la foto que debe quedar visible cuando el celular la recorta)
PORTADAS = {
    "ia-": ("CASA IA", "Villavicencio, Meta", "casaia-es", "72% 50%"),
    "rq-": ("CASA RQ", "Rionegro, Antioquia", None, "55% 50%"),
    "le-house": ("LE HOUSE", "El Retiro, Antioquia", "lehouse-es", "50% 50%"),
    "serena": ("CASA SERENA", "Envigado, Antioquia", "casaserena-es", "50% 50%"),
    "toga": ("CASA TOGA", "El Retiro, Antioquia", "casatoga-es", "50% 50%"),
    "casa-e": ("CASA E", "Envigado, Antioquia", "casae-es", "60% 50%"),
}

e = lambda s: html.escape(s, quote=True)

# --------------------------------------------------------------------------
# Ficha de cada proyecto a partir de los párrafos de su galería
def limpia(s):
    s = re.sub(r"^\d+px\|", "", s)
    return re.sub(r"\s+", " ", s.replace("**", "")).strip()

def m2(s):
    return re.sub(r"(\d)\s*M2\b", r"\1 m²", s, flags=re.I).replace(" | ", " · ")

def ficha(uri):
    page = data[uri]
    gal = next(s for s in page["S"] if s["t"] == "gallery")
    filas, lugar, area = [], [], ""
    for p in gal["p"]:
        if p.startswith("28px|") or not p.strip() or p == "---":
            continue
        m = re.match(r"^(?:\d+px\|)?\*\*(.+?)\*\*(.*)$", p)
        if m:
            etiqueta = m.group(1).strip(" :")
            valor = m2(m.group(2).strip(" :"))
            filas.append((etiqueta, valor))
            a = re.search(r"(\d[\d.,]*)\s*m²", valor)
            if a and not area and etiqueta.lower().startswith(("tipo", "type")):
                area = a.group(1) + " m²"
        else:
            lugar = [x.strip() for x in limpia(p).split("|") if x.strip()]
    return dict(titulo=page["T"], filas=filas, lugar=lugar, area=area, fotos=gal["g"])

def lugar_largo(l):
    return (", ".join(l[:2]) + (" · " + " · ".join(l[2:]) if len(l) > 2 else "")) if l else ""
def lugar_corto(l):
    return ", ".join(l[:2]) if l else ""

def nombre_lineas(t):
    """'CASA EL CANTÓN' -> ['CASA', 'EL CANTÓN']; los nombres de una palabra quedan en una línea."""
    return t.split(" ", 1)

# Tiras verticales del índice (recorte central), para no cargar 31 fotos grandes
def tira(name):
    src = os.path.join(REPO, "img", name)
    dst_rel = f"img/tiras/{os.path.splitext(name)[0]}.jpg"
    if PREVIEW or not os.path.exists(src):
        return img(name)
    try:
        from PIL import Image
    except ImportError:
        return img(name)
    dst = os.path.join(OUT, dst_rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src).convert("RGB")
    w, h = im.size
    cw = min(w, round(h * 0.56))
    im = im.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h))
    im.thumbnail((560, 1000))
    im.save(dst, "JPEG", quality=80, optimize=True, progressive=True)
    img(name)                       # la foto completa sigue en la lista de imágenes
    return "/" + dst_rel

# --------------------------------------------------------------------------
def layout(uri, title, body, lang, extra_class=""):
    t = T[lang]
    cur = "/" if uri == "inicio" else f"/{uri}/"
    nav = []
    for label, href in t["items"]:
        cls = []
        if href == cur or (href == t["proyectos"] and (uri.endswith("-es") or uri.endswith("-en") or uri == "casa")):
            cls.append("activo")
        if label in ("EN", "ES"):
            cls.append("idioma")
        c = f' class="{" ".join(cls)}"' if cls else ""
        nav.append(f'<li><a href="{href}"{c}>{e(label)}</a></li>')
    canonical = f"https://{DOMAIN}{cur}"
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(t['desc'])}">
<meta name="theme-color" content="#ffffff">
<link rel="canonical" href="{canonical}">
<meta property="og:site_name" content="IM3D Arquitectura">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<link rel="icon" href="{FAVICON_ICO}">
<link rel="apple-touch-icon" href="{FAVICON_PNG}">
<link rel="preload" href="/fuentes/PTMono-Regular.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/css/estilo.css">
</head>
<body class="{extra_class}">
<header class="cabecera">
  <a class="logo" href="{t['inicio']}"><img src="{LOGO}" width="464" height="264" alt="IM3D Arquitectura"></a>
  <button class="menu-btn" aria-label="{t['menu']}" aria-expanded="false"><span></span><span></span><span></span></button>
  <nav class="menu"><ul>{''.join(nav)}</ul></nav>
</header>
<main>
{body}
</main>
<footer class="pie">
  <span>{e(t['footer'])}</span>
  <a href="https://www.instagram.com/im3darquitectura/" target="_blank" rel="noopener">INSTAGRAM</a>
</footer>
<div class="lightbox" id="lightbox" hidden>
  <button class="lb-cerrar" aria-label="Cerrar">&times;</button>
  <button class="lb-prev" aria-label="Anterior">&#8249;</button>
  <img alt="">
  <button class="lb-next" aria-label="Siguiente">&#8250;</button>
</div>
<script src="/js/sitio.js" defer></script>
</body>
</html>
"""

def franja(izq, folio, der="IM3D ARQUITECTURA", enlace=None):
    """Franja blanca bajo cada lámina: rótulo a la izquierda; firma (o enlace) y folio a la derecha."""
    d = f'<a class="franja-ir" href="{enlace[1]}">{e(enlace[0])} <span aria-hidden="true">→</span></a>' if enlace else f'<span class="franja-firma">{e(der)}</span>'
    return f'<div class="franja"><div class="franja-izq">{izq}</div><div class="franja-der">{d}<b class="folio">{folio}</b></div></div>'

def rotulo(nombre, lugar=""):
    l = f'<span class="rotulo-lugar">{e(lugar)}</span>' if lugar else ""
    return f'<b class="rotulo-nombre">{e(nombre)}</b>{l}'

def indice(col, lang, limite=None):
    """Índice de proyectos en tiras verticales, como la página PROYECTOS del portafolio."""
    t = T[lang]
    items = col[:limite] if limite else col
    cards = []
    for i, (suri, title, thumb) in enumerate(items, 1):
        f = ficha(suri)
        nombre = "<br>".join(e(x) for x in nombre_lineas(title))
        meta = "".join(f"<span>{e(x)}</span>" for x in (f["lugar"][0] if f["lugar"] else "", f["area"]) if x)
        cards.append(
            f'<a class="tira" href="/{suri}/"><span class="tira-img"><img src="{tira(thumb)}" loading="{"eager" if i <= 8 else "lazy"}" alt="{e(title)}"></span>'
            f'<span class="tira-num">{i:02d}</span><b class="tira-nombre">{nombre}</b><span class="tira-meta">{meta}</span></a>')
    return '<div class="indice">' + "\n".join(cards) + "</div>"

def cabeza_seccion(titulo, derecha, intro=""):
    i = f'<p class="seccion-intro">{e(intro)}</p>' if intro else ""
    return f'<div class="seccion-cabeza"><h1>{e(titulo)}</h1><span>{e(derecha)}</span></div>{i}'

def render_inicio(uri, page, lang):
    t = T[lang]
    covers = [s for s in page["S"] if s["t"] == "cover"]
    col = data["proyectos" if lang == "es" else "projects"]["S"][0]["c"]
    parts = []
    for i, s in enumerate(covers, 1):
        cap = next((v for k, v in PORTADAS.items() if s["img"].startswith(k)), None)
        foco = f' style="object-position:{cap[3]}"' if cap else ""
        if cap and lang == "es":
            nombre, lugar, dest = cap[:3]
            enlace = (t["ver_proyecto"], f"/{dest}/") if dest else None
            izq = rotulo(nombre, lugar)
            href = f"/{dest}/" if dest else t["proyectos"]
        else:
            izq, enlace, href = rotulo("IM3D ARQUITECTURA"), (t["ver_proyectos"], t["proyectos"]), t["proyectos"]
            nombre = "IM3D Arquitectura"
        cls = "banda banda-hero" if i == 1 else "banda"
        parts.append(f'<section class="lamina"><a class="{cls}" href="{href}"><img src="{img(s["img"])}"{foco} loading="{"eager" if i == 1 else "lazy"}" alt="{e(nombre)}"></a>')
        if i == 1:
            parts.append(
                f'<div class="franja franja-hero"><div class="franja-izq"><b class="hero-titulo">{e(t["hero"])}</b><span class="hero-sub">{e(t["hero_sub"])}</span></div>'
                f'<div class="franja-der"><a class="hero-ir" href="{t["proyectos"]}">{e(t["ver_proyectos"])} <span aria-hidden="true">→</span></a><span class="hero-sub">{e(t["sede"])}</span></div></div>')
        parts.append(franja(izq, f"{i:02d}", enlace=enlace) + "</section>")
    parts.append(f'<section class="seccion">{cabeza_seccion(t["proyectos_t"], f"{len(col):02d} {t["n_proy"]}", t["intro"])}'
                 + indice(col, lang, 12) +
                 f'<p class="seccion-mas"><a href="{t["proyectos"]}">{e(t["ver_todos"])} <span aria-hidden="true">→</span></a></p></section>')
    return "\n".join(parts)

def render_coleccion(uri, page, lang):
    t = T[lang]
    col = page["S"][0]["c"]
    return f'<section class="seccion seccion-indice">{cabeza_seccion(t["proyectos_t"], f"{len(col):02d} {t["n_proy"]}", t["intro"])}{indice(col, lang)}</section>'

def filas_fotos(fotos):
    """Agrupa las fotos en láminas: horizontales a todo lo ancho; verticales y cuadradas en fila."""
    filas, grupo = [], []
    def cierra():
        if grupo:
            filas.append(list(grupo)); grupo.clear()
    for i, g in enumerate(fotos):
        asp = g[1] / g[2]
        if asp >= 1.25:
            cierra(); filas.append([(i, g)])
        else:
            if grupo and sum(x[1][1] / x[1][2] for x in grupo) + asp > 2.05:
                cierra()
            grupo.append((i, g))
    cierra()
    return filas

def render_proyecto(uri, page, lang):
    t = T[lang]
    f = ficha(uri)
    col = data["proyectos" if lang == "es" else "projects"]["S"][0]["c"]
    uris = [c[0] for c in col]
    pos = uris.index(uri) if uri in uris else -1
    num = f"{pos + 1:02d}" if pos >= 0 else ""
    total = f"{len(uris):02d}"
    nombre = "<br>".join(e(x) for x in nombre_lineas(f["titulo"]))
    filas = [(t["ubicacion"], lugar_largo(f["lugar"]))] + f["filas"] if f["lugar"] else f["filas"]
    filas_html = "".join(f'<div class="dato"><dt>{e(a.upper())}</dt><dd>{e(b)}</dd></div>' for a, b in filas if b)
    g0 = f["fotos"][0]
    parts = [f"""<section class="apertura">
  <div class="apertura-panel">
    <div class="apertura-top"><span>{e(t['proyecto'])} {num}</span><span>{num} / {total}</span></div>
    <div class="apertura-centro">
      <h1 class="apertura-nombre">{nombre}</h1>
      <i class="regla"></i>
      <dl class="datos">{filas_html}</dl>
    </div>
    <div class="apertura-pie"><span>IM3D ARQUITECTURA</span></div>
  </div>
  <div class="apertura-foto"><img src="{img(g0[0])}" width="{g0[1]}" height="{g0[2]}" alt="{e(f['titulo'])}"></div>
</section>
<div class="galeria">"""]
    rot = rotulo(f["titulo"], lugar_corto(f["lugar"]))
    for n, fila in enumerate(filas_fotos(f["fotos"]), 1):
        suma = sum(g[1] / g[2] for _, g in fila)
        if len(fila) == 1 and suma >= 1.25:
            i, g = fila[0]
            celdas = (f'<a class="foto banda" href="{img(g[0])}" data-i="{i}"><img src="{img(g[0])}" width="{g[1]}" height="{g[2]}" '
                      f'loading="{"eager" if n == 1 else "lazy"}" alt="{e(f["titulo"])}"></a>')
        else:
            ancho = min(100.0, suma / 2 * 100)
            cs = "".join(
                f'<a class="foto" href="{img(g[0])}" data-i="{i}" style="flex:{g[1] / g[2]:.4f} 1 0"><img src="{img(g[0])}" width="{g[1]}" height="{g[2]}" loading="lazy" alt="{e(f["titulo"])}"></a>'
                for i, g in fila)
            celdas = f'<div class="fila" style="width:{ancho:.2f}%;aspect-ratio:{suma:.4f}">{cs}</div>'
        parts.append(f'<section class="lamina">{celdas}{franja(rot, f"{n:02d}")}</section>')
    parts.append("</div>")
    if pos >= 0:
        a, s = col[pos - 1], col[(pos + 1) % len(col)]
        parts.append(
            f'<nav class="paso"><a href="/{a[0]}/"><span>← {e(t["anterior"])}</span><b>{e(a[1])}</b></a>'
            f'<a class="paso-todos" href="{t["proyectos"]}">{e(t["todos"])}</a>'
            f'<a class="paso-sig" href="/{s[0]}/"><span>{e(t["siguiente"])} →</span><b>{e(s[1])}</b></a></nav>')
    return "\n".join(parts)

def render_estudio(uri, page, lang):
    """Láminas del estudio: traen el texto dentro de la imagen, así que van completas, sin recorte."""
    parts = []
    covers = [s for s in page["S"] if s["t"] == "cover"]
    for i, s in enumerate(covers, 1):
        parts.append(f'<section class="lamina"><div class="banda banda-completa"><img src="{img(s["img"])}" loading="{"eager" if i == 1 else "lazy"}" alt="{e(page["T"])}"></div>'
                     + franja(rotulo(page["T"]), f"{i:02d}") + "</section>")
    return "\n".join(parts)

def render_contacto(uri, page, lang):
    t = T[lang]
    s = next(x for x in page["S"] if x["t"] == "form")
    lineas = [limpia(p) for p in s["p"] if p and p != "---" and not re.match(r"^\d+px\|", p)]
    datos = []
    for l in lineas:
        if ":" in l and len(l.split(":", 1)[0]) < 14:
            a, b = l.split(":", 1); datos.append((a.strip(), b.strip()))
        else:
            datos.append(("Dirección" if lang == "es" else "Address", l))
    datos.append(("Instagram", "@im3darquitectura"))
    filas = "".join(f'<div class="dato"><dt>{e(a.upper())}</dt><dd>{e(b)}</dd></div>' for a, b in datos)
    fields = []
    for ftype, label in s["form"]:
        name = re.sub(r"[^a-z]", "", label.lower()) or "campo"
        if ftype == "textarea":
            fields.append(f'<label>{e(label)}<textarea name="{name}" rows="5" required></textarea></label>')
        else:
            fields.append(f'<label>{e(label)}<input type="{ftype}" name="{name}" required></label>')
    next_url = f"https://{DOMAIN}/{uri}/?enviado=1"
    return f"""<section class="apertura apertura-contacto">
  <div class="apertura-panel">
    <div class="apertura-top"><span>{e(t['contacto_t'])}</span><span>IM3D ARQUITECTURA</span></div>
    <div class="apertura-centro">
      <h1 class="apertura-nombre apertura-nombre-s">{e(t['contacto_t'])}</h1>
      <i class="regla"></i>
      <dl class="datos">{filas}</dl>
      <form class="formulario" action="https://api.web3forms.com/submit" method="POST">
        <input type="hidden" name="access_key" value="31324569-55df-45b6-b777-4a7f4f8c6228">
        <input type="hidden" name="subject" value="Mensaje desde {DOMAIN}">
        <input type="hidden" name="from_name" value="IM3D Arquitectura - Sitio web">
        <input type="hidden" name="redirect" value="{next_url}">
        <input type="checkbox" name="botcheck" class="oculto" tabindex="-1" autocomplete="off">
        {''.join(fields)}
        <button type="submit">{e(s.get('btn', 'Enviar'))} <span aria-hidden="true">→</span></button>
        <p class="form-ok" hidden>{e(t['enviado'])}</p>
      </form>
    </div>
    <div class="apertura-pie"><span>{e(t['sede'])}</span></div>
  </div>
  <div class="apertura-foto"><img src="{img('contacto-fondo.jpg')}" alt=""></div>
</section>"""

# --------------------------------------------------------------------------
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)

sitemap = []
for uri, page in data.items():
    lang = lang_of(uri)
    tipo = page["S"][0]["t"]
    if uri in ("inicio", "home"):
        body, cls = render_inicio(uri, page, lang), "inicio"
    elif tipo == "collection":
        body, cls = render_coleccion(uri, page, lang), "coleccion"
    elif tipo == "gallery":
        body, cls = render_proyecto(uri, page, lang), "proyecto"
    elif tipo == "form":
        body, cls = render_contacto(uri, page, lang), "contacto"
    else:
        body, cls = render_estudio(uri, page, lang), "estudio"
    title = "IM3D Arquitectura" if uri in ("inicio", "home") else f"{page['T']} - IM3D Arquitectura"
    doc = layout(uri, title, body, lang, cls)
    folder = os.path.join(OUT, uri)
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, "index.html"), "w", encoding="utf-8").write(doc)
    if uri == "inicio":
        open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(doc)
    sitemap.append(f"https://{DOMAIN}/" if uri == "inicio" else f"https://{DOMAIN}/{uri}/")

# estáticos: hojas de estilo, script, fuente PT Mono y logo
for d in ("css", "js", "fuentes"):
    shutil.copytree(os.path.join(ROOT, "static", d), os.path.join(OUT, d))
os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
for f in os.listdir(os.path.join(ROOT, "static", "img")):
    shutil.copy(os.path.join(ROOT, "static", "img", f), os.path.join(OUT, "img", f))
open(os.path.join(OUT, "CNAME"), "w").write(DOMAIN + "\n")
open(os.path.join(OUT, ".nojekyll"), "w").write("")
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n")
open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc></url>\n" for u in sitemap) + "</urlset>\n")
# 404
open(os.path.join(OUT, "404.html"), "w", encoding="utf-8").write(
    layout("404", "IM3D Arquitectura",
           '<section class="seccion nf"><div class="seccion-cabeza"><h1>4 0 4</h1><span>IM3D ARQUITECTURA</span></div>'
           '<p class="seccion-intro">Página no encontrada / Page not found</p>'
           '<p class="seccion-mas"><a href="/proyectos/">VER PROYECTOS <span aria-hidden="true">→</span></a></p></section>', "es"))

# lista de imágenes: solo con LISTA=1, porque imagenes.txt de la raíz tiene direcciones corregidas a mano
if os.environ.get("LISTA") == "1":
    with open(os.path.join(OUT, "imagenes.txt"), "w") as f:
        for local, url in sorted(images.items()):
            f.write(f"{local}\t{url}\n")

print(f"{len(data)} páginas, {len(images)} imágenes")
