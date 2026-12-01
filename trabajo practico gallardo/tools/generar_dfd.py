#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Construye los DFD del Proyecto Final según la notación de la cátedra
(Modelo y Sistemas II — Prof. Osorio).

  dfd_nivel0  · Diagrama de contexto: un proceso y las entidades externas.
  dfd_nivel1  · Toda la funcionalidad: 6 procesos, 4 almacenes.
  dfd_nivel2_proceso3 · Explosión de 3 (Registrar ventas)  → 3.1 … 3.4
  dfd_nivel2_proceso4 · Explosión de 4 (Generar reportes)  → 4.1 … 4.3
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dfd_lib import DFD, guardar, AZUL, VERDE


# ==================================================================
#  NIVEL 0 — Diagrama de contexto
# ==================================================================
def nivel0():
    """
    Cuatro entidades en cruz. Cada una tiene su flujo de ida y su flujo de
    vuelta en carriles separados, de modo que nunca se superponen.
    """
    d = DFD("dfd_nivel0",
            "DFD 0 - Diagrama de contexto",
            "Sistema de Stock y Facturacion - un unico proceso y las entidades externas",
            1160, 700)

    d.proceso("p0", "0", 580, 360, "Sistema de\nStock y\nFacturacion", r=88)

    d.entidad("admin", 470, 70, "Administrador", w=180, h=58)
    d.entidad("emple", 470, 592, "Empleado", w=180, h=58)
    d.entidad("prov", 60, 331, "Proveedor", w=170, h=58)
    d.entidad("clie", 930, 331, "Cliente", w=170, h=58)

    # --- Administrador: ida por x=520, vuelta por x=640
    d.flujo("admin", "S", "p0", "N", "datos de producto y stock minimo",
            via=[(520, 128), (520, 258)])
    d.flujo("p0", "N", "admin", "S", "reportes y listado de stock critico",
            via=[(640, 272), (640, 128)])

    # --- Empleado: ida por x=520, vuelta por x=640
    d.flujo("emple", "N", "p0", "S", "movimientos y ventas registradas",
            via=[(520, 592), (520, 462)])
    d.flujo("p0", "S", "emple", "N", "comprobante de venta",
            via=[(640, 448), (640, 592)])

    # --- Proveedor: horizontal por y=325
    d.flujo("prov", "E", "p0", "W", "datos de proveedor", desp_dst=-18)
    d.flujo("p0", "W", "prov", "E", "pedido de reposicion", desp_src=18)

    # --- Cliente: horizontal por y=325
    d.flujo("p0", "E", "clie", "W", "venta registrada", desp_src=-18)
    d.flujo("clie", "W", "p0", "E", "datos del cliente", desp_dst=18)

    d.nota(580, 672, "Nivel 0: resumen generico del sistema. Un solo proceso y las entidades "
                     "externas que intercambian datos con el.")
    return d


# ==================================================================
#  NIVEL 1 - Nivel superior (toda la funcionalidad)
# ==================================================================
def nivel1():
    d = DFD("dfd_nivel1",
            "DFD 1 - Nivel superior",
            "Modelo con toda la funcionalidad - procesos del 1 al 6 y almacenes D1 a D5",
            1520, 920)

    # ---- entidades externas en los margenes
    d.entidad("admin", 40, 159, "Administrador", w=150, h=58)
    d.entidad("emple", 40, 490, "Empleado", w=150, h=58)
    d.entidad("prov", 1330, 159, "Proveedor", w=150, h=58)
    d.entidad("clie", 1330, 490, "Cliente", w=150, h=58)

    # ---- columna izquierda de procesos
    d.proceso("p1", "1", 390, 188, "Gestionar\nproductos", r=58)
    d.proceso("p2", "2", 390, 338, "Registrar\nmovimientos", r=58)
    d.proceso("p3", "3", 390, 488, "Registrar\nventas", r=58)
    d.proceso("p5", "5", 390, 770, "Autenticar\nusuarios", r=58)

    # ---- columna derecha de procesos
    d.proceso("p4", "4", 1150, 338, "Generar\nreportes", r=58)
    d.proceso("p6", "6", 1150, 620, "Auditar\noperaciones", r=58)

    # ---- almacenes al centro, uno por fila
    d.almacen("d1", "D1", 700, 170, "Productos", w=250)
    d.almacen("d2", "D2", 700, 320, "Movimientos de stock", w=250)
    d.almacen("d3", "D3", 700, 470, "Ventas", w=250)
    d.almacen("d4", "D4", 700, 602, "Auditoria", w=250)
    d.almacen("d5", "D5", 700, 752, "Usuarios y roles", w=250)

    # =============== entidades -> procesos
    d.flujo("admin", "E", "p1", "W", "datos de producto y stock minimo", desp_dst=0)
    d.flujo("admin", "N", "p5", "W", "credenciales de acceso",
            via=[(115, 120), (290, 120), (290, 770), (332, 770)])
    d.flujo("emple", "E", "p3", "W", "venta a registrar",
            via=[(300, 519), (300, 488), (332, 488)])
    d.flujo("emple", "S", "p4", "E", "consulta de reportes",
            via=[(115, 845), (1240, 845), (1240, 396), (1208, 396)])
    d.flujo("prov", "S", "p2", "E", "datos de proveedor",
            via=[(1405, 420), (500, 420), (500, 338), (448, 338)])

    # =============== procesos -> entidades
    d.flujo("p4", "N", "admin", "N", "reportes y alertas de stock critico",
            via=[(1150, 100), (115, 100), (115, 159)])
    d.flujo("p5", "S", "emple", "S", "sesion autorizada",
            via=[(430, 868), (150, 868), (150, 548)])
    d.flujo("p3", "E", "clie", "W", "comprobante de venta",
            via=[(520, 488), (520, 555), (1405, 555), (1405, 519)])

    # =============== procesos -> almacenes (horizontal, sin obstaculos)
    d.flujo("p1", "E", "d1", "W", "producto y precios", desp_dst=0)
    d.flujo("d1", "E", "p4", "W", "existencia y minimos",
            via=[(1030, 188), (1030, 300), (1092, 300)])
    d.flujo("p2", "E", "d2", "W", "movimiento de stock", desp_dst=0)
    d.flujo("d2", "E", "p4", "W", "movimientos del periodo", desp_dst=0)
    d.flujo("p3", "E", "d3", "W", "venta y detalle", desp_dst=0)
    d.flujo("d3", "E", "p4", "SW", "ventas del periodo",
            via=[(1005, 488), (1005, 380)])
    d.flujo("p6", "W", "d4", "E", "registro de accion", desp_dst=0)
    d.flujo("p5", "E", "d5", "W", "validacion de acceso", desp_dst=-12)
    d.flujo("d5", "E", "p5", "E", "usuario y rol habilitado",
            via=[(1290, 770), (1290, 806), (360, 806), (360, 806)])
    d.flujo("p5", "SE", "p6", "S", "operacion autorizada",
            via=[(430, 850), (1150, 850), (1150, 678)])

    d.nota(760, 890, "Nivel 1: todos los procesos del sistema con sus almacenes de datos. "
                     "Cada proceso tiene al menos una entrada y una salida; ningun almacen "
                     "se conecta directamente con una entidad externa.")
    return d


# ==================================================================
#  NIVEL 2 - Explosion del proceso 3 (Registrar ventas)
# ==================================================================
def nivel2_ventas():
    """
    Retícula de 3 columnas y 2 filas, con los almacenes en una banda inferior.
    Los flujos se rutean automáticamente (A*), dejando corredores amplios.
    """
    d = DFD("dfd_nivel2_ventas",
            "DFD 3 - Explosión del proceso 3: Registrar ventas",
            "Nivel 2 - procesos 3.1 a 3.5 - DFD balanceado con el proceso padre",
            1520, 900)

    # ---- entidades externas
    d.entidad("emple", 40, 233, "Empleado", w=160, h=58)
    d.entidad("clie", 1320, 233, "Cliente", w=160, h=58)

    # ---- almacén de productos, arriba
    d.almacen("d1", "D1", 690, 96, "Productos", w=230)

    # ---- fila superior de procesos
    d.proceso("p31", "3.1", 380, 262, "Seleccionar\nproductos", r=58)
    d.proceso("p32", "3.2", 800, 262, "Verificar\nstock", r=58)

    # ---- fila inferior de procesos
    d.proceso("p33", "3.3", 380, 600, "Calcular\ntotal", r=58)
    d.proceso("p34", "3.4", 800, 600, "Confirmar\ny emitir", r=58)
    d.proceso("p35", "3.5", 1160, 600, "Registrar\nauditoría", r=58)

    # ---- banda inferior de almacenes
    d.almacen("d2", "D2", 300, 800, "Movimientos", w=220)
    d.almacen("d3", "D3", 760, 800, "Ventas", w=190)
    d.almacen("d4", "D4", 1080, 800, "Auditoría", w=190)

    # ================= flujos
    # entrada del padre
    d.flujo("emple", "E", "p31", "W", "venta a registrar")
    # secuencia principal
    d.flujo("p31", "E", "p32", "W", "detalle del pedido")
    d.flujo("p32", "SW", "p33", "NE", "existencia confirmada")
    d.avisos = []
    d.flujo("p31", "S", "p33", "N", "precios del pedido", desp_src=18, desp_dst=18)
    d.flujo("p33", "E", "p34", "W", "total calculado")
    # consulta de existencias
    d.flujo("d1", "S", "p32", "N", "existencia actual")
    # faltante: de 3.2 a 3.4 por la derecha
    d.flujo("p32", "SE", "p34", "E", "faltante de stock")
    # grabaciones
    d.flujo("p34", "S", "d3", "N", "venta y detalle")
    d.flujo("p34", "SW", "d2", "E", "stock descontado")
    # confirmación y auditoría
    d.flujo("p34", "E", "p35", "W", "venta confirmada")
    d.flujo("p35", "S", "d4", "N", "registro de acción")
    # salida del padre
    d.flujo("p35", "E", "clie", "E", "comprobante de venta")
    # aviso de error al empleado
    d.flujo("p32", "N", "emple", "N", "aviso de stock insuficiente")

    d.nota(760, 866, "Explosión del proceso 3. Los flujos del padre (venta del empleado y "
                     "comprobante al cliente) entran y salen del conjunto de procesos hijos: "
                     "el DFD está balanceado.")
    return d


# ==================================================================
#  NIVEL 2 - Explosion del proceso 4 (Generar reportes)
# ==================================================================
def nivel2_reportes():
    """
    Los almacenes D1..D3 quedan a la derecha, en columna, y el administrador
    a la izquierda. El proceso 4.3 no necesita atravesarlos.
    """
    d = DFD("dfd_nivel2_reportes",
            "DFD 4 - Explosion del proceso 4: Generar reportes",
            "Nivel 2 - procesos 4.1 a 4.4 - consulta de almacenes y emision del informe",
            1440, 840)

    d.entidad("admin", 40, 400, "Administrador", w=150, h=58)

    d.proceso("p41", "4.1", 330, 159, "Seleccionar\nreporte", r=58)
    d.proceso("p42", "4.2", 330, 460, "Consultar\nalmacenes", r=58)
    d.proceso("p43", "4.3", 700, 460, "Calcular y\nemitir", r=58)
    d.proceso("p44", "4.4", 1060, 460, "Registrar\nconsulta", r=58)

    d.almacen("d1", "D1", 560, 160, "Productos", w=210)
    d.almacen("d2", "D2", 560, 240, "Movimientos", w=210)
    d.almacen("d3", "D3", 560, 320, "Ventas", w=210)
    d.almacen("d4", "D4", 1030, 700, "Auditoria", w=200)

    # entrada del padre
    d.flujo("admin", "E", "p41", "SW", "tipo de reporte y periodo",
            via=[(190, 429), (190, 130), (272, 130)])

    # 4.1 -> 4.2 (baja por el canal x=330)
    d.flujo("p41", "S", "p42", "N", "parametros del reporte")

    # 4.2 consulta los tres almacenes por el canal x=470
    d.flujo("p42", "E", "d3", "W", "ventas del periodo", desp_dst=0)
    d.flujo("d2", "W", "p42", "NW", "movimientos del periodo",
            via=[(480, 263), (480, 360), (400, 360)])
    d.flujo("d1", "W", "p42", "W", "existencia y minimos",
            via=[(430, 183), (430, 460)])

    # 4.2 -> 4.3
    d.flujo("p42", "E", "p43", "W", "datos consolidados", desp_dst=0)

    # 4.3 -> administrador (salida del padre): sube por x=700 hasta y=100 y baja
    d.flujo("p43", "S", "admin", "S", "reporte de inventario o de ventas",
            via=[(700, 700), (700, 790), (110, 790), (110, 458)])

    # 4.3 -> 4.4
    d.flujo("p43", "E", "p44", "W", "reporte emitido", desp_dst=0)
    # 4.4 -> D4
    d.flujo("p44", "S", "d4", "N", "registro de consulta",
            via=[(1105, 620), (1105, 700)])

    d.nota(720, 810, "Explosion del proceso 4. El administrador pide un reporte y recibe el "
                     "informe; el conjunto de procesos hijos cubre esos mismos flujos.")
    return d


TODOS = [nivel0, nivel1, nivel2_ventas, nivel2_reportes]


def main():
    fallos = 0
    for construir in TODOS:
        d = construir()
        err = d.verificar()
        if err:
            fallos += 1
            print(f"[X] {d.nombre}")
            for e in err:
                print("      ", e)
        else:
            print(f"[OK] {d.nombre}")
        for a in d.avisos:
            print("       aviso:", a)
        guardar(d)
    print()
    print("Diagramas con error:", fallos)
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
