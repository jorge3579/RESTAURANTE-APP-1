#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Renderiza archivos .drawio a SVG/PNG sin necesidad de draw.io instalado.

Lee la geometría real del archivo editado (posiciones, anclas exitX/exitY,
entryX/entryY y waypoints) y reproduce las formas que usa el proyecto:
  · ellipse            -> proceso (círculo con número)
  · rounded=0          -> entidad externa (rectángulo)
  · shape=partialRectangle -> almacén de datos (banda abierta)

Uso:
    python drawio_render.py <archivo.drawio> [escala]
"""
import html
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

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


# ------------------------------------------------------------------
#  Utilidades de estilo
# ------------------------------------------------------------------
def estilo_dict(style):
    d = {}
    for parte in (style or "").split(";"):
        if "=" in parte:
            k, v = parte.split("=", 1)
            d[k.strip()] = v.strip()
        elif parte.strip():
            d[parte.strip()] = True
    return d


def color(st, clave, por_defecto):
    v = st.get(clave)
    if not v or not isinstance(v, str):
        return por_defecto
    if v.lower() == "none":
        return "none"
    return v


TAG_RE = re.compile(r"<[^>]+>")


def texto_plano(valor):
    """Convierte el HTML del value en líneas de texto plano."""
    if not valor:
        return []
    v = valor.replace("<br>", "\n").replace("<br/>", "\n").replace("&nbsp;", " ")
    v = re.sub(r"</div>\s*<div", "\n<div", v)
    v = re.sub(r"</div>", "\n", v)
    v = TAG_RE.sub("", v)
    v = html.unescape(v)
    lineas = [l.strip() for l in v.split("\n")]
    return [l for l in lineas if l]


def numero_proceso(valor):
    """Extrae el número del proceso del HTML del value."""
    if not valor:
        return ""
    m = re.search(r"<b>\s*([\d.]+)\s*</b>", valor)
    if m:
        return m.group(1)
    lineas = texto_plano(valor)
    if lineas and re.fullmatch(r"[\d.]+", lineas[0]):
        return lineas[0]
    return ""


def codigo_almacen(valor):
    if not valor:
        return "", ""
    m = re.search(r"<b>\s*([A-Z]\d+)\s*</b>", valor)
    if m:
        codigo = m.group(1)
        resto = texto_plano(valor)
        nombre = resto[-1] if resto else ""
        if nombre.startswith(codigo):
            nombre = nombre[len(codigo):].strip()
        return codigo, nombre
    lineas = texto_plano(valor)
    if lineas:
        partes = lineas[0].split(None, 1)
        return partes[0], (partes[1] if len(partes) > 1 else "")
    return "", ""


# ------------------------------------------------------------------
#  Modelo
# ------------------------------------------------------------------
class Forma:
    def __init__(self, id, tipo, x, y, w, h, valor="", estilo=""):
        self.id, self.tipo = id, tipo
        self.x, self.y, self.w, self.h = x, y, w, h
        self.valor = valor or ""
        self.st = estilo_dict(estilo)
        self._parsear()

    def _parsear(self):
        st = self.st
        self.relleno = color(st, "fillColor", FONDO)
        self.borde = color(st, "strokeColor", AZUL)
        self.grosor = float(st.get("strokeWidth", 1.5) or 1.5)
        if self.tipo == "proceso":
            self.numero = numero_proceso(self.valor)
            lineas = texto_plano(self.valor)
            # quitar la linea que solo contiene el numero
            if lineas and self.numero and lineas[0].strip() == self.numero:
                lineas = lineas[1:]
            elif lineas and self.numero and lineas[0].startswith(self.numero):
                resto = lineas[0][len(self.numero):].strip()
                lineas = ([resto] if resto else []) + lineas[1:]
            self.lineas = lineas or [""]
        elif self.tipo == "almacen":
            self.numero, self.nombre = codigo_almacen(self.valor)
            self.lineas = [self.nombre]
        else:
            self.numero = ""
            self.lineas = texto_plano(self.valor) or [""]

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def punto_ancla(self, fx, fy):
        """Punto sobre el borde de la forma según la fracción (fx, fy)."""
        if self.tipo == "proceso":
            # sobre la elipse
            ang = math.atan2((fy - 0.5) * self.h, (fx - 0.5) * self.w)
            return (self.cx + (self.w / 2) * math.cos(ang),
                    self.cy + (self.h / 2) * math.sin(ang))
        return (self.x + self.w * fx, self.y + self.h * fy)


class Conexion:
    def __init__(self, id, src, dst, valor, estilo, waypoints):
        self.id, self.src, self.dst = id, src, dst
        self.valor = valor or ""
        st = estilo_dict(estilo)
        self.color = color(st, "strokeColor", VERDE)
        self.grosor = float(st.get("strokeWidth", 1.5) or 1.5)
        self.dash = st.get("dashed") == "1"
        self.exit = (float(st.get("exitX", 0.5)), float(st.get("exitY", 0.5)))
        self.entry = (float(st.get("entryX", 0.5)), float(st.get("entryY", 0.5)))
        self.waypoints = waypoints
        self.etiqueta = " ".join(texto_plano(self.valor))


# ------------------------------------------------------------------
#  Lectura del archivo
# ------------------------------------------------------------------
def leer_drawio(ruta):
    root = ET.parse(ruta).getroot()
    modelo = root.find(".//mxGraphModel")
    ancho = float(modelo.get("pageWidth", 1200)) if modelo is not None else 1200
    alto = float(modelo.get("pageHeight", 800)) if modelo is not None else 800

    formas, orden = {}, []
    conexiones = []

    for c in root.findall(".//mxCell"):
        estilo = c.get("style") or ""
        valor = c.get("value") or ""
        geo = c.find("mxGeometry")

        if c.get("vertex") == "1" and geo is not None:
            x = float(geo.get("x", 0) or 0)
            y = float(geo.get("y", 0) or 0)
            w = float(geo.get("width", 0) or 0)
            h = float(geo.get("height", 0) or 0)
            if w <= 0 or h <= 0:
                continue
            if "ellipse" in estilo:
                tipo = "proceso"
            elif "partialRectangle" in estilo:
                tipo = "almacen"
            elif "rhombus" in estilo:
                tipo = "rombo"
            else:
                tipo = "entidad"
            f = Forma(c.get("id"), tipo, x, y, w, h, valor, estilo)
            formas[f.id] = f
            orden.append(f)
            continue

        if c.get("edge") == "1":
            pts = []
            if geo is not None:
                arr = geo.find("Array")
                if arr is not None:
                    for p in arr.findall("mxPoint"):
                        try:
                            pts.append((float(p.get("x")), float(p.get("y"))))
                        except (TypeError, ValueError):
                            pass
            conexiones.append(Conexion(c.get("id"), c.get("source"), c.get("target"),
                                       valor, estilo, pts))

    return ancho, alto, orden, formas, conexiones


# ------------------------------------------------------------------
#  Dibujo
# ------------------------------------------------------------------
DEFS = f"""
<defs>
  <marker id="fl" markerWidth="10" markerHeight="8" refX="9.2" refY="4" orient="auto">
    <path d="M0,0 L10,4 L0,8 z" fill="{VERDE}"/></marker>
  <marker id="flA" markerWidth="10" markerHeight="8" refX="9.2" refY="4" orient="auto">
    <path d="M0,0 L10,4 L0,8 z" fill="{AZUL}"/></marker>
</defs>
"""


def ortogonalizar(pts):
    """Fuerza que todos los tramos sean horizontales o verticales."""
    if len(pts) < 2:
        return pts
    out = [pts[0]]
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        if abs(x1 - x2) > 0.5 and abs(y1 - y2) > 0.5:
            # intercalar esquina
            out.append((x2, y1))
        out.append((x2, y2))
    limpio = [out[0]]
    for p in out[1:]:
        if abs(p[0] - limpio[-1][0]) > 0.4 or abs(p[1] - limpio[-1][1]) > 0.4:
            limpio.append(p)
    return limpio


def render(ruta_drawio, escala=2.0):
    ancho, alto, orden, formas, conexiones = leer_drawio(ruta_drawio)
    o = []

    o.append(f'<rect width="{ancho}" height="{alto}" fill="{FONDO}"/>')

    # ---------------- conexiones (debajo de las formas para que el rótulo quede encima)
    for cn in conexiones:
        a = formas.get(cn.src)
        b = formas.get(cn.dst)
        if a is None or b is None:
            continue
        p0 = a.punto_ancla(*cn.exit)
        p1 = b.punto_ancla(*cn.entry)
        pts = [p0] + list(cn.waypoints) + [p1]
        pts = ortogonalizar(pts)
        d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}" + "".join(
            f" L{p[0]:.1f},{p[1]:.1f}" for p in pts[1:])
        mk = "flA" if cn.color == AZUL else "fl"
        dash = ' stroke-dasharray="6 4"' if cn.dash else ""
        o.append(f'<path d="{d}" fill="none" stroke="{cn.color}" stroke-width="{cn.grosor}"'
                 f'{dash} marker-end="url(#{mk})" stroke-linecap="round" '
                 f'stroke-linejoin="round"/>')
        o.append(f'<circle cx="{p0[0]:.1f}" cy="{p0[1]:.1f}" r="2.2" fill="{cn.color}"/>')

    # ---------------- formas
    for f in orden:
        if f.tipo == "proceso":
            o.append(f'<ellipse cx="{f.cx:.1f}" cy="{f.cy:.1f}" rx="{f.w/2:.1f}" '
                     f'ry="{f.h/2:.1f}" fill="{f.relleno}" stroke="{f.borde}" '
                     f'stroke-width="{f.grosor}"/>')
            if f.numero:
                o.append(f'<text x="{f.cx - f.w*0.30:.1f}" y="{f.cy - f.h*0.30:.1f}" '
                         f'font-family="{FONT}" font-size="10.5" fill="{AZUL}" '
                         f'font-weight="700" text-anchor="middle">{esc(f.numero)}</text>')
            n = len(f.lineas)
            y0 = f.cy - (n - 1) * 6.0
            for i, ln in enumerate(f.lineas):
                o.append(f'<text x="{f.cx:.1f}" y="{y0 + i*12.5 + 4:.1f}" font-family="{FONT}" '
                         f'font-size="9.5" fill="{TINTA}" font-weight="600" '
                         f'text-anchor="middle">{esc(ln)}</text>')

        elif f.tipo == "almacen":
            # dos líneas paralelas con el nombre entre ellas
            o.append(f'<line x1="{f.x}" y1="{f.y}" x2="{f.x+f.w}" y2="{f.y}" '
                     f'stroke="{f.borde}" stroke-width="1.8"/>')
            o.append(f'<line x1="{f.x}" y1="{f.y+f.h}" x2="{f.x+f.w}" y2="{f.y+f.h}" '
                     f'stroke="{f.borde}" stroke-width="1.8"/>')
            o.append(f'<text x="{f.x+8:.1f}" y="{f.cy+4:.1f}" font-family="{FONT}" '
                     f'font-size="9.5" fill="{VERDE}" font-weight="700" '
                     f'text-anchor="start">{esc(f.numero)}</text>')
            o.append(f'<text x="{f.x+40:.1f}" y="{f.cy+4:.1f}" font-family="{FONT}" '
                     f'font-size="9.5" fill="{TINTA}" text-anchor="start">'
                     f'{esc(f.nombre)}</text>')

        elif f.tipo == "rombo":
            cx, cy = f.cx, f.cy
            pts = f"{cx},{f.y} {f.x+f.w},{cy} {cx},{f.y+f.h} {f.x},{cy}"
            o.append(f'<polygon points="{pts}" fill="{f.relleno}" stroke="{f.borde}" '
                     f'stroke-width="{f.grosor}"/>')
            for i, ln in enumerate(f.lineas):
                o.append(f'<text x="{cx:.1f}" y="{cy + i*12 + 4:.1f}" font-family="{FONT}" '
                         f'font-size="9.5" fill="{TINTA}" text-anchor="middle">{esc(ln)}</text>')

        else:  # entidad
            rx = 6 if "rounded=1" in str(f.st) else 0
            o.append(f'<rect x="{f.x}" y="{f.y}" width="{f.w}" height="{f.h}" rx="{rx}" '
                     f'ry="{rx}" fill="{f.relleno}" stroke="{f.borde}" '
                     f'stroke-width="{f.grosor}"/>')
            n = len(f.lineas)
            y0 = f.cy - (n - 1) * 7.0
            for i, ln in enumerate(f.lineas):
                o.append(f'<text x="{f.cx:.1f}" y="{y0 + i*14 + 4:.1f}" font-family="{FONT}" '
                         f'font-size="10.5" fill="{TINTA}" font-weight="600" '
                         f'text-anchor="middle">{esc(ln)}</text>')

    # ---------------- rótulos de los flujos, encima de todo
    ocupados = []
    for f in orden:
        ocupados.append((f.x - 4, f.y - 4, f.x + f.w + 4, f.y + f.h + 4))

    def caja_texto(cx, cy, txt, tam=9.0):
        w = len(txt) * tam * 0.52 + 6
        h = tam * 1.6
        return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

    def solapa(a, b, m=2):
        return not (a[2] + m < b[0] or a[0] - m > b[2] or
                    a[3] + m < b[1] or a[1] - m > b[3])

    for cn in conexiones:
        a = formas.get(cn.src)
        b = formas.get(cn.dst)
        if a is None or b is None or not cn.etiqueta:
            continue
        p0 = a.punto_ancla(*cn.exit)
        p1 = b.punto_ancla(*cn.entry)
        pts = ortogonalizar([p0] + list(cn.waypoints) + [p1])

        # longitud acumulada
        segs = []
        total = 0.0
        for i in range(len(pts) - 1):
            L = math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1])
            segs.append((i, L))
            total += L
        if total < 1:
            continue

        elegido = None
        for frac in (0.5, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74, 0.18, 0.82):
            objetivo = frac * total
            acc = 0.0
            for i, L in segs:
                if L <= 0:
                    continue
                if acc + L >= objetivo:
                    r = (objetivo - acc) / L
                    x1, y1 = pts[i]
                    x2, y2 = pts[i+1]
                    px = x1 + (x2 - x1) * r
                    py = y1 + (y2 - y1) * r
                    horizontal = abs(y2 - y1) < 0.5
                    # desplazamientos perpendiculares al tramo
                    offsets = ((0, -12), (0, 14), (0, -24), (0, 26)) if horizontal \
                              else ((13, -2), (-13, -2), (26, -2), (-26, -2))
                    for ox, oy in offsets:
                        cx, cy = px + ox, py + oy
                        caja = caja_texto(cx, cy, cn.etiqueta)
                        if any(solapa(caja, c) for c in ocupados):
                            continue
                        elegido = (cx, cy, caja)
                        break
                    break
                acc += L
            if elegido:
                break

        if elegido is None:
            # último recurso: punto medio, se acepta superposición
            mid = pts[len(pts) // 2]
            cx, cy = mid[0] + 6, mid[1] - 12
            elegido = (cx, cy, caja_texto(cx, cy, cn.etiqueta))

        cx, cy, caja = elegido
        ocupados.append(caja)
        o.append(f'<text x="{cx:.1f}" y="{cy + 3.2:.1f}" font-family="{FONT}" '
                 f'font-size="9" fill="#1E6E62" text-anchor="middle">'
                 f'{esc(cn.etiqueta)}</text>')

    cab = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho*escala:.0f}" '
           f'height="{alto*escala:.0f}" viewBox="0 0 {ancho} {alto}">')
    return cab + DEFS + "".join(o) + "</svg>"


def main():
    if len(sys.argv) < 2:
        print("uso: drawio_render.py <archivo.drawio> [escala]")
        return 1
    ruta = sys.argv[1]
    escala = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
    svg = render(ruta, escala)
    salida = os.path.splitext(ruta)[0] + ".svg"
    with open(salida, "w", encoding="utf-8") as f:
        f.write(svg)
    print("generado:", salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
