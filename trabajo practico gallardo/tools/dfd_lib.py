#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Motor de DFD según la cátedra (Modelo y Sistemas II — Prof. Osorio).

Símbolos:
  · Entidad externa  → rectángulo
  · Proceso          → círculo con número en el vértice superior izquierdo
  · Almacén de datos → dos líneas paralelas con el nombre entre ellas (D1, D2…)
  · Flujo de datos   → flecha rotulada

Reglas que verifica:
  · Todo proceso tiene al menos una entrada y una salida.
  · Entidad ↔ Almacén  y  Almacén ↔ Almacén no están permitidos.
  · Ningún segmento atraviesa una caja.
  · Ninguna etiqueta se superpone a una caja ni a otra etiqueta.

Genera .drawio (editable, con conexiones reales) y .svg (para el PNG del PDF).
"""
import html
import math
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG = os.path.join(BASE, "diagramas")

AZUL = "#1F4E79"
AZUL_CLARO = "#EAF2F8"
VERDE = "#2A9D8F"
NARANJA = "#C96A1F"
GRIS = "#8FA3B0"
TINTA = "#1A2A38"
FONDO = "#FFFFFF"
FONT = "Segoe UI, Arial, sans-serif"


def esc(t):
    return html.escape(str(t), quote=True)


# ==================================================================
#  Elementos
# ==================================================================
class Caja:
    """Elemento con posición y tamaño. tipo: entidad | proceso | almacen."""

    def __init__(self, id, tipo, x, y, w, h, nombre="", numero=None, lineas=None):
        self.id, self.tipo = id, tipo
        self.x, self.y, self.w, self.h = x, y, w, h
        self.nombre = nombre
        self.numero = numero
        self.lineas = lineas or ([nombre] if nombre else [])

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def borde(self, lado):
        if lado == "N":
            return (self.cx, self.y)
        if lado == "S":
            return (self.cx, self.y + self.h)
        if lado == "W":
            return (self.x, self.cy)
        return (self.x + self.w, self.cy)

    def punto(self, lado, desp=0.0):
        """Punto de anclaje. En los procesos (círculos) se calcula sobre la
        circunferencia; en el resto, sobre el borde del rectángulo."""
        if self.tipo == "proceso":
            r = self.w / 2
            # dirección base del lado
            base = {"N": -90, "S": 90, "W": 180, "E": 0,
                    "NW": -135, "NE": -45, "SW": 135, "SE": 45}[lado]
            # desplazamiento angular: el desplazamiento lineal se convierte en ángulo
            ang = base + (desp / r) * (180.0 / 3.1415926535)
            import math
            rad = math.radians(ang)
            return (self.cx + r * math.cos(rad), self.cy + r * math.sin(rad))

        if lado == "N":
            return (self.cx + desp, self.y)
        if lado == "S":
            return (self.cx + desp, self.y + self.h)
        if lado == "W":
            return (self.x, self.cy + desp)
        return (self.x + self.w, self.cy + desp)

    def caja(self, margen=0):
        return (self.x - margen, self.y - margen,
                self.x + self.w + margen, self.y + self.h + margen)


class Flujo:
    def __init__(self, src, lado_src, dst, lado_dst, etiqueta="", via=None,
                 desp_src=0.0, desp_dst=0.0, color=VERDE, curva=True,
                 etiqueta_pos=None):
        self.src, self.lado_src = src, lado_src
        self.dst, self.lado_dst = dst, lado_dst
        self.etiqueta = etiqueta
        self.via = via or []
        self.desp_src = desp_src
        self.desp_dst = desp_dst
        self.color = color
        self.curva = curva
        self.etiqueta_pos = etiqueta_pos


# ==================================================================
#  Enrutador ortogonal con A* sobre grilla
# ==================================================================
def _ruta_astar(p0, p1, obstaculos, ancho, alto, paso=10, margen=8):
    """
    Busca un camino ortogonal de p0 a p1 esquivando los rectángulos.
    Devuelve una lista de puntos (o None si no hay camino).
    """
    import heapq

    def a_grid(v):
        return int(round(v / paso))

    gx = ancho // paso + 2
    gy = alto // paso + 2

    # celdas bloqueadas
    bloqueadas = set()
    for (x1, y1, x2, y2) in obstaculos:
        for i in range(a_grid(x1), a_grid(x2) + 1):
            for j in range(a_grid(y1), a_grid(y2) + 1):
                bloqueadas.add((i, j))

    ini = (a_grid(p0[0]), a_grid(p0[1]))
    fin = (a_grid(p1[0]), a_grid(p1[1]))
    if ini in bloqueadas:
        bloqueadas.discard(ini)
    if fin in bloqueadas:
        bloqueadas.discard(fin)

    # vecinos: 4 direcciones
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def heur(a):
        return abs(a[0] - fin[0]) + abs(a[1] - fin[1])

    abiertos = [(heur(ini), 0, ini)]
    vino_de = {}
    costo = {ini: 0}
    visto = set()

    while abiertos:
        f, g, actual = heapq.heappop(abiertos)
        if actual == fin:
            # reconstruir
            camino = [actual]
            while actual in vino_de:
                actual = vino_de[actual]
                camino.append(actual)
            camino.reverse()
            pts = [(c[0] * paso, c[1] * paso) for c in camino]
            # comprimir colineales
            limpio = [pts[0]]
            for i in range(1, len(pts) - 1):
                ax, ay = limpio[-1]
                bx, by = pts[i]
                cx, cy = pts[i + 1]
                if (ax == bx == cx) or (ay == by == cy):
                    continue
                limpio.append((bx, by))
            limpio.append(pts[-1])
            return limpio

        if actual in visto:
            continue
        visto.add(actual)

        for dx, dy in dirs:
            vec = (actual[0] + dx, actual[1] + dy)
            if vec[0] < 0 or vec[1] < 0 or vec[0] >= gx or vec[1] >= gy:
                continue
            if vec in bloqueadas and vec != fin:
                continue
            nuevo = g + 1
            if nuevo < costo.get(vec, 10**9):
                costo[vec] = nuevo
                vino_de[vec] = actual
                heapq.heappush(abiertos, (nuevo + heur(vec), nuevo, vec))
    return None



class DFD:
    def __init__(self, nombre, titulo, subtitulo="", ancho=1400, alto=900):
        self.nombre, self.titulo, self.subtitulo = nombre, titulo, subtitulo
        self.ancho, self.alto = ancho, alto
        self.cajas = {}
        self.flujos = []
        self.notas = []
        self.etiquetas_puestas = []
        self.errores = []
        self.avisos = []

    # ---------------------------------------------------- construcción
    def entidad(self, id, x, y, nombre, w=170, h=62):
        c = Caja(id, "entidad", x, y, w, h, nombre)
        self.cajas[id] = c
        return c

    def proceso(self, id, numero, x, y, nombre, r=62, lineas=None):
        c = Caja(id, "proceso", x - r, y - r, r * 2, r * 2,
                 nombre, numero=numero, lineas=lineas)
        self.cajas[id] = c
        return c

    def almacen(self, id, codigo, x, y, nombre, w=250, h=46):
        c = Caja(id, "almacen", x, y, w, h, nombre, numero=codigo)
        self.cajas[id] = c
        return c

    def flujo(self, *a, **k):
        f = Flujo(*a, **k)
        self.flujos.append(f)
        return f

    def nota(self, x, y, texto, tam=10.5):
        self.notas.append((x, y, texto, tam))

    # ---------------------------------------------------- ruteo
    def ruta(self, f):
        """Ruta ortogonal que esquiva las demás cajas mediante A*."""
        a, b = self.cajas[f.src], self.cajas[f.dst]
        p0 = a.punto(f.lado_src, f.desp_src)
        p1 = b.punto(f.lado_dst, f.desp_dst)

        # obstáculos: todas las cajas menos origen y destino, infladas
        obs = []
        for c in self.cajas.values():
            if c.id in (f.src, f.dst):
                continue
            if c.tipo == "proceso":
                # obstáculo circular: se infla el cuadrado inscrito
                obs.append(c.caja(6))
            else:
                obs.append(c.caja(10))

        camino = _ruta_astar(p0, p1, obs, self.ancho, self.alto, paso=10)
        if camino is None:
            # sin camino: unir con waypoints declarados
            camino = [p0] + list(f.via) + [p1]
        else:
            # si el autor dio waypoints, se respetan insertándolos
            if f.via:
                camino = [p0] + list(f.via) + [p1]
                camino = self._orto(camino, f)

        # ortogonalizar y limpiar
        limpio = [camino[0]]
        for p in camino[1:]:
            if abs(p[0] - limpio[-1][0]) > 0.4 or abs(p[1] - limpio[-1][1]) > 0.4:
                limpio.append(p)

        # asegurar tramos puramente horizontales o verticales
        out = []
        for i in range(len(limpio) - 1):
            x1, y1 = limpio[i]
            x2, y2 = limpio[i + 1]
            out.append((x1, y1))
            if abs(x1 - x2) > 0.5 and abs(y1 - y2) > 0.5:
                d0 = f.lado_src if i == 0 else None
                if d0 in ("N", "S"):
                    out.append((x1, y2))
                else:
                    out.append((x2, y1))
        out.append(limpio[-1])

        final = [out[0]]
        for p in out[1:]:
            if abs(p[0] - final[-1][0]) > 0.4 or abs(p[1] - final[-1][1]) > 0.4:
                final.append(p)
        return final

    def _orto(self, pts, f):
        out = []
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            out.append((x1, y1))
            if abs(x1 - x2) > 0.5 and abs(y1 - y2) > 0.5:
                if i == 0 and f.lado_src in ("N", "S"):
                    out.append((x1, y2))
                elif i == len(pts) - 2 and f.lado_dst in ("N", "S"):
                    out.append((x2, y1))
                else:
                    out.append((x2, y1))
        out.append(pts[-1])
        return out

    # ---------------------------------------------------- etiquetas
    @staticmethod
    def _caja_texto(cx, cy, texto, tam=9.0):
        w = len(texto) * tam * 0.52 + 6
        h = tam * 1.5
        return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

    @staticmethod
    def _solapan(a, b, margen=2):
        return not (a[2] + margen < b[0] or a[0] - margen > b[2] or
                    a[3] + margen < b[1] or a[1] - margen > b[3])

    def _coloca_etiqueta(self, pts, texto, forzada=None):
        if forzada:
            caja = self._caja_texto(forzada[0], forzada[1], texto)
            self.etiquetas_puestas.append(caja)
            return forzada
        """Busca un punto sobre el recorrido donde la etiqueta no estorbe."""
        segs = []
        total = 0.0
        for i in range(len(pts) - 1):
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            L = math.hypot(x2 - x1, y2 - y1)
            segs.append((i, L))
            total += L
        if total < 1:
            return pts[0]

        cajas = [c.caja(6) for c in self.cajas.values()]
        for t in (0.5, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74):
            objetivo = t * total
            acc = 0.0
            for i, L in segs:
                if L <= 0:
                    continue
                if acc + L >= objetivo:
                    r = (objetivo - acc) / L
                    (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                    px = x1 + (x2 - x1) * r
                    py = y1 + (y2 - y1) * r
                    horiz = abs(y2 - y1) < 0.5
                    # desplazar perpendicular (siempre hacia arriba o derecha)
                    for off in ((0, -14), (0, 16), (16, -2), (-16, -2),
                                (0, -26), (0, 28), (28, -2), (-28, -2),
                                (0, -40), (0, 42)):
                        if horiz and off[0] != 0:
                            continue
                        if (not horiz) and off[1] != 0:
                            continue
                        cx, cy = px + off[0], py + off[1]
                        caja = self._caja_texto(cx, cy, texto)
                        if any(self._solapan(caja, c) for c in cajas):
                            continue
                        if any(self._solapan(caja, o) for o in self.etiquetas_puestas):
                            continue
                        self.etiquetas_puestas.append(caja)
                        return (cx, cy)
                    acc += L
                    continue
                acc += L
        # sin hueco: colocar en el punto medio, se marcará como aviso
        self.avisos.append(f"etiqueta sin hueco: «{texto}»")
        mid = pts[len(pts) // 2]
        caja = self._caja_texto(mid[0], mid[1] - 12, texto)
        self.etiquetas_puestas.append(caja)
        return (mid[0], mid[1] - 12)

    # ---------------------------------------------------- validación
    def verificar(self):
        self.errores = []
        self.avisos = []
        self.etiquetas_puestas = []

        # 1. cruces con cajas
        for f in self.flujos:
            pts = self.ruta(f)
            for i in range(len(pts) - 1):
                (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                for c in self.cajas.values():
                    if c.id in (f.src, f.dst):
                        continue
                    cx1, cy1, cx2, cy2 = c.caja(3)
                    if abs(y1 - y2) < 0.5 and cy1 < y1 < cy2:
                        if max(x1, x2) > cx1 and min(x1, x2) < cx2:
                            self.errores.append(
                                f"{f.src}->{f.dst}: cruza la caja '{c.id}' (horizontal)")
                    elif abs(x1 - x2) < 0.5 and cx1 < x1 < cx2:
                        if max(y1, y2) > cy1 and min(y1, y2) < cy2:
                            self.errores.append(
                                f"{f.src}->{f.dst}: cruza la caja '{c.id}' (vertical)")

        # 2. conexiones prohibidas
        for f in self.flujos:
            ta = self.cajas[f.src].tipo
            tb = self.cajas[f.dst].tipo
            if {ta, tb} == {"entidad", "almacen"}:
                self.errores.append(f"conexión prohibida entidad-almacén: {f.src}->{f.dst}")
            if ta == tb == "almacen":
                self.errores.append(f"conexión prohibida almacén-almacén: {f.src}->{f.dst}")

        # 3. todo proceso con entrada y salida
        for c in self.cajas.values():
            if c.tipo != "proceso":
                continue
            ent = any(f.dst == c.id for f in self.flujos)
            sal = any(f.src == c.id for f in self.flujos)
            if not ent:
                self.errores.append(f"proceso '{c.id}' sin flujo de entrada")
            if not sal:
                self.errores.append(f"proceso '{c.id}' sin flujo de salida")

        # 4. etiquetas: se colocan y se detectan las que no encontraron hueco
        for f in self.flujos:
            if f.etiqueta:
                self._coloca_etiqueta(self.ruta(f), f.etiqueta, f.etiqueta_pos)

        return self.errores


# ==================================================================
#  SVG
# ==================================================================
DEFS = f"""
<defs>
  <marker id="flecha" markerWidth="10" markerHeight="8" refX="9.2" refY="4" orient="auto">
    <path d="M0,0 L10,4 L0,8 z" fill="{VERDE}"/></marker>
  <marker id="flechaAzul" markerWidth="10" markerHeight="8" refX="9.2" refY="4" orient="auto">
    <path d="M0,0 L10,4 L0,8 z" fill="{AZUL}"/></marker>
</defs>
"""


class Svg:
    def __init__(self, d):
        self.d, self.o = d, []

    def a(self, s):
        self.o.append(s)

    def rect(self, x, y, w, h, fill=FONDO, stroke=AZUL, sw=1.6, rx=3, dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" ry="{rx}" '
               f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{ds}/>')

    def path(self, d, color=VERDE, sw=1.6, dash=None, marker=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        mk = f' marker-end="url(#{marker})"' if marker else ""
        self.a(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{ds}{mk} '
               f'stroke-linecap="round" stroke-linejoin="round"/>')

    def line(self, x1, y1, x2, y2, color=AZUL, sw=1.8, dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
               f'stroke-width="{sw}"{ds} stroke-linecap="round"/>')

    def circ(self, cx, cy, r, fill=AZUL_CLARO, stroke=AZUL, sw=1.8):
        self.a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
               f'stroke="{stroke}" stroke-width="{sw}"/>')

    def txt(self, x, y, t, size=11, color=TINTA, weight="normal",
            anchor="middle", family=FONT, style=""):
        self.a(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
               f'fill="{color}" font-weight="{weight}" text-anchor="{anchor}"{style}>{esc(t)}</text>')


def render_svg(d):
    s = Svg(d)
    s.rect(0, 0, d.ancho, d.alto, FONDO, "none", 0, 0)

    # encabezado
    s.txt(d.ancho / 2, 34, d.titulo, 17, TINTA, "700")
    if d.subtitulo:
        s.txt(d.ancho / 2, 56, d.subtitulo, 10.5, "#5A6B78")

    # ---- cajas
    for c in d.cajas.values():
        if c.tipo == "entidad":
            s.rect(c.x, c.y, c.w, c.h, "#FDF2E9", NARANJA, 1.6, 2)
            # partir el nombre en líneas si es largo
            lineas = c.nombre.split("\n")
            y0 = c.cy - (len(lineas) - 1) * 7
            for i, ln in enumerate(lineas):
                s.txt(c.cx, y0 + i * 14 + 4, ln, 10.5, TINTA, "600")

        elif c.tipo == "proceso":
            s.circ(c.cx, c.cy, c.w / 2, AZUL_CLARO, AZUL, 1.8)
            # número en el vértice superior izquierdo
            s.txt(c.cx - c.w * 0.30, c.cy - c.h * 0.30, c.numero, 10.5, AZUL, "700")
            lineas = c.lineas
            y0 = c.cy - (len(lineas) - 1) * 6.5
            for i, ln in enumerate(lineas):
                s.txt(c.cx, y0 + i * 12.5 + 4, ln, 9.5, TINTA, "600")

        elif c.tipo == "almacen":
            # banda abierta: dos líneas paralelas
            s.line(c.x, c.y, c.x + c.w, c.y, AZUL, 1.8)
            s.line(c.x, c.y + c.h, c.x + c.w, c.y + c.h, AZUL, 1.8)
            s.txt(c.x + 8, c.cy + 4, c.numero, 9.5, VERDE, "700", "start")
            s.txt(c.x + 40, c.cy + 4, c.nombre, 9.5, TINTA, "normal", "start")

    # ---- flujos
    for f in d.flujos:
        pts = d.ruta(f)
        dpath = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}" + "".join(
            f" L{p[0]:.1f},{p[1]:.1f}" for p in pts[1:])
        mk = "flechaAzul" if f.color == AZUL else "flecha"
        s.path(dpath, f.color, 1.5, None, mk)
        # punto de origen
        s.circ(pts[0][0], pts[0][1], 2.2, f.color, f.color, 0.8)

    # ---- etiquetas (después de validar, ya están ubicadas)
    for f in d.flujos:
        if not f.etiqueta:
            continue
        pos = d._coloca_etiqueta(d.ruta(f), f.etiqueta) if False else None
    # se recolocan en orden estable
    d.etiquetas_puestas = []
    for f in d.flujos:
        if not f.etiqueta:
            continue
        cx, cy = d._coloca_etiqueta(d.ruta(f), f.etiqueta, f.etiqueta_pos)
        s.txt(cx, cy + 3.2, f.etiqueta, 9, "#1E6E62")

    for (x, y, t, tam) in d.notas:
        s.txt(x, y, t, tam, GRIS)

    cab = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{d.ancho}" height="{d.alto}" '
           f'viewBox="0 0 {d.ancho} {d.alto}">'
           f'<title>{esc(d.titulo)}</title>')
    return cab + DEFS + "".join(s.o) + "</svg>"


# ==================================================================
#  .drawio
# ==================================================================
def render_drawio(d):
    celdas = []
    cid = [1]

    def nid():
        cid[0] += 1
        return f"n{cid[0]}"

    for c in d.cajas.values():
        if c.tipo == "entidad":
            etiqueta = "<br>".join(c.nombre.split("\n"))
            estilo = (f"rounded=0;whiteSpace=wrap;html=1;fillColor=#FDF2E9;"
                      f"strokeColor={NARANJA};fontSize=10.5;")
        elif c.tipo == "proceso":
            etiqueta = (f'<div style="text-align:left"><font style="font-size:10px" color="{AZUL}">'
                        f'<b>{c.numero}</b></font></div>'
                        f'<div style="text-align:center"><font style="font-size:9pt">'
                        f'{"<br>".join(c.lineas)}</font></div>')
            estilo = (f"ellipse;whiteSpace=wrap;html=1;fillColor={AZUL_CLARO};"
                      f"strokeColor={AZUL};fontSize=9.5;verticalAlign=middle;")
        else:
            etiqueta = f"<b>{c.numero}</b>&nbsp;&nbsp;{c.nombre}"
            estilo = (f"shape=partialRectangle;html=1;whiteSpace=wrap;connectable=1;"
                      f"fillColor=none;top=1;bottom=1;left=0;right=0;strokeColor={AZUL};"
                      f"fontSize=9.5;align=left;spacingLeft=8;")

        celdas.append(
            f'<mxCell id="{c.id}" value="{esc(etiqueta)}" style="{estilo}" vertex="1" parent="1">'
            f'<mxGeometry x="{c.x:.0f}" y="{c.y:.0f}" width="{c.w:.0f}" height="{c.h:.0f}" '
            f'as="geometry"/></mxCell>')

    anclas = {"N": (0.5, 0.0), "S": (0.5, 1.0), "W": (0.0, 0.5), "E": (1.0, 0.5),
              "NW": (0.5, 0.0), "NE": (0.5, 0.0),
              "SW": (0.5, 1.0), "SE": (0.5, 1.0)}

    for i, f in enumerate(d.flujos):
        ex, ey = anclas[f.lado_src]
        tx, ty = anclas[f.lado_dst]
        estilo = ("edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;"
                  f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
                  f"entryX={tx};entryY={ty};entryDx=0;entryDy=0;"
                  f"strokeColor={f.color};strokeWidth=1.5;fontSize=9;")
        if f.via:
            pts = "".join(f'<mxPoint x="{x:.0f}" y="{y:.0f}"/>' for x, y in f.via)
            geo = (f'<mxGeometry relative="1" as="geometry">'
                   f'<Array as="points">{pts}</Array></mxGeometry>')
        else:
            geo = '<mxGeometry relative="1" as="geometry"/>'
        celdas.append(
            f'<mxCell id="f{i}" value="{esc(f.etiqueta)}" style="{estilo}" edge="1" parent="1" '
            f'source="{f.src}" target="{f.dst}">{geo}</mxCell>')

    for (x, y, t, tam) in d.notas:
        celdas.append(
            f'<mxCell id="{nid()}" value="{esc(t)}" style="text;html=1;align=center;'
            f'verticalAlign=middle;fontSize={tam};fontColor={GRIS};" vertex="1" parent="1">'
            f'<mxGeometry x="{x - 430:.0f}" y="{y - 14:.0f}" width="860" height="20" as="geometry"/>'
            f'</mxCell>')

    return (
        f'<mxfile host="app.diagrams.net" type="device">'
        f'<diagram id="{d.nombre}" name="{d.nombre}">'
        f'<mxGraphModel dx="1500" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" '
        f'connect="1" arrows="1" fold="1" page="1" pageScale="1" '
        f'pageWidth="{d.ancho}" pageHeight="{d.alto}" math="0" shadow="0">'
        f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(celdas)}</root>'
        f'</mxGraphModel></diagram></mxfile>'
    )


def guardar(d):
    os.makedirs(DIAG, exist_ok=True)
    with open(os.path.join(DIAG, d.nombre + ".drawio"), "w", encoding="utf-8") as f:
        f.write(render_drawio(d))
    with open(os.path.join(DIAG, d.nombre + ".svg"), "w", encoding="utf-8") as f:
        f.write(render_svg(d))
