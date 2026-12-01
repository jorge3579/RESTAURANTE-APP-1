#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Librería de diagramas para el Proyecto Final.

Produce, desde una misma definición de nodos y conexiones:
  · .drawio  → editable en draw.io, con conexiones REALES (source/target) y
               anclas explícitas, de modo que las uniones nunca se sueltan.
  · .svg     → vectorial, usado para generar el PNG que va al PDF.

Todas las conexiones se dibujan ortogonalmente y existe un verificador que
detecta si algún tramo atraviesa una caja.
"""
import html
import os

# carpeta de salida de los diagramas
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG = os.path.join(BASE, "diagramas")
M = os.makedirs(DIAG, exist_ok=True)

# ------------------------------------------------------------------ paleta
AZUL = "#2274A5"
AZUL_OSC = "#17324D"
VERDE = "#2A9D8F"
NARANJA = "#F4A261"
ROJO = "#E76F51"
GRIS = "#8FA3B0"
FONDO = "#FFFFFF"
FONT = "Segoe UI, Arial, sans-serif"

ANCLAS = {
    "N": (0.5, 0.0, "N"), "S": (0.5, 1.0, "S"),
    "W": (0.0, 0.5, "W"), "E": (1.0, 0.5, "E"),
    "NW": (0.0, 0.0, "W"), "NE": (1.0, 0.0, "E"),
    "SW": (0.0, 1.0, "W"), "SE": (1.0, 1.0, "E"),
}


def esc(t):
    return html.escape(str(t), quote=True)


def direccion(ancla):
    """Dirección de salida de un ancla (nombre o fracción libre)."""
    if isinstance(ancla, (tuple, list)):
        fx, fy = ancla
        d = {"N": fy, "S": 1 - fy, "W": fx, "E": 1 - fx}
        return min(d, key=d.get)
    return ANCLAS[ancla][2]


# ==================================================================
#  Modelo
# ==================================================================
class Nodo:
    def __init__(self, id, tipo, x, y, w, h, titulo="", filas=None, metodos=None,
                 estereo=None, subtitulo=None, detalle=None, relleno=None,
                 borde=None, radio=6):
        self.id, self.tipo = id, tipo
        self.x, self.y, self.w, self.h = x, y, w, h
        self.titulo = titulo
        self.filas = filas or []
        self.metodos = metodos or []
        self.estereo = estereo
        self.subtitulo = subtitulo
        self.detalle = detalle or []
        self.relleno = relleno
        self.borde = borde
        self.radio = radio

    def punto(self, ancla):
        """Punto de conexión: nombre de ancla o tupla (fx, fy) libre."""
        if isinstance(ancla, (tuple, list)):
            fx, fy = ancla
            return (self.x + self.w * fx, self.y + self.h * fy)
        fx, fy, _ = ANCLAS[ancla]
        return (self.x + self.w * fx, self.y + self.h * fy)

    def interior(self, margen=3):
        return (self.x + margen, self.y + margen,
                self.x + self.w - margen, self.y + self.h - margen)


class Edge:
    def __init__(self, src, sport, dst, dport, etiqueta="", via=None, dash=None,
                 color=VERDE, flecha="arrow", grosor=1.8, etiqueta_pos=None):
        self.src, self.sport = src, sport
        self.dst, self.dport = dst, dport
        self.etiqueta = etiqueta
        self.via = via or []
        self.dash = dash
        self.color = color
        self.flecha = flecha
        self.grosor = grosor
        self.etiqueta_pos = etiqueta_pos


class Diagrama:
    def __init__(self, nombre, titulo, ancho, alto):
        self.nombre, self.titulo = nombre, titulo
        self.ancho, self.alto = ancho, alto
        self.nodos = {}
        self.edges = []
        self.notas = []
        self.errores = []

    def nodo(self, *a, **k):
        n = Nodo(*a, **k)
        self.nodos[n.id] = n
        return n

    def conectar(self, *a, **k):
        e = Edge(*a, **k)
        self.edges.append(e)
        return e

    def nota(self, x, y, texto, tam=11):
        self.notas.append((x, y, texto, tam))

    # ---------------------------------------------------------- ruta
    def ruta(self, e):
        """Devuelve los puntos de la conexión, siempre ortogonales."""
        a, b = self.nodos[e.src], self.nodos[e.dst]
        p0, p1 = a.punto(e.sport), b.punto(e.dport)
        d0 = direccion(e.sport)
        d1 = direccion(e.dport)
        base = [p0] + list(e.via) + [p1]

        salida = []
        for i in range(len(base) - 1):
            x1, y1 = base[i]
            x2, y2 = base[i + 1]
            salida.append((x1, y1))
            if abs(x1 - x2) > 0.5 and abs(y1 - y2) > 0.5:
                if i == 0:
                    salida.append((x1, y2) if d0 in ("N", "S") else (x2, y1))
                elif i == len(base) - 2:
                    salida.append((x2, y1) if d1 in ("N", "S") else (x1, y2))
                else:
                    salida.append((x2, y1))
        salida.append(base[-1])

        limpio = [salida[0]]
        for pt in salida[1:]:
            if abs(pt[0] - limpio[-1][0]) > 0.4 or abs(pt[1] - limpio[-1][1]) > 0.4:
                limpio.append(pt)
        return limpio, d0, d1

    # ---------------------------------------------------------- validación
    def verificar(self):
        """Detecta tramos que atraviesan el interior de cajas ajenas."""
        self.errores = []
        for e in self.edges:
            pts, _, _ = self.ruta(e)
            for i in range(len(pts) - 1):
                (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                for n in self.nodos.values():
                    if n.id in (e.src, e.dst) or n.tipo == "barra":
                        continue
                    ix1, iy1, ix2, iy2 = n.interior()
                    if abs(y1 - y2) < 0.5 and iy1 < y1 < iy2:
                        if max(x1, x2) > ix1 and min(x1, x2) < ix2:
                            self.errores.append(
                                f"{e.src}->{e.dst}: cruza horizontalmente '{n.id}'")
                    elif abs(x1 - x2) < 0.5 and ix1 < x1 < ix2:
                        if max(y1, y2) > iy1 and min(y1, y2) < iy2:
                            self.errores.append(
                                f"{e.src}->{e.dst}: cruza verticalmente '{n.id}'")
        return self.errores


# ==================================================================
#  SVG
# ==================================================================
DEFS = f"""
<defs>
  <marker id="fV" markerWidth="9" markerHeight="7" refX="8.4" refY="3.5" orient="auto">
    <path d="M0,0 L9,3.5 L0,7 z" fill="{VERDE}"/></marker>
  <marker id="fA" markerWidth="9" markerHeight="7" refX="8.4" refY="3.5" orient="auto">
    <path d="M0,0 L9,3.5 L0,7 z" fill="{AZUL}"/></marker>
  <marker id="fG" markerWidth="9" markerHeight="7" refX="8.4" refY="3.5" orient="auto">
    <path d="M0,0 L9,3.5 L0,7 z" fill="{GRIS}"/></marker>
  <marker id="tri" markerWidth="15" markerHeight="13" refX="14.2" refY="6.5" orient="auto">
    <path d="M0,0 L15,6.5 L0,13 z" fill="{FONDO}" stroke="{AZUL}" stroke-width="1.4"/></marker>
</defs>
"""


class Svg:
    def __init__(self, d):
        self.d, self.out = d, []

    def a(self, s):
        self.out.append(s)

    def rect(self, x, y, w, h, fill=FONDO, stroke=AZUL, sw=1.8, rx=6, dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" ry="{rx}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{ds}/>')

    def path(self, d, color=VERDE, sw=1.8, dash=None, marker=None, fill="none"):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        mk = f' marker-end="url(#{marker})"' if marker else ""
        self.a(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}"{ds}{mk} '
               f'stroke-linecap="round" stroke-linejoin="round"/>')

    def line(self, x1, y1, x2, y2, color=VERDE, sw=1.8, dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
               f'stroke-width="{sw}"{ds} stroke-linecap="round"/>')

    def txt(self, x, y, t, size=12, color=AZUL_OSC, weight="normal",
            anchor="start", family=FONT, italic=False):
        it = ' font-style="italic"' if italic else ""
        self.a(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
               f'fill="{color}" font-weight="{weight}" text-anchor="{anchor}"{it}>{esc(t)}</text>')

    def circ(self, cx, cy, r, fill=FONDO, stroke=AZUL, sw=2):
        self.a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
               f'stroke="{stroke}" stroke-width="{sw}"/>')

    def elip(self, cx, cy, rx, ry, fill="#E8F5F2", stroke=VERDE, sw=1.7):
        self.a(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def poli(self, pts, fill="#E8F5F2", stroke=VERDE, sw=1.7):
        p = " ".join(f"{x},{y}" for x, y in pts)
        self.a(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def render_svg(d):
    s = Svg(d)
    s.rect(0, 0, d.ancho, d.alto, FONDO, "none", 0, 0)
    s.txt(d.ancho / 2, 30, d.titulo, 17, AZUL_OSC, "700", "middle")

    for n in d.nodos.values():
        relleno, borde = n.relleno or FONDO, n.borde or AZUL

        if n.tipo in ("entidad", "tabla", "clase"):
            cab = 40 if n.tipo == "entidad" else (
                30 if n.tipo == "tabla" else 26 + (16 if n.estereo else 0))

            if n.tipo == "entidad":
                s.rect(n.x, n.y, n.w, n.h, n.relleno or "#EAF2F8", borde, 1.8, n.radio)
                s.txt(n.x + n.w / 2, n.y + 26, n.titulo, 12.5, AZUL_OSC, "700", "middle")
                if n.filas:
                    s.line(n.x, n.y + cab, n.x + n.w, n.y + cab, borde, 1.3)
                    for i, f in enumerate(n.filas):
                        s.txt(n.x + 12, n.y + cab + 17 + i * 19, f, 10.5, AZUL_OSC)

            elif n.tipo == "tabla":
                s.rect(n.x, n.y, n.w, n.h, FONDO, borde, 1.8, 4)
                s.path(f"M{n.x+4},{n.y} h{n.w-8} a4,4 0 0 1 4,4 v{cab-4} h{-n.w} "
                       f"v{-(cab-4)} a4,4 0 0 1 4,-4 z", fill="#EAF2F8")
                s.line(n.x, n.y + cab, n.x + n.w, n.y + cab, borde, 1.3)
                s.txt(n.x + n.w / 2, n.y + 20, n.titulo, 11.5, AZUL_OSC, "700", "middle")
                for i, (tipo, campo, clave) in enumerate(n.filas):
                    cy = n.y + cab + 14 + i * 19
                    s.txt(n.x + 8, cy, tipo, 9, GRIS)
                    s.txt(n.x + 58, cy, campo, 10, AZUL_OSC,
                          "700" if clave in ("PK", "UK") else "normal")
                    if clave:
                        s.txt(n.x + n.w - 8, cy, clave, 8, VERDE, "700", "end")

            else:
                s.rect(n.x, n.y, n.w, n.h, FONDO, borde, 1.8, 4)
                s.path(f"M{n.x+4},{n.y} h{n.w-8} a4,4 0 0 1 4,4 v{cab-4} h{-n.w} "
                       f"v{-(cab-4)} a4,4 0 0 1 4,-4 z", fill="#EAF2F8")
                if n.estereo:
                    s.txt(n.x + n.w / 2, n.y + 13, n.estereo, 8.5, GRIS, "normal",
                          "middle", italic=True)
                    s.txt(n.x + n.w / 2, n.y + 29, n.titulo, 12, AZUL_OSC, "700", "middle")
                else:
                    s.txt(n.x + n.w / 2, n.y + 17, n.titulo, 12, AZUL_OSC, "700", "middle")
                s.line(n.x, n.y + cab, n.x + n.w, n.y + cab, borde, 1.2)
                for i, f in enumerate(n.filas):
                    s.txt(n.x + 8, n.y + cab + 13 + i * 16, f, 9.5, AZUL_OSC,
                          family="Consolas, monospace")
                if n.metodos:
                    yy = n.y + cab + len(n.filas) * 16 + 5
                    s.line(n.x, yy, n.x + n.w, yy, borde, 1.2)
                    for i, m in enumerate(n.metodos):
                        s.txt(n.x + 8, yy + 13 + i * 16, m, 9.5, "#1E6E62",
                              family="Consolas, monospace")

        elif n.tipo == "proceso":
            s.rect(n.x, n.y, n.w, n.h, "#EAF2F8", AZUL, 1.8, 14)
            s.txt(n.x + 10, n.y + 18, n.titulo, 10.5, VERDE, "700")
            if n.subtitulo:
                s.txt(n.x + n.w / 2, n.y + 40, n.subtitulo, 10, AZUL_OSC, "600", "middle")

        elif n.tipo == "externo":
            s.rect(n.x, n.y, n.w, n.h, n.relleno or "#FDF2E9", borde, 1.8, 3)
            if n.detalle:
                s.txt(n.x + 10, n.y + 20, n.titulo, 10.5, AZUL_OSC, "700")
                if n.subtitulo:
                    s.txt(n.x + 10, n.y + 37, n.subtitulo, 9.5, VERDE, "600")
                s.txt(n.x + 10, n.y + 54, n.detalle[0], 8.8, "#5A6B78")
            else:
                s.txt(n.x + n.w / 2, n.y + n.h / 2 + 4, n.titulo, 11, AZUL_OSC, "600", "middle")

        elif n.tipo == "almacen":
            s.line(n.x, n.y, n.x + n.w, n.y, AZUL, 2.2)
            s.line(n.x, n.y + 26, n.x + n.w, n.y + 26, AZUL, 2.2)
            s.line(n.x, n.y, n.x, n.y + 26, AZUL, 2.2)
            s.line(n.x + n.w, n.y, n.x + n.w, n.y + 26, AZUL, 2.2)
            s.txt(n.x + 9, n.y + 18, n.titulo, 9.5, VERDE, "700")
            s.txt(n.x + 36, n.y + 18, n.subtitulo or "", 10, AZUL_OSC)

        elif n.tipo == "actor":
            cx, t0 = n.x + n.w / 2, n.y + 4
            s.circ(cx, t0 + 9, 8, FONDO, AZUL_OSC, 1.7)
            s.line(cx, t0 + 17, cx, t0 + 42, AZUL_OSC, 1.7)
            s.line(cx - 14, t0 + 26, cx + 14, t0 + 26, AZUL_OSC, 1.7)
            s.line(cx, t0 + 42, cx - 12, t0 + 58, AZUL_OSC, 1.7)
            s.line(cx, t0 + 42, cx + 12, t0 + 58, AZUL_OSC, 1.7)
            s.txt(cx, t0 + 74, n.titulo, 10.5, AZUL_OSC, "700", "middle")

        elif n.tipo == "caso":
            s.elip(n.x + n.w / 2, n.y + n.h / 2, n.w / 2, n.h / 2)
            s.txt(n.x + n.w / 2, n.y + n.h / 2 + 4, n.titulo, 10, AZUL_OSC, "normal", "middle")

        elif n.tipo == "rombo":
            cx, cy = n.x + n.w / 2, n.y + n.h / 2
            s.poli([(cx, cy - n.h / 2), (cx + n.w / 2, cy),
                    (cx, cy + n.h / 2), (cx - n.w / 2, cy)])
            s.txt(cx, cy + 4, n.titulo, 9.5, "#1E6E62", "600", "middle")

        elif n.tipo == "barra":
            s.line(n.x, n.y, n.x + n.w, n.y, AZUL, 2.4)

    # ---- conexiones
    for e in d.edges:
        pts, _, _ = d.ruta(e)
        dp = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}" + "".join(
            f" L{p[0]:.1f},{p[1]:.1f}" for p in pts[1:])
        if e.flecha == "herencia":
            mk = "tri"
        elif e.flecha == "none":
            mk = None
        else:
            mk = "fA" if e.color == AZUL else ("fG" if e.color == GRIS else "fV")
        s.path(dp, e.color, e.grosor, e.dash, mk)

        if e.etiqueta:
            if e.etiqueta_pos:
                ex, ey = e.etiqueta_pos
            else:
                largo = sum(abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1])
                            for i in range(len(pts) - 1))
                mitad, acc = largo / 2.0, 0.0
                ex, ey = pts[0]
                for i in range(len(pts) - 1):
                    seg = abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1])
                    if seg > 0 and acc + seg >= mitad:
                        r = (mitad - acc) / seg
                        ex = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r
                        ey = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r
                        break
                    acc += seg
                ex, ey = ex + 6, ey - 6
            s.txt(ex, ey, e.etiqueta, 9, "#1E6E62")

    for (x, y, t, tam) in d.notas:
        s.txt(x, y, t, tam, GRIS, "normal", "middle")

    cab = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{d.ancho}" height="{d.alto}" '
           f'viewBox="0 0 {d.ancho} {d.alto}"><title>{esc(d.titulo)}</title>')
    return cab + DEFS + "".join(s.out) + "</svg>"


# ==================================================================
#  .drawio
# ==================================================================
def render_drawio(d):
    celdas = []
    cid = [1]

    def nid():
        cid[0] += 1
        return f"x{cid[0]}"

    for n in d.nodos.values():
        # ---- tabla
        if n.tipo == "tabla":
            hijos = ""
            for i, (tipo, campo, clave) in enumerate(n.filas):
                neg = "fontStyle=1;" if clave in ("PK", "UK") else ""
                texto = f"{tipo}  {campo}" + (f"   [{clave}]" if clave else "")
                hijos += (f'<mxCell id="{n.id}_f{i}" value="{esc(texto)}" '
                          f'style="text;html=1;align=left;verticalAlign=middle;spacingLeft=6;'
                          f'fontSize=9;{neg}" vertex="1" parent="{n.id}">'
                          f'<mxGeometry y="{30 + i * 19}" width="{n.w}" height="19" as="geometry"/>'
                          f'</mxCell>')
            celdas.append(
                f'<mxCell id="{n.id}" value="{esc(n.titulo)}" style="swimlane;fontStyle=1;'
                f'align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;startSize=30;'
                f'horizontalStack=0;resizeParent=1;resizeParentMax=0;collapsible=0;marginBottom=0;'
                f'html=1;fillColor=#EAF2F8;strokeColor={AZUL};fontSize=11.5;" vertex="1" parent="1">'
                f'<mxGeometry x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" as="geometry"/>'
                f'</mxCell>' + hijos)
            continue

        # ---- clase
        if n.tipo == "clase":
            cab = 26 + (16 if n.estereo else 0)
            hijos = ""
            if n.estereo:
                hijos += (f'<mxCell id="{n.id}_e" value="{esc(n.estereo)}" '
                          f'style="text;html=1;align=center;verticalAlign=middle;fontSize=8.5;'
                          f'fontColor={GRIS};fontStyle=2;" vertex="1" parent="{n.id}">'
                          f'<mxGeometry y="3" width="{n.w}" height="14" as="geometry"/></mxCell>')
            for i, f in enumerate(n.filas):
                hijos += (f'<mxCell id="{n.id}_c{i}" value="{esc(f)}" style="text;html=1;'
                          f'align=left;verticalAlign=middle;spacingLeft=6;fontSize=9;'
                          f'fontFamily=Consolas;" vertex="1" parent="{n.id}">'
                          f'<mxGeometry y="{cab + i * 16}" width="{n.w}" height="16" as="geometry"/>'
                          f'</mxCell>')
            if n.metodos:
                base = cab + len(n.filas) * 16 + 5
                for i, m in enumerate(n.metodos):
                    hijos += (f'<mxCell id="{n.id}_m{i}" value="{esc(m)}" style="text;html=1;'
                              f'align=left;verticalAlign=middle;spacingLeft=6;fontSize=9;'
                              f'fontFamily=Consolas;fontColor=#1E6E62;" vertex="1" parent="{n.id}">'
                              f'<mxGeometry y="{base + i * 16}" width="{n.w}" height="16" '
                              f'as="geometry"/></mxCell>')
            celdas.append(
                f'<mxCell id="{n.id}" value="{esc(n.titulo)}" style="swimlane;fontStyle=1;'
                f'align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;'
                f'startSize={cab};horizontalStack=0;resizeParent=1;resizeParentMax=0;'
                f'collapsible=0;marginBottom=0;html=1;fillColor=#EAF2F8;strokeColor={AZUL};'
                f'fontSize=12;" vertex="1" parent="1">'
                f'<mxGeometry x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" as="geometry"/>'
                f'</mxCell>' + hijos)
            continue

        # ---- resto de formas: HTML crudo que se escapa una sola vez
        if n.tipo == "entidad":
            partes = ["<b>" + n.titulo + "</b>"] + (["<hr>"] + list(n.filas) if n.filas else [])
            html_crudo = "<br>".join(partes)
            estilo = (f"rounded=1;whiteSpace=wrap;html=1;fillColor={n.relleno or '#EAF2F8'};"
                      f"strokeColor={AZUL};fontSize=11;align=center;verticalAlign=top;spacingTop=4;")

        elif n.tipo == "rombo":
            html_crudo = n.titulo
            estilo = (f"rhombus;whiteSpace=wrap;html=1;fillColor=#E8F5F2;strokeColor={VERDE};"
                      f"fontSize=9.5;")

        elif n.tipo == "externo":
            if n.detalle:
                html_crudo = (f"<b>{n.titulo}</b><br>"
                              f"<font color='{VERDE}'>{n.subtitulo or ''}</font><br>"
                              f"<font style='font-size:9px'>{n.detalle[0]}</font>")
                estilo = (f"rounded=0;whiteSpace=wrap;html=1;fillColor={n.relleno or '#F7FAFC'};"
                          f"strokeColor={n.borde or NARANJA};fontSize=10.5;align=left;"
                          f"verticalAlign=top;spacingLeft=8;spacingTop=6;")
            else:
                html_crudo = n.titulo
                estilo = (f"rounded=0;whiteSpace=wrap;html=1;fillColor={n.relleno or '#FDF2E9'};"
                          f"strokeColor={n.borde or NARANJA};fontSize=11;")

        elif n.tipo == "proceso":
            html_crudo = f"<b>{n.titulo}</b><br>{n.subtitulo or ''}"
            estilo = (f"rounded=1;arcSize=24;whiteSpace=wrap;html=1;fillColor=#EAF2F8;"
                      f"strokeColor={AZUL};fontSize=10;align=center;")

        elif n.tipo == "almacen":
            html_crudo = f"<b>{n.titulo}</b>  {n.subtitulo or ''}"
            estilo = ("shape=partialRectangle;html=1;whiteSpace=wrap;connectable=1;"
                      "fillColor=none;top=1;bottom=1;left=1;right=1;strokeColor=" + AZUL +
                      ";fontSize=10;align=left;spacingLeft=8;")

        elif n.tipo == "actor":
            html_crudo = n.titulo
            estilo = ("shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;"
                      f"outlineConnect=0;fillColor=#FFFFFF;strokeColor={AZUL_OSC};fontSize=10.5;")

        elif n.tipo == "caso":
            html_crudo = n.titulo
            estilo = (f"ellipse;whiteSpace=wrap;html=1;fillColor=#E8F5F2;strokeColor={VERDE};"
                      f"fontSize=10;")

        elif n.tipo == "barra":
            html_crudo = ""
            estilo = f"line;strokeWidth=2.4;html=1;fillColor=none;strokeColor={AZUL};"

        else:
            html_crudo = n.titulo
            estilo = f"rounded=0;whiteSpace=wrap;html=1;strokeColor={AZUL};"

        celdas.append(
            f'<mxCell id="{n.id}" value="{esc(html_crudo)}" style="{estilo}" vertex="1" parent="1">'
            f'<mxGeometry x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" as="geometry"/></mxCell>')

    # ---- conexiones con anclas reales y waypoints
    for i, e in enumerate(d.edges):
        fx, fy = e.sport if isinstance(e.sport, (tuple, list)) else ANCLAS[e.sport][:2]
        tx, ty = e.dport if isinstance(e.dport, (tuple, list)) else ANCLAS[e.dport][:2]
        estilo = ("edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"
                  f"exitX={fx};exitY={fy};exitDx=0;exitDy=0;"
                  f"entryX={tx};entryY={ty};entryDx=0;entryDy=0;"
                  f"strokeColor={e.color};strokeWidth={e.grosor};fontSize=9;")
        if e.dash:
            estilo += "dashed=1;dashPattern=6 4;"
        if e.flecha == "none":
            estilo += "endArrow=none;"
        elif e.flecha == "herencia":
            estilo += "endArrow=block;endFill=0;endSize=10;"
        else:
            estilo += "endArrow=classic;"

        if e.via:
            pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in e.via)
            geo = (f'<mxGeometry relative="1" as="geometry">'
                   f'<Array as="points">{pts}</Array></mxGeometry>')
        else:
            geo = '<mxGeometry relative="1" as="geometry"/>'

        celdas.append(
            f'<mxCell id="e{i}" value="{esc(e.etiqueta)}" style="{estilo}" edge="1" parent="1" '
            f'source="{e.src}" target="{e.dst}">{geo}</mxCell>')

    for (x, y, texto, tam) in d.notas:
        celdas.append(
            f'<mxCell id="{nid()}" value="{esc(texto)}" style="text;html=1;align=center;'
            f'verticalAlign=middle;fontSize={tam};fontColor={GRIS};" vertex="1" parent="1">'
            f'<mxGeometry x="{x - 420}" y="{y - 14}" width="840" height="20" as="geometry"/>'
            f'</mxCell>')

    return (
        f'<mxfile host="app.diagrams.net" type="device">'
        f'<diagram id="{d.nombre}" name="{d.nombre}">'
        f'<mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" '
        f'connect="1" arrows="1" fold="1" page="1" pageScale="1" '
        f'pageWidth="{max(1169, d.ancho)}" pageHeight="{max(827, d.alto)}" math="0" shadow="0">'
        f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(celdas)}</root>'
        f'</mxGraphModel></diagram></mxfile>'
    )
