# IM3D Arquitectura — sitio estático

Réplica de www.im3darquitectura.com (Portfoliobox) como sitio estático para GitHub Pages.
72 páginas (36 en español y 36 en inglés), mismas URL que el sitio actual (`/proyectos/`, `/casateyuna-es/`, `/home/`, …).

## 1. Subir a GitHub

1. Crear un repositorio **público** en GitHub (por ejemplo `im3d-web`).
2. Subir **todo** el contenido de esta carpeta a la raíz del repositorio
   (incluida la carpeta oculta `.github/`, que trae el flujo que descarga las imágenes).
3. En el repositorio: **Settings → Pages → Build and deployment → Source: "Deploy from a branch"**,
   rama `main`, carpeta `/ (root)`. Guardar.

## 2. Descargar las imágenes (antes de cancelar Portfoliobox)

Las fotos todavía están en el servidor de Portfoliobox. Para copiarlas al repositorio:

1. Pestaña **Actions** del repositorio → "Descargar imágenes desde Portfoliobox" → **Run workflow**.
2. Tarda unos minutos. Descarga las 390 imágenes de `imagenes.txt`, las reduce a máx. 2400 px
   (quedan ~150–250 MB en total) y las guarda en `img/` con un commit automático.
3. Si GitHub pide habilitar permisos: **Settings → Actions → General → Workflow permissions →
   "Read and write permissions"**.

Hay que hacerlo **mientras Portfoliobox siga activo**; después las imágenes ya viven en el repositorio.

## 3. Conectar el dominio www.im3darquitectura.com

El archivo `CNAME` ya está en la raíz. En el proveedor donde está registrado el dominio
(no en Portfoliobox) cambiar los registros DNS:

| Tipo  | Nombre | Valor |
|-------|--------|-------|
| CNAME | www    | `TU-USUARIO.github.io` |
| A     | @      | 185.199.108.153 |
| A     | @      | 185.199.109.153 |
| A     | @      | 185.199.110.153 |
| A     | @      | 185.199.111.153 |

(borrar los registros que apuntaban a Portfoliobox). Luego en **Settings → Pages → Custom domain**
escribir `www.im3darquitectura.com`, esperar a que valide y marcar **Enforce HTTPS**.
La propagación de DNS puede tardar entre minutos y 24 h.

## 4. Formulario de contacto

GitHub Pages no procesa formularios. El formulario usa **Web3Forms** (gratis):
envía los mensajes a `s.vallejo@im3darquitectura.com`. La **primera vez** que alguien envíe
el formulario, FormSubmit manda un correo de activación a esa dirección: hay que hacer clic
en "Activate" una sola vez.

## 5. Editar el sitio después

- Textos y proyectos: editar `data.json` (en la carpeta `fuente/`), correr `python3 gen.py`
  dentro de `fuente/` y copiar el resultado a la raíz con `cp -r site/. ..`.
- **Solo se edita la versión en español.** La versión en inglés se genera sola a partir de ella:
  mismos proyectos, mismo orden y mismas fotos. Cada proyecto trae en `"en"` su dirección y su
  nombre en inglés (`["iahouse-en", "IA HOUSE"]`); si falta, `gen.py` los deduce
  (`CASA X` → `X HOUSE`). Las etiquetas de las fichas se traducen con la tabla `TRAD` de `gen.py`.
  La página Estudio es solo texto (frase, equipo y servicios) y trae las dos versiones en la
  misma entrada de `data.json`: cada texto es `[español, inglés]`.
- Para un proyecto nuevo: subir las fotos a `img/`, añadir la entrada en `data.json`
  (lista `proyectos` + página con galería) y regenerar. `gen.py` crea solo la tira
  cuadrada del índice en `img/tiras/` (necesita Pillow: `pip install pillow`).
- Estilos: `fuente/static/css/estilo.css` (se copia a `css/estilo.css` al generar).
  Menú móvil y visor de fotos: `fuente/static/js/sitio.js`.

### Recorrido 360° en la página de un proyecto

Los recorridos virtuales (3DVista, cada uno publicado en su propio repositorio de GitHub Pages, por ejemplo
`https://im3darquitectura.github.io/CASABU/`) se registran en `fuente/tours.json`:
`"dirección en español del proyecto": "<dirección del recorrido>"`. Vale para la página en español y la de inglés.
Los recorridos de proyectos anteriores a 2025 están agrupados en tres repositorios (`TOURS-1`, `TOURS-2`, `TOURS-3`),
cada uno con una carpeta por recorrido: `https://im3darquitectura.github.io/TOURS-2/CASAIA/`.
Si un proyecto tiene varios recorridos, el valor es una lista: `[["<dirección>", "", ""], ["<dirección>", "LOFT", "LOFT"]]`
(dirección, nombre en español, nombre en inglés); el nombre sale junto al rótulo RECORRIDO 360° y bajo el botón.
Con eso la página muestra en la ficha el enlace «Ver recorrido» y, al final de la galería, el bloque RECORRIDO 360°:
una foto con el botón INICIAR RECORRIDO (el visor solo se carga cuando el visitante lo pide) y el enlace PANTALLA COMPLETA.

### Imagen al compartir un enlace

Al compartir un enlace (WhatsApp, redes), cada proyecto muestra su miniatura de la lista (`img/tiras/…`) y las demás
páginas muestran el logo azul sobre fondo blanco: `fuente/static/img/compartir-im3d-256.png`. Es de 256 × 256 a propósito:
con una imagen de menos de 300 px de ancho WhatsApp muestra la vista previa pequeña, con el recuadro al lado del título. Lo arma
`imagen_compartir()` en `fuente/gen.py`.

### Página de cada proyecto

- La ficha solo muestra ubicación, área y fotografía (las que el proyecto tenga en `data.json`).
- El texto corto de cada proyecto está en `fuente/textos.json`: `"dirección en español": ["texto en español", "texto en inglés"]`.
- Las fotos van sin rótulo debajo.
- Sketch (opcional): es una tira horizontal de 2560 × 531 con la planta y los alzados en fila. Se registra en `fuente/sketches.json` (`"dirección en español": [png transparente, jpg, ancho, alto]`) y sale a todo el ancho entre la ficha y la galería; en celular conserva su altura y se recorre deslizando hacia los lados. Los archivos van en `fuente/static/img/`.

### Inicio y lista de proyectos

El inicio (`/` y `/home/`) es directamente la lista de proyectos: solo las miniaturas, sin título, filtro, nombres ni
números. `/proyectos/` y `/projects/` muestran la misma lista (se conservan para los enlaces viejos).

El orden de la lista es mezclado (casas construidas entre los demás proyectos): al azar pero fijo.

En pantallas táctiles (celular) el logo va siempre visible sobre la miniatura. En el computador, al pasar el cursor por una miniatura aparece el logo blanco del proyecto si existe el archivo
`fuente/static/img/logo-<dirección en español>.png` (por ejemplo `logo-casavc-es.png`): PNG blanco con fondo transparente.
Casi todos salen de la lámina de portada de la presentación de cada proyecto; los de los proyectos que no tienen esa
lámina se dibujaron en el mismo lenguaje (alzado abstracto de la casa).

### Casas construidas

La lista `proyectos` abre con cinco proyectos elegidos (Pisingos, IA, Game, RQ y RS); los demás van mezclados, obras construidas y proyectos juntos.
En `data.json`:

- `"construida": true` en la página del proyecto.
- En su galería, `"obra": N` dice cuántas de las primeras imágenes de `g` son fotografías
  (archivos `img/obra-<casa>-NN.jpg`); después de ellas van los renders, bajo el rótulo PROYECTO.
- La foto que abre la página de cada proyecto (junto a la ficha) es la misma de su miniatura en la lista
  `proyectos`, con su mismo punto de foco. La galería `g` conserva su propio orden; en el celular la foto
  de apertura solo se muestra cuando no coincide con la primera de la galería, para no repetirla.
- Una imagen puede traer un cuarto dato: `{"fila": "f1"}` la pone en la misma lámina que sus
  vecinas con igual `fila`; `{"foco": "50% 90%"}` fija qué parte se conserva al recortarla a 2:1.
- En la lista `proyectos` cada entrada es `[dirección, nombre, foto, cx, cy, z]`: la foto de la miniatura
  y su encuadre. `cx` y `cy` (0 a 1) son el punto de la foto que queda en el centro del cuadrado y `z` es el
  tamaño del recorte (1 = todo el alto de la foto; 0.7 = más cerca). Si faltan, se usa el centro y `z` = 1.
- Cada portada del inicio dice en `"uri"` a qué proyecto lleva y en `"foco"` qué punto conservar.

## 6. Estética (rediseño de noviembre de 2026)

El sitio sigue la línea del Portafolio IM3D 2026: fondo blanco, PT Mono en todo,
grises casi negros y el logo en su color original (`img/logo-im3d.png`).

- Cada foto va a todo lo ancho con una franja blanca de rótulo debajo (casa, ubicación y folio).
- La página de proyectos es un índice de miniaturas cuadradas numeradas, cuatro por fila
  (tres en pantallas medianas y dos en celular).
- Cada proyecto abre con una ficha tipográfica (nombre grande y datos) junto a la foto principal.
- PT Mono se sirve desde `fuentes/` (licencia SIL OFL en `fuentes/LICENCIA-PT-Mono.txt`),
  así que el sitio ya no depende de Google Fonts.
