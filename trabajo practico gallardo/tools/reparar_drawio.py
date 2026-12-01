#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Repara las conexiones sueltas de los .drawio editados a mano.

Cada arreglo se deduce de la geometría (los waypoints terminan en el borde
de la caja correcta) y del rótulo del flujo. Solo se modifican las celdas
afectadas: posiciones, estilos y waypoints quedan intactos.
"""
import os
import sys
import xml.etree.ElementTree as ET

# (archivo, id de conexión, source, target)
ARREGLOS = [
    # nivel 0: los dos flujos verticales del Empleado
    ("dfd_nivel0.drawio", "f2", "emple", "p0"),   # movimientos y ventas registradas
    ("dfd_nivel0.drawio", "f3", "p0", "emple"),   # comprobante de venta

    # nivel 1
    ("dfd_nivel1.drawio", "f5", "p4", "admin"),   # reportes y alertas de stock crítico
    ("dfd_nivel1.drawio", "f6", "p5", "emple"),   # sesión autorizada
    ("dfd_nivel1.drawio", "f10", "p2", "d2"),     # movimiento de stock
    ("dfd_nivel1.drawio", "f17", "p5", "p6"),     # operación autorizada
]


def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    diag = os.path.join(base, "diagramas")
    seco = "--aplicar" not in sys.argv

    por_archivo = {}
    for arch, cid, src, dst in ARREGLOS:
        por_archivo.setdefault(arch, []).append((cid, src, dst))

    total = 0
    for arch, items in por_archivo.items():
        ruta = os.path.join(diag, arch)
        if not os.path.exists(ruta):
            print(f"falta: {arch}")
            continue
        tree = ET.parse(ruta)
        root = tree.getroot()
        ids = {e.get("id"): e for e in root.findall(".//mxCell") if e.get("id")}
        vertices = {e.get("id") for e in root.findall(".//mxCell") if e.get("vertex") == "1"}

        print(f"=== {arch} ===")
        hechos = 0
        for cid, src, dst in items:
            celda = ids.get(cid)
            if celda is None:
                print(f"   {cid}: no existe")
                continue
            if src not in vertices or dst not in vertices:
                print(f"   {cid}: destino inexistente ({src} / {dst})")
                continue
            antes = (celda.get("source"), celda.get("target"))
            if antes == (src, dst):
                print(f"   {cid}: ya estaba bien")
                continue
            if not seco:
                celda.set("source", src)
                celda.set("target", dst)
            et = (celda.get("value") or "")[:42].replace("&nbsp;", " ")
            print(f"   {cid:4s}  {str(antes[0]):6s}->{src:6s}   {str(antes[1]):6s}->{dst:6s}   {et}")
            hechos += 1
            total += 1

        if hechos and not seco:
            tree.write(ruta, encoding="utf-8", xml_declaration=False)
            print(f"   escrito ({hechos} cambios)")
        print()

    print(("SIMULACIÓN: " if seco else "APLICADO: ") + f"{total} conexiones")
    if seco:
        print("Ejecutar con --aplicar para escribir.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
