#!/usr/bin/env python3
"""Genera el sitio estático de IM3D Arquitectura en ./site a partir de data.json.

Estética: la del Portafolio IM3D 2026 — fondo blanco, PT Mono, grises casi negros,
fotos a todo lo ancho con una franja blanca de rótulo y fichas tipográficas.

La versión en inglés no se escribe a mano: se genera a partir de la española (mismos proyectos,
mismo orden y mismas fotos), con los nombres en inglés que cada proyecto trae en "en".

Uso:   python3 gen.py            (escribe en fuente/site)
       cp -r site/. ..           (copia el resultado a la raíz del repositorio)
Requiere Pillow solo para crear las tiras del índice (img/tiras); sin Pillow usa la foto completa.
"""
import copy, json, os, re, shutil, html
import unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
def _version(rel):
    """Huella corta del archivo: va en el enlace (?v=...) para que el navegador no se quede con la versión anterior."""
    import hashlib
    return hashlib.md5(open(os.path.join(ROOT, "static", rel), "rb").read()).hexdigest()[:8]
VER_CSS, VER_JS = _version("css/estilo.css"), _version("js/sitio.js")
REPO = os.path.dirname(ROOT)
OUT = os.path.join(ROOT, "site")
CDN = "https://dkemhji6i1k0x.cloudfront.net/000_clients/913095/"
DOMAIN = "www.im3darquitectura.com"
TINTA = "#1f1f1f"

data = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
TEXTOS = json.load(open(os.path.join(ROOT, "textos.json"), encoding="utf-8"))   # texto corto de cada proyecto: [español, inglés]
SKETCHES = json.load(open(os.path.join(ROOT, "sketches.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "sketches.json")) else {}
TOURS = json.load(open(os.path.join(ROOT, "tours.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "tours.json")) else {}      # recorridos 360° (3DVista) por proyecto: dirección en español → dirección del recorrido

# --------------------------------------------------------------------------
# Imágenes (url remota -> ruta local)
images = {}
PREVIEW = os.environ.get("PREVIEW") == "1"   # usar las imágenes remotas (solo para previsualizar)
def img(name, folder="page"):
    local = f"img/{name}"
    if name.startswith(("obra-", "r-")):         # fotos de obra y renders nuevos: viven solo en el repositorio
        return "/" + local
    images[local] = CDN + f"{folder}/{name}"
    return images[local] if PREVIEW else "/" + local

LOGO = "/img/logo-im3d.png"                      # logo en su color original, para fondo blanco
img("913095UH02ypYh.png", "file")               # (logo blanco anterior: se conserva en img/)
img("32x32-91309542cNJvja.ico", "file"); img("196x196-91309542cNJvja.jpg", "file")      # (direcciones del ícono anterior: ahora traen el ícono nuevo, por si quedó guardada la página vieja)
FAVICON_ICO = "/img/icono-im3d.ico"              # ícono de la pestaña: logo azul sobre fondo blanco (fuente/static/img)
FAVICON_PNG = "/img/icono-im3d-180.png"          # el mismo para la pantalla de inicio del celular

T = {
    "es": dict(
        items=[("PROYECTOS", "/"), ("ESTUDIO", "/estudio/"), ("CONTACTO", "/contacto/"), ("EN", "/home/")],
        footer="© 2025 IM3D Arquitectura | TODOS LOS DERECHOS RESERVADOS", lang="es",
        desc="Estudio de arquitectura",
        inicio="/", proyectos="/", contacto="/contacto/",
        hero="ESTUDIO DE ARQUITECTURA", hero_sub="",
        ver_proyectos="VER PROYECTOS", ver_proyecto="VER PROYECTO", ver_todos="VER TODOS LOS PROYECTOS",
        proyectos_t="PROYECTOS", proyecto="PROYECTO", n_proy="PROYECTOS", filtro_todos="Todos", filtro="Tipo de proyecto",
        ubicacion="UBICACIÓN", area="ÁREA", fotografia="FOTOGRAFÍA", tour="RECORRIDO 360°", tour_sub="VISITA VIRTUAL", tour_ini="INICIAR RECORRIDO", tour_ver="Ver recorrido", tour_full="PANTALLA COMPLETA",
        anterior="ANTERIOR", siguiente="SIGUIENTE", todos="TODOS LOS PROYECTOS",
        intro="Estudio de arquitectura.",
        contacto_t="CONTACTO", enviado="Gracias, tu mensaje fue enviado.", sede="Envigado, Antioquia · Colombia",
        nf="Página no encontrada", menu="Menú",
        construida="CONSTRUIDA", obra="OBRA CONSTRUIDA", fotos="FOTOGRAFÍAS", proy_cap="PROYECTO", visual="VISUALIZACIÓN 3D",
        equipo="EQUIPO", servicios="SERVICIOS",
    ),
    "en": dict(
        items=[("PROJECTS", "/home/"), ("STUDIO", "/studio/"), ("CONTACT", "/contact/"), ("ES", "/")],
        footer="© 2025 IM3D Arquitectura | ALL RIGHTS RESERVED.", lang="en",
        desc="Architecture studio",
        inicio="/home/", proyectos="/home/", contacto="/contact/",
        hero="ARCHITECTURE STUDIO", hero_sub="",
        ver_proyectos="VIEW PROJECTS", ver_proyecto="VIEW PROJECT", ver_todos="VIEW ALL PROJECTS",
        proyectos_t="PROJECTS", proyecto="PROJECT", n_proy="PROJECTS", filtro_todos="All", filtro="Project type",
        ubicacion="LOCATION", area="AREA", fotografia="PHOTOGRAPHY", tour="360° TOUR", tour_sub="VIRTUAL TOUR", tour_ini="START TOUR", tour_ver="View tour", tour_full="FULL SCREEN",
        anterior="PREVIOUS", siguiente="NEXT", todos="ALL PROJECTS",
        intro="Architecture studio.",
        contacto_t="CONTACT", enviado="Thank you, your message was sent.", sede="Envigado, Antioquia · Colombia",
        nf="Page not found", menu="Menu",
        construida="BUILT", obra="BUILT WORK", fotos="PHOTOGRAPHS", proy_cap="PROJECT", visual="3D VISUALIZATION",
        equipo="TEAM", servicios="SERVICES",
    ),
}
# --------------------------------------------------------------------------
# Versión en inglés: se genera sola a partir de la española, para que las dos sean siempre iguales.
# Los textos libres (como los del Estudio) traen las dos versiones en data.json: [español, inglés].
TRAD = [   # etiquetas y valores de las fichas y del formulario (las más largas primero)
    ("Estados Unidos", "United States"), ("Cabañas, hotel y casas", "Cabins, Hotel and Houses"),
    ("Interiorismo + Visualización", "Interior Design + Visualization"), ("Diseño + Construcción", "Design + Construction"),
    ("Diseño", "Design"), ("Tipo", "Type"), ("Estado", "Status"), ("Fecha", "Date"), ("Fotografía", "Photography"),
    ("Vivienda Unifamiliar", "Single-Family Home"), ("Vivienda Multifamiliar", "Multi-Family Housing"),
    ("Pesebreras", "Stables"), ("Picadero", "Riding Arena"), ("Consultorio", "Medical Office"), ("Obra construida", "Built"),
    ("Apartamento", "Apartment"), ("Local comercial", "Retail Space"), ("Edificio deportivo", "Sports Building"),
    ("Oficinas", "Offices"), ("Vivero", "Plant Nursery"), ("Hostal", "Hostel"), ("Terraza", "Terrace"), ("Plazoleta", "Plaza"),
    ("Contáctanos", "Contact us"), ("Teléfono", "Phone"), ("Correo Electrónico", "Email"), ("Correo", "Email"),
    ("Nombre", "Name"), ("Celular", "Mobile"), ("Mensaje", "Message"), ("Enviar", "Send"),
]
def traduce(s):
    for a, b in TRAD:
        s = s.replace(a, b)
    return s

GENERALES = {"inicio": ("home", "HOME"), "proyectos": ("projects", "PROJECTS"), "estudio": ("studio", "STUDIO"), "contacto": ("contact", "CONTACT")}
def nombre_en(uri, page):
    """Dirección y título en inglés: los de "en" si el proyecto los trae; si no, 'CASA X' -> 'X HOUSE'."""
    if uri in GENERALES:
        return GENERALES[uri]
    if page.get("en"):
        return tuple(page["en"])
    t = page["T"]
    return (re.sub(r"-es$", "", uri) + "-en", t[5:] + " HOUSE" if t.startswith("CASA ") else t)

_es = dict(data)
ES2EN = {u: nombre_en(u, p)[0] for u, p in _es.items()}
EN2ES = {v: k for k, v in ES2EN.items()}
assert len(EN2ES) == len(ES2EN) and not set(EN2ES) & set(ES2EN), "direcciones repetidas entre español e inglés"
_en = {}
for _u, _p in _es.items():
    _q = copy.deepcopy(_p)
    _q["T"] = nombre_en(_u, _p)[1]
    for _s in _q["S"]:
        if _s["t"] == "collection":
            _s["c"] = [[ES2EN[c[0]], nombre_en(c[0], _es[c[0]])[1]] + c[2:] for c in _s["c"]]
        if "p" in _s:
            _s["p"] = [traduce(x) for x in _s["p"]]
        if "form" in _s:
            _s["form"] = [[a, traduce(b)] for a, b in _s["form"]]
            _s["btn"] = traduce(_s.get("btn", "Enviar"))
    _en[ES2EN[_u]] = _q
data = {**_es, **_en}
def lang_of(uri):
    return "en" if uri in EN2ES else "es"
def direccion(uri):
    return f"https://{DOMAIN}/" if uri == "inicio" else f"https://{DOMAIN}/{uri}/"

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

# Miniaturas cuadradas del índice (recorte central), para no cargar las fotos grandes
def tira(name, cx=0.5, cy=0.5, z=1.0):
    """cx, cy: punto de la foto (0 a 1) que queda en el centro de la miniatura.
       z: lado del recorte como fracción del lado corto de la foto (1 = todo el alto; menos = más cerca)."""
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
    lado = round(min(w, h) * max(0.3, min(1.0, z)))    # recorte cuadrado: la lista va a cuatro por fila
    x0 = max(0, min(w - lado, round(cx * w - lado / 2)))
    y0 = max(0, min(h - lado, round(cy * h - lado / 2)))
    im = im.crop((x0, y0, x0 + lado, y0 + lado))
    im.thumbnail((900, 900))
    im.save(dst, "JPEG", quality=80, optimize=True, progressive=True)
    img(name)                       # la foto completa sigue en la lista de imágenes
    return "/" + dst_rel

# --------------------------------------------------------------------------
SITIO = "https://www.im3darquitectura.com"
MINI = {c[0]: c for c in _es["proyectos"]["S"][0]["c"]}       # proyecto → su entrada en la lista (foto y encuadre de la miniatura)

def imagen_compartir(uri):
    """Imagen que sale al compartir el enlace (WhatsApp, etc.): en un proyecto, su miniatura de la lista;
       en las demás páginas, el logo azul sobre fondo blanco, en pequeño (fuente/static/img/compartir-im3d-256.png)."""
    c = MINI.get(EN2ES.get(uri, uri))
    if c and not PREVIEW:
        src = os.path.join(REPO, "img", c[2])
        try:
            from PIL import Image
            w, h = Image.open(src).size
            z = (list(c[3:6]) + [0.5, 0.5, 1.0][len(c[3:6]):])[2]
            lado = min(900, round(min(w, h) * max(0.3, min(1.0, z))))      # mismo recorte que hace tira()
            return f"{SITIO}/img/tiras/{os.path.splitext(c[2])[0]}.jpg", lado, lado, "image/jpeg", "summary_large_image"
        except Exception:
            pass
    return f"{SITIO}/img/compartir-im3d-256.png", 256, 256, "image/png", "summary"      # pequeña a propósito: WhatsApp la muestra como recuadro al lado del título

def layout(uri, title, body, lang, extra_class=""):
    t = T[lang]
    og = imagen_compartir(uri)
    cur = "/" if uri in ("inicio", "proyectos") else "/home/" if uri == "projects" else f"/{uri}/"
    otro = ES2EN.get(uri) if lang == "es" else EN2ES.get(uri)      # la misma página en el otro idioma
    alternas = ""
    if otro:
        u_es, u_en = (uri, otro) if lang == "es" else (otro, uri)
        alternas = (f'<link rel="alternate" hreflang="es" href="{direccion(u_es)}">\n'
                    f'<link rel="alternate" hreflang="en" href="{direccion(u_en)}">\n')
    nav = []
    for label, href in t["items"]:
        if label in ("EN", "ES") and otro:
            href = "/" if otro == "inicio" else f"/{otro}/"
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
{alternas}<meta property="og:site_name" content="IM3D Arquitectura">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta property="og:image" content="{og[0]}">
<meta property="og:image:type" content="{og[3]}">
<meta property="og:image:width" content="{og[1]}">
<meta property="og:image:height" content="{og[2]}">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="{og[4]}">
<meta name="twitter:image" content="{og[0]}">
<link rel="icon" href="{FAVICON_ICO}">
<link rel="apple-touch-icon" href="{FAVICON_PNG}">
<link rel="preload" href="/fuentes/PTMono-Regular.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/css/estilo.css?v={VER_CSS}">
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
<script src="/js/sitio.js?v={VER_JS}" defer></script>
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

def tipo_de(uri):
    """Tipo de proyecto tal como está en la ficha, sin el área: 'Vivienda Unifamiliar 420 m²' -> 'Vivienda Unifamiliar'."""
    for etq, val in ficha(uri)["filas"]:
        if etq.lower().startswith(("tipo", "type")):
            return re.sub(r"\s*\d[\d.,]*\s*m².*$", "", val).strip()
    return ""
def slug_tipo(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")
GRUPOS = [   # grupos del filtro de proyectos (es, en) y los tipos de ficha que reúne cada uno
    (("Vivienda Unifamiliar", "Single-Family Home"), ["Vivienda Unifamiliar"]),
    (("Vivienda Multifamiliar", "Multi-Family Housing"), ["Vivienda Multifamiliar"]),
    (("Interiorismo", "Interior Design"), ["Apartamento", "Oficinas", "Consultorio", "Terraza"]),
    (("Comercial", "Commercial"), ["Rooftop", "Bar", "Vivero", "Local comercial"]),
    (("Hotelería", "Hospitality"), ["Hotel", "Hostal", "Cabañas, hotel y casas"]),
    (("Institucional", "Institutional"), ["Edificio deportivo", "Plazoleta"]),
]
def grupo_de(uri, lang):
    """Grupo del filtro al que pertenece un proyecto, según el Tipo de su ficha en español."""
    t = tipo_de(uri if lang == "es" else EN2ES.get(uri, uri))
    for (ges, gen_), tipos in GRUPOS:
        if t in tipos:
            return ges if lang == "es" else gen_
    return t if lang == "es" else traduce(t)

def filtro_tipos(col, lang):
    """Fila de filtros de la página de proyectos: un botón por cada tipo que haya en las fichas."""
    t = T[lang]
    cuenta = {}
    for c in col:
        k = grupo_de(c[0], lang)
        if k: cuenta[k] = cuenta.get(k, 0) + 1
    orden = sorted(cuenta, key=lambda k: (-cuenta[k], k))
    if len(orden) < 2:
        return ""
    b = [f'<button type="button" class="activo" aria-pressed="true" data-f="">{e(t["filtro_todos"])}<i>{len(col):02d}</i></button>']
    b += [f'<button type="button" aria-pressed="false" data-f="{slug_tipo(k)}">{e(k)}<i>{cuenta[k]:02d}</i></button>' for k in orden]
    return f'<nav class="filtro" aria-label="{e(t["filtro"])}">' + "".join(b) + "</nav>"

def indice(col, lang, limite=None):
    """Índice de proyectos: miniaturas cuadradas, cuatro por fila, sin nombre ni número.
       Al pasar el cursor aparece el logo blanco del proyecto: fuente/static/img/logo-<dirección en español>.png."""
    items = col[:limite] if limite else col
    cards = []
    for i, c in enumerate(items, 1):
        suri, title, thumb = c[:3]
        foco = (list(c[3:6]) + [0.5, 0.5, 1.0][len(c[3:6]):])     # cx, cy, z de la miniatura
        logo = f"logo-{EN2ES.get(suri, suri)}.png"
        capa = (f'<span class="tira-logo"><img src="/img/{logo}" alt="" loading="lazy"></span>'
                if os.path.exists(os.path.join(ROOT, "static", "img", logo)) else "")
        cards.append(
            f'<a class="tira" href="/{suri}/" aria-label="{e(title)}"><span class="tira-img"><img src="{tira(thumb, *foco)}" loading="{"eager" if i <= 8 else "lazy"}" alt="{e(title)}">{capa}</span></a>')
    return '<div class="indice">' + "\n".join(cards) + "</div>"

def cabeza_seccion(titulo, derecha, intro=""):
    i = f'<p class="seccion-intro">{e(intro)}</p>' if intro else ""
    return f'<div class="seccion-cabeza"><h1>{e(titulo)}</h1><span>{e(derecha)}</span></div>{i}'

def render_inicio(uri, page, lang):
    """El inicio es directamente la lista de proyectos."""
    col = data["proyectos" if lang == "es" else "projects"]["S"][0]["c"]
    return f'<section class="seccion seccion-indice"><h1 class="oculto">IM3D Arquitectura</h1>{indice(col, lang)}</section>'

def render_coleccion(uri, page, lang):
    """/proyectos/ y /projects/: la misma lista del inicio, sin título, frase ni filtro."""
    t = T[lang]
    col = page["S"][0]["c"]
    return f'<section class="seccion seccion-indice"><h1 class="oculto">{e(t["proyectos_t"])}</h1>{indice(col, lang)}</section>'

def extra(g):
    """Datos opcionales de una foto: {"fila": id} la agrupa con sus vecinas; {"foco": "x% y%"} fija el recorte."""
    return g[3] if len(g) > 3 else {}

def filas_fotos(fotos, base=0):
    """Agrupa las fotos en láminas: horizontales a todo lo ancho; verticales y cuadradas en fila.
    Las que traen "fila" van juntas en la misma lámina, tal como salen en el portafolio."""
    filas, grupo, clave = [], [], [None]
    def cierra():
        if grupo:
            filas.append(list(grupo)); grupo.clear()
        clave[0] = None
    for i, g in enumerate(fotos, base):
        asp = g[1] / g[2]
        fid = extra(g).get("fila")
        if fid:
            if clave[0] != fid:
                cierra()
            grupo.append((i, g)); clave[0] = fid
        elif asp >= 1.25:
            cierra(); filas.append([(i, g)])
        else:
            if clave[0] or (grupo and sum(x[1][1] / x[1][2] for x in grupo) + asp > 2.2):
                cierra()
            grupo.append((i, g))
    cierra()
    return filas

def capitulo(izq, der):
    return f'<div class="capitulo"><b>{e(izq)}</b><span>{e(der)}</span></div>'

def foco_apertura(w, h, cx, cy, caja=16 / 15):
    """object-position para que el punto (cx, cy) de la foto quede centrado en la caja de apertura."""
    def pos(c, vis):
        return max(0, min(100, round(100 * (c - vis / 2) / (1 - vis)))) if vis < 1 else 50
    asp = w / h
    return f"{pos(cx, caja / asp) if asp > caja else 50}% {pos(cy, asp / caja) if asp < caja else 50}%"

def render_proyecto(uri, page, lang):
    t = T[lang]
    f = ficha(uri)
    gal = next(s for s in page["S"] if s["t"] == "gallery")
    col = data["proyectos" if lang == "es" else "projects"]["S"][0]["c"]
    uris = [c[0] for c in col]
    pos = uris.index(uri) if uri in uris else -1
    num = f"{pos + 1:02d}" if pos >= 0 else ""
    total = f"{len(uris):02d}"
    nombre = "<br>".join(e(x) for x in nombre_lineas(f["titulo"]))
    # La ficha solo lleva ubicación, área y fotografía (las que el proyecto tenga)
    foto = next((v for k, v in f["filas"] if k.lower().startswith(("fotograf", "photograph"))), "")
    filas = [(t["ubicacion"], lugar_largo(f["lugar"])), (t["area"], f["area"]), (t["fotografia"], foto)]
    texto = TEXTOS.get(EN2ES.get(uri, uri))
    texto_html = f'<p class="apertura-texto">{e(texto[0 if lang == "es" else 1])}</p>' if texto else ""
    # Sketch del proyecto (opcional), en fuente/sketches.json: "dirección": [png transparente, jpg, ancho, alto, margen izq., margen der.].
    # Es una tira horizontal (planta y alzados en fila, 2560 x 531) que va a todo el ancho, entre la ficha y la galería;
    # en celular conserva su altura y se recorre deslizando hacia los lados. Las arma scripts/tira_sketch.py.
    sk = SKETCHES.get(EN2ES.get(uri, uri))
    sk_css = (f' style="--r:{sk[2] / sk[3] * (1 - sk[4] - sk[5]):.4f};--pos:{100 * sk[4] / ((sk[4] + sk[5]) or 1):.1f}%"'
              if sk and len(sk) > 5 else "")      # en celular: proporción del dibujo sin el blanco de los extremos y desde dónde recortar
    sketch_html = (f'<section class="tira-sketch" aria-label="Sketch"{sk_css}><img src="/img/{sk[0]}" width="{sk[2]}" height="{sk[3]}" loading="lazy" '
                   f'alt="{e("Sketch · " + f["titulo"])}"></section>\n') if sk else ""
    filas_html = "".join(f'<div class="dato"><dt>{e(a.upper())}</dt><dd>{e(b)}</dd></div>' for a, b in filas if b)
    tour = TOURS.get(EN2ES.get(uri, uri)) or page.get("tour")        # recorrido(s) 360° del proyecto, si tiene (igual en español e inglés)
    # una dirección, o una lista de [dirección, nombre en español, nombre en inglés] cuando el proyecto tiene varios recorridos
    tours = [[tour, "", ""]] if isinstance(tour, str) else [list(x) + ["", ""] for x in (tour or [])]
    if tours:
        filas_html += f'<div class="dato"><dt>{e(t["tour"])}</dt><dd><a class="dato-ir" href="#recorrido">{e(t["tour_ver"])} <span aria-hidden="true">↓</span></a></dd></div>'
    # Foto de apertura: la misma de la miniatura de la lista, con su mismo punto de foco (la galería conserva su orden).
    # Si el proyecto no está en la lista: la de "abre" o, si no hay, la primera de la galería.
    # Si no está en la galería ("propia") se puede ampliar. En el celular solo se muestra cuando no es la primera
    # foto de la galería, para no repetirla.
    mini = col[pos] if pos >= 0 else None
    gm = next((g for g in f["fotos"] if mini and g[0] == mini[2]), None)
    if gm:
        ab = list(gm[:3]) + [foco_apertura(gm[1], gm[2], *(list(mini[3:5]) + [0.5, 0.5])[:2])]
    else:
        ab = gal.get("abre") or list(f["fotos"][0][:3]) + [None]
    propia = ab[0] not in {g[0] for g in f["fotos"]}
    foco = f' style="object-position:{ab[3]}"' if ab[3] else ""
    ab_img = f'<img src="{img(ab[0])}" width="{ab[1]}" height="{ab[2]}"{foco} alt="{e(f["titulo"])}">'
    ab_html = (f'<a class="apertura-foto foto" href="{img(ab[0])}">{ab_img}</a>' if propia
               else f'<div class="apertura-foto">{ab_img}</div>')
    movil = propia or ab[0] != f["fotos"][0][0]
    parts = [f"""<section class="apertura{' apertura-propia' if propia else ''}{' apertura-movil' if movil else ''}{' apertura-sin-linea' if sk else ''}">
  <div class="apertura-panel">
    <div class="apertura-top"><span>{e(t['proyecto'])}</span><span>IM3D ARQUITECTURA</span></div>
    <div class="apertura-centro">
      <h1 class="apertura-nombre">{nombre}</h1>
      <i class="regla"></i>
      <dl class="datos">{filas_html}</dl>
      {texto_html}
    </div>
    <div class="apertura-pie"><span>IM3D ARQUITECTURA</span></div>
  </div>
  {ab_html}
</section>
{sketch_html}<div class="galeria">"""]
    rot = rotulo(f["titulo"], lugar_corto(f["lugar"]))
    # Las casas construidas abren con sus fotografías ("obra") y cierran con los renders del proyecto
    obra = gal.get("obra", 0)
    bloques = []
    if obra:
        bloques.append((f["fotos"][:obra], 0, (t["obra"], f"{obra + (1 if propia else 0):02d} {t['fotos']}")))
    if f["fotos"][obra:]:
        bloques.append((f["fotos"][obra:], obra, (t["proy_cap"], t["visual"]) if obra else None))
    n = 0
    for grupo, base, cap in bloques:
        if cap:
            parts.append(capitulo(*cap))
        for fila in filas_fotos(grupo, base):
            n += 1
            suma = sum(g[1] / g[2] for _, g in fila)
            if len(fila) == 1 and suma >= 1.25:
                i, g = fila[0]
                fc = f' style="object-position:{extra(g)["foco"]}"' if extra(g).get("foco") else ""
                celdas = (f'<a class="foto banda" href="{img(g[0])}" data-i="{i}"><img src="{img(g[0])}" width="{g[1]}" height="{g[2]}"{fc} '
                          f'loading="{"eager" if n == 1 else "lazy"}" alt="{e(f["titulo"])}"></a>')
            else:
                fija = bool(extra(fila[0][1]).get("fila"))
                ancho = 100.0 if fija else min(100.0, suma / 2 * 100)
                cs = "".join(
                    f'<a class="foto" href="{img(g[0])}" data-i="{i}" style="flex:{g[1] / g[2]:.4f} 1 0"><img src="{img(g[0])}" width="{g[1]}" height="{g[2]}" loading="lazy" alt="{e(f["titulo"])}"></a>'
                    for i, g in fila)
                celdas = f'<div class="fila{" fila-obra" if fija else ""}" style="width:{ancho:.2f}%;aspect-ratio:{suma:.4f}">{cs}</div>'
            parts.append(f'<section class="lamina">{celdas}</section>')   # sin rótulo bajo las fotos
    for n, (tdir, tes, ten, *_) in enumerate(tours):
        # El visor no se carga hasta que el visitante lo pide: al abrir la página solo se ve la foto con el botón
        tnom = (tes if lang == "es" else (ten or tes)).strip()
        tcab = t["tour"] + (" · " + tnom if tnom else "")
        tid = ' id="recorrido"' if n == 0 else ""
        parts.append(
            f'<div class="capitulo"{tid}><b>{e(tcab)}</b><span>{e(t["tour_sub"])}</span></div>'
            f'<section class="lamina"><div class="tour" data-tour="{e(tdir)}">'
            f'<button type="button" class="tour-inicio" aria-label="{e(t["tour_ini"] + (" · " + tnom if tnom else ""))}"><img src="{img(ab[0])}" width="{ab[1]}" height="{ab[2]}" loading="lazy" alt="">'
            f'<span class="tour-boton"><i aria-hidden="true"></i>{e(t["tour_ini"])}{"<small>" + e(tnom) + "</small>" if tnom else ""}</span></button></div>'
            f'<div class="franja"><div class="franja-izq">{rot}</div><div class="franja-der">'
            f'<a class="franja-ir" href="{e(tdir)}" target="_blank" rel="noopener">{e(t["tour_full"])} <span aria-hidden="true">↗</span></a><b class="folio">360°</b></div></div></section>')
    parts.append("</div>")
    if pos >= 0:
        a, s = col[pos - 1], col[(pos + 1) % len(col)]
        parts.append(
            f'<nav class="paso"><a href="/{a[0]}/"><span>← {e(t["anterior"])}</span><b>{e(a[1])}</b></a>'
            f'<a class="paso-todos" href="{t["proyectos"]}">{e(t["todos"])}</a>'
            f'<a class="paso-sig" href="/{s[0]}/"><span>{e(t["siguiente"])} →</span><b>{e(s[1])}</b></a></nav>')
    return "\n".join(parts)

def render_estudio(uri, page, lang):
    """Página tipográfica, sin fotos: una frase (opcional), el equipo (nombre y cargo) y los servicios.
    En data.json cada texto trae [español, inglés]; el equipo, [nombre, cargo, cargo en inglés]."""
    t = T[lang]
    k = 0 if lang == "es" else 1
    s = next(x for x in page["S"] if x["t"] == "estudio")
    equipo = "".join(f'<li><b>{e(p[0])}</b><span>{e(p[1 + k])}</span></li>' for p in s["equipo"])
    servicios = "".join(
        f'<div class="dato"><dt>{e(nombre[k])}</dt><dd>{"<br>".join(e(x[k]) for x in items)}</dd></div>'
        for nombre, items in s["servicios"])
    frase = f'<p class="estudio-frase">{e(s["frase"][k])}</p>' if s.get("frase") else ""
    if s.get("texto"):                      # párrafo de presentación del estudio: [español, inglés]
        frase += f'<p class="estudio-texto">{e(s["texto"][k])}</p>'
    frase = frase or '<div class="estudio-aire"></div>'
    return f"""<section class="seccion estudio-pagina">
  {cabeza_seccion(page["T"], "IM3D ARQUITECTURA")}
  {frase}
  <div class="estudio-cols">
    <div>
      <h2 class="estudio-rotulo">{e(t["equipo"])}</h2>
      <ul class="estudio-equipo">{equipo}</ul>
    </div>
    <div>
      <h2 class="estudio-rotulo">{e(t["servicios"])}</h2>
      <dl class="datos estudio-servicios">{servicios}</dl>
    </div>
  </div>
  <div class="estudio-pie"><span>{e(t["sede"])}</span><a href="{t["contacto"]}">{e(t["contacto_t"])} <span aria-hidden="true">→</span></a></div>
</section>"""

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
    sitemap.append(direccion(uri))

# estáticos: hojas de estilo, script, fuente PT Mono y logo
for d in ("css", "js", "fuentes"):
    shutil.copytree(os.path.join(ROOT, "static", d), os.path.join(OUT, d))
os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
for f in os.listdir(os.path.join(ROOT, "static", "img")):
    shutil.copy(os.path.join(ROOT, "static", "img", f), os.path.join(OUT, "img", f))
# Íconos también en la raíz: el celular y algunos navegadores los buscan ahí sin leer la página
for _o, _d in (("icono-im3d-180.png", "apple-touch-icon.png"), ("icono-im3d-180.png", "apple-touch-icon-precomposed.png"),
               ("icono-im3d.ico", "favicon.ico")):
    shutil.copy(os.path.join(ROOT, "static", "img", _o), os.path.join(OUT, _d))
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
