#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Definición y generación de los siete diagramas del Proyecto Final.

Cada conexión declara anclas de origen/destino y, cuando hace falta,
waypoints explícitos. Al final se validan todas: si un segmento atraviesa
una caja, el script lo informa y falla.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dglib import (Diagrama, render_svg, render_drawio, AZUL, VERDE, GRIS,
                   NARANJA, DIAG)


# ==================================================================
#  1. MER conceptual
# ==================================================================
def mer_conceptual():
    d = Diagrama("mer_conceptual", "MER conceptual — Mercaderías, existencias y ventas", 1140, 790)

    d.nodo("cat", "entidad", 150, 70, 190, 65, "CATEGORIA", ["id  ·  nombre"])
    d.nodo("prov", "entidad", 830, 70, 200, 65, "PROVEEDOR", ["id  ·  nombre  ·  contacto"])

    d.nodo("r1", "rombo", 185, 180, 120, 46, "clasifica")
    d.nodo("r2", "rombo", 870, 180, 120, 46, "abastece")

    d.nodo("prod", "entidad", 430, 300, 230, 140, "PRODUCTO",
           ["id  ·  codigo", "nombre  ·  precio  ·  costo", "stock  ·  stock_minimo", "unidad"])
    d.nodo("ven", "entidad", 850, 300, 200, 110, "VENTA", ["id  ·  numero", "fecha  ·  total"])

    d.nodo("r3", "rombo", 280, 490, 120, 46, "registra")
    d.nodo("r5", "rombo", 560, 490, 110, 46, "referencia")
    d.nodo("r4", "rombo", 900, 490, 110, 46, "contiene")

    d.nodo("mov", "entidad", 240, 620, 240, 120, "MOVIMIENTO_STOCK",
           ["id  ·  tipo  ·  cantidad", "stock_anterior", "stock_nuevo"])
    d.nodo("det", "entidad", 740, 620, 230, 110, "DETALLE_VENTA",
           ["id  ·  cantidad", "precio_unitario", "subtotal"])

    d.conectar("cat", "S", "r1", "N", "", etiqueta_pos=(258, 160))
    d.conectar("r1", "N", "r1", "N")   # placeholder eliminado abajo
    d.edges.pop()

    # CATEGORIA -> clasifica
    d.edges[-1].etiqueta = "1"
    d.conectar("r1", "S", "prod", "NW", "N", via=[(245, 262), (430, 262)])
    d.conectar("prov", "S", "r2", "N", "1", etiqueta_pos=(938, 160))
    d.conectar("r2", "S", "prod", "NE", "N", via=[(930, 262), (660, 262)])
    d.conectar("prod", "SW", "r3", "N", "1", via=[(430, 460), (340, 460)])
    d.conectar("r3", "S", "mov", "N", "N", via=[(340, 580), (360, 580)])
    d.conectar("prod", "S", "r5", "N", "1", via=[(545, 465), (615, 465)])
    d.conectar("r5", "SE", "det", "NW", "N", via=[(670, 580), (740, 580)])
    d.conectar("ven", "S", "r4", "N", "1", etiqueta_pos=(962, 440))
    d.conectar("r4", "S", "det", "N", "N", via=[(955, 580), (855, 580)])

    d.nota(570, 775, "Notación 1 : N. Una categoría clasifica muchos productos; "
                     "un producto registra muchos movimientos.")
    return d


# ==================================================================
#  2. Modelo relacional
# ==================================================================
def modelo_relacional():
    d = Diagrama("modelo_relacional", "Modelo relacional — esquema físico en MariaDB", 1180, 760)

    cats = [("int", "Id", "PK"), ("varchar", "Name", "UK"), ("text", "Description", ""),
            ("bool", "IsDeleted", ""), ("datetime", "CreatedAt", ""), ("datetime", "UpdatedAt", "")]
    sup = [("int", "Id", "PK"), ("varchar", "Name", ""), ("varchar", "ContactName", ""),
           ("varchar", "Phone", ""), ("varchar", "Email", ""), ("varchar", "Address", ""),
           ("bool", "IsDeleted", "")]
    prod = [("int", "Id", "PK"), ("varchar", "Code", "UK"), ("varchar", "Name", ""),
            ("int", "CategoryId", "FK"), ("int", "SupplierId", "FK"), ("decimal", "Price", ""),
            ("decimal", "Cost", ""), ("decimal", "Stock", ""), ("decimal", "MinStock", ""),
            ("varchar", "Unit", ""), ("varchar", "ImagePath", ""), ("bool", "IsDeleted", "")]
    mov = [("int", "Id", "PK"), ("int", "ProductId", "FK"), ("int", "MovementType", ""),
           ("decimal", "Quantity", ""), ("decimal", "PreviousStock", ""), ("decimal", "NewStock", ""),
           ("varchar", "Reference", ""), ("varchar", "UserId", ""), ("text", "Notes", ""),
           ("datetime", "CreatedAt", "")]
    sales = [("int", "Id", "PK"), ("varchar", "SaleNumber", "UK"), ("datetime", "SaleDate", ""),
             ("decimal", "TotalAmount", ""), ("varchar", "UserId", ""), ("varchar", "CustomerName", ""),
             ("text", "Notes", ""), ("varchar", "ExternalReference", "UK"), ("bool", "IsDeleted", "")]
    det = [("int", "Id", "PK"), ("int", "SaleId", "FK"), ("int", "ProductId", "FK"),
           ("decimal", "Quantity", ""), ("decimal", "UnitPrice", ""), ("decimal", "SubTotal", ""),
           ("bool", "IsDeleted", "")]

    W = 224
    d.nodo("categories", "tabla", 30, 60, W, 30 + 6 * 19 + 8, "CATEGORIES", cats)
    d.nodo("suppliers", "tabla", 30, 340, W, 30 + 7 * 19 + 8, "SUPPLIERS", sup)
    d.nodo("products", "tabla", 420, 60, W, 30 + 12 * 19 + 8, "PRODUCTS", prod)
    d.nodo("stockmovements", "tabla", 420, 480, W, 30 + 10 * 19 + 8, "STOCKMOVEMENTS", mov)
    d.nodo("sales", "tabla", 800, 60, W, 30 + 9 * 19 + 8, "SALES", sales)
    d.nodo("saledetails", "tabla", 800, 480, W, 30 + 7 * 19 + 8, "SALEDETAILS", det)

    d.conectar("categories", "E", "products", "W", "1 : N", via=[(345, 192), (345, 192)])
    d.conectar("suppliers", "E", "products", "SW", "0..1 : N", via=[(370, 424), (370, 324)])
    d.conectar("products", "S", "stockmovements", "N", "1 : N")
    d.conectar("sales", "S", "saledetails", "N", "1 : N")
    d.conectar("products", "E", "saledetails", "W", "1 : N", via=[(712, 250), (712, 553)])

    d.nota(590, 745, "PK = clave primaria   ·   FK = clave foránea   ·   UK = valor único   ·   "
                     "eliminación lógica mediante IsDeleted")
    return d


# ==================================================================
#  3. Diagrama de clases
# ==================================================================
def diagrama_clases():
    d = Diagrama("diagrama_clases", "Diagrama de clases \u2014 dominio y servicios", 1300, 880)

    d.nodo("base", "clase", 455, 60, 290, 26 + 16 + 5 * 16 + 5 + 16, "BaseEntity",
           ["# Id : int", "# IsDeleted : bool", "# DeletedAt : DateTime?",
            "# CreatedAt : DateTime", "# UpdatedAt : DateTime?"],
           ["+ SaveChangesAsync()"], estereo="\u00ababstract\u00bb")

    # barra de generalizacion (UML) con anclas libres para cada entidad
    d.nodo("barra", "barra", 20, 244, 1140, 4, "")

    BARRA_Y = 244.0
    # fraccion horizontal de cada entidad sobre la barra
    def fx(x):
        return (x - 20) / 1140.0

    d.nodo("category", "clase", 40, 300, 200, 26 + 3 * 16, "Category",
           ["+ Name : string", "+ Description : string?", "+ Products : ICollection"])
    d.nodo("product", "clase", 290, 300, 240, 26 + 7 * 16, "Product",
           ["+ Code : string", "+ Name : string", "+ CategoryId : int", "+ SupplierId : int?",
            "+ Price / Cost : decimal", "+ Stock / MinStock : decimal", "+ Unit : string"])
    d.nodo("sale", "clase", 580, 300, 230, 26 + 6 * 16, "Sale",
           ["+ SaleNumber : string", "+ SaleDate : DateTime", "+ TotalAmount : decimal",
            "+ UserId : string", "+ ExternalReference : string?", "+ Details : ICollection"])

    d.nodo("supplier", "clase", 40, 580, 200, 26 + 4 * 16, "Supplier",
           ["+ Name : string", "+ ContactName : string?", "+ Phone : string?",
            "+ ICollection<Product>"])
    d.nodo("movement", "clase", 290, 580, 240, 26 + 6 * 16, "StockMovement",
           ["+ ProductId : int", "+ MovementType : enum", "+ Quantity : decimal",
            "+ PreviousStock : decimal", "+ NewStock : decimal", "+ UserId : string"])
    d.nodo("detail", "clase", 580, 580, 230, 26 + 5 * 16, "SaleDetail",
           ["+ SaleId : int", "+ ProductId : int", "+ Quantity : decimal",
            "+ UnitPrice : decimal", "+ SubTotal : decimal"])

    d.nodo("iservice", "clase", 890, 300, 290, 26 + 16 + 5 * 16, "IInventoryService",
           ["+ GetProductsAsync()", "+ SaveProductAsync()", "+ ChangeStockAsync()",
            "+ CreateSaleAsync()", "+ GetDashboardAsync()"], estereo="\u00abinterface\u00bb")
    d.nodo("service", "clase", 890, 500, 290, 26 + 16 + 16 + 5 + 2 * 16, "InventoryService",
           ["- db : ApplicationDbContext"],
           ["# Implementa IInventoryService", "# Transacci\u00f3n Serializable"],
           estereo="\u00abservice\u00bb")
    d.nodo("db", "clase", 890, 700, 290, 26 + 16 + 3 * 16 + 5 + 16, "ApplicationDbContext",
           ["+ DbSet<Product>", "+ DbSet<Sale>", "+ DbSet<StockMovement>"],
           ["# OnModelCreating()"], estereo="\u00abrepository\u00bb")

    # ---- herencia: cada entidad sube por su propio canal a un punto libre de la barra
    d.conectar("category", "N", "barra", (fx(120), 0.0), "", via=[(120, BARRA_Y - 24)],
               color=AZUL, flecha="herencia")
    d.conectar("product", "N", "barra", (fx(400), 0.0), "", via=[(400, BARRA_Y - 24)],
               color=AZUL, flecha="herencia")
    d.conectar("sale", "N", "barra", (fx(680), 0.0), "", via=[(680, BARRA_Y - 24)],
               color=AZUL, flecha="herencia")
    # Supplier y StockMovement entran por la izquierda, bordeando el margen
    d.conectar("supplier", "W", "barra", (fx(30), 0.0), "",
               via=[(26, 620), (26, BARRA_Y - 30)], color=AZUL, flecha="herencia")
    d.conectar("movement", "W", "barra", (fx(250), 0.0), "",
               via=[(262, 620), (262, BARRA_Y - 30)], color=AZUL, flecha="herencia")
    d.conectar("detail", "E", "barra", (fx(880), 0.0), "",
               via=[(838, 620), (838, BARRA_Y - 30)], color=AZUL, flecha="herencia")

    # barra -> BaseEntity
    d.conectar("barra", "N", "base", "S", "", color=AZUL, flecha="herencia")

    # ---- asociaciones de dominio
    d.conectar("category", "E", "product", "W", "1..N", via=[(265, 340), (265, 372)])
    d.conectar("supplier", "E", "product", "SW", "1..N", via=[(262, 620), (262, 410)])
    d.conectar("product", "S", "movement", "N", "1..N")
    d.conectar("sale", "S", "detail", "N", "1..N")
    d.conectar("product", "E", "detail", "NW", "referencia", via=[(555, 372), (555, 580)])

    # ---- dependencias de servicio
    d.conectar("sale", "E", "iservice", "W", "usa")
    d.conectar("iservice", "S", "service", "N", "implementa", dash="6,4", color=AZUL)
    d.conectar("service", "S", "db", "N", "usa", color=AZUL)

    d.nota(650, 858, "Las seis entidades heredan de BaseEntity mediante la barra de generalizaci\u00f3n. "
                     "InventoryService implementa la interfaz y persiste con ApplicationDbContext.")
    return d


# ==================================================================
#  4. Arquitectura de capas
# ==================================================================
def arquitectura():
    d = Diagrama("arquitectura_capas", "Arquitectura en capas — patrón MVC aplicado al módulo",
                 1120, 640)

    d.nodo("nav", "externo", 470, 50, 180, 44, "Navegador")

    capas = [
        ("vista", "VISTA  ·  Presentación", "Blazor Server + MudBlazor",
         ["Páginas .razor: Panel, Productos, Movimientos, Ventas, Reportes, Usuarios"], 120,
         "#EAF2F8", AZUL),
        ("controlador", "CONTROLADOR", "Endpoints HTTP + handlers de componentes",
         ["ApiEndpoints.cs   ·   /auth/login   ·   /api/products   ·   /api/sales"], 215,
         "#E8F5F2", VERDE),
        ("servicio", "SERVICIO  ·  Aplicación", "InventoryService · ReportService · AuthService",
         ["Reglas de negocio, validaciones con FluentValidation y transacciones"], 310,
         "#FDF2E9", NARANJA),
        ("modelo", "MODELO  ·  Dominio", "Entidades + BaseEntity",
         ["Product · Category · Supplier · StockMovement · Sale · SaleDetail"], 405,
         "#FBE9E7", "#E76F51"),
        ("persistencia", "PERSISTENCIA", "ApplicationDbContext (EF Core + Pomelo)",
         ["MariaDB: tablas operativas   ·   MongoDB: usuarios y roles"], 500,
         "#EDEFF2", "#8FA3B0"),
    ]
    for pid, tit, sub, det, y, rell, bord in capas:
        d.nodo(pid, "externo", 140, y, 840, 68, tit, subtitulo=sub, detalle=det,
               relleno=rell, borde=bord)

    d.conectar("nav", "S", "vista", "N", "")
    d.conectar("vista", "S", "controlador", "N", "")
    d.conectar("controlador", "S", "servicio", "N", "")
    d.conectar("servicio", "S", "modelo", "N", "")
    d.conectar("modelo", "S", "persistencia", "N", "")

    d.nota(560, 610, "El flujo desciende de la vista al almacenamiento; "
                     "cada capa solo conoce a la inferior.")
    return d


# ==================================================================
#  5. DFD nivel 0
# ==================================================================
def dfd_nivel0():
    d = Diagrama("dfd_nivel0", "DFD nivel 0 \u2014 Diagrama de contexto", 1000, 700)

    # El proceso queda centrado; cada entidad externa se alinea con un borde,
    # de modo que todos los flujos sean verticales u horizontales puros.
    d.nodo("proc", "proceso", 420, 300, 160, 90, "0", subtitulo="Sistema de Stock")

    d.nodo("admin", "externo", 380, 120, 160, 54, "Administrador")
    d.nodo("empleado", "externo", 380, 560, 160, 54, "Empleado")
    d.nodo("prov", "externo", 70, 318, 170, 54, "Proveedor")
    d.nodo("cliente", "externo", 760, 318, 170, 54, "Cliente")

    # Administrador -> proceso: baja por el canal izquierdo (x=460) y entra por el norte
    d.conectar("admin", "S", "proc", "N", "alta de productos y stock m\u00ednimo",
               via=[(460, 240)], etiqueta_pos=(300, 236))
    # Proceso -> Administrador: sube por el canal derecho (x=620) y entra por el sur
    d.conectar("proc", "NE", "admin", "S", "reportes y alertas",
               via=[(620, 240)], etiqueta_pos=(632, 250))

    # Empleado -> proceso (entra por el sur)
    d.conectar("empleado", "N", "proc", "S", "movimientos de stock",
               via=[(460, 388)], etiqueta_pos=(470, 470))

    # Proveedor -> proceso (horizontal puro)
    d.conectar("prov", "E", "proc", "W", "datos de proveedor", etiqueta_pos=(300, 335))

    # Proceso -> Cliente (horizontal puro)
    d.conectar("proc", "E", "cliente", "W", "venta registrada", etiqueta_pos=(600, 335))

    d.nota(500, 660, "El sistema recibe datos del administrador y del empleado, "
                     "y entrega reportes.")
    return d


# ==================================================================
#  6. DFD nivel 1
# ==================================================================
def dfd_nivel1():
    d = Diagrama("dfd_nivel1", "DFD nivel 1 \u2014 Descomposici\u00f3n de procesos", 1300, 700)

    d.nodo("admin", "externo", 55, 40, 170, 54, "Administrador")
    d.nodo("empleado", "externo", 1120, 40, 170, 54, "Empleado")

    # fila 1 de procesos
    d.nodo("p1", "proceso", 40, 210, 200, 64, "1", subtitulo="Gestionar productos")
    d.nodo("p2", "proceso", 300, 210, 200, 64, "2", subtitulo="Registrar movimientos")
    d.nodo("p3", "proceso", 560, 210, 200, 64, "3", subtitulo="Registrar ventas")
    d.nodo("p5", "proceso", 820, 210, 200, 64, "5", subtitulo="Autenticar usuarios")

    # fila 2: p4 a la izquierda, p6 a la derecha (dejan libres los canales de descenso)
    d.nodo("p4", "proceso", 40, 400, 200, 64, "4", subtitulo="Generar reportes")
    d.nodo("p6", "proceso", 820, 400, 200, 64, "6", subtitulo="Auditar operaciones")

    d.nodo("d1", "almacen", 40, 600, 200, 26, "D1", subtitulo="Productos")
    d.nodo("d2", "almacen", 300, 600, 200, 26, "D2", subtitulo="Movimientos")
    d.nodo("d3", "almacen", 560, 600, 200, 26, "D3", subtitulo="Ventas")
    d.nodo("d4", "almacen", 820, 600, 200, 26, "D4", subtitulo="Auditor\u00eda")

    # externos -> procesos
    d.conectar("admin", "S", "p1", "N", "producto")
    d.conectar("admin", "E", "p5", "N", "credenciales", via=[(230, 190), (920, 190)],
               etiqueta_pos=(560, 182))
    d.conectar("empleado", "W", "p3", "N", "venta", via=[(1120, 150), (660, 150)])
    d.conectar("empleado", "S", "p4", "N", "consulta", via=[(1205, 360), (140, 360)])

    # validacion de sesion (p5 -> p2)
    d.conectar("p5", "W", "p2", "N", "sesi\u00f3n v\u00e1lida", dash="6,4", color=GRIS,
               via=[(790, 242), (790, 178), (400, 178)])

    # procesos -> almacenes
    d.conectar("p1", "W", "d1", "W", "producto", via=[(20, 242), (20, 613)],
               etiqueta_pos=(38, 550))
    d.conectar("p2", "S", "d2", "N", "movimiento")
    d.conectar("p3", "S", "d3", "N", "venta")
    d.conectar("p6", "S", "d4", "N", "registro")
    d.conectar("p4", "E", "d2", "W", "inventario", via=[(270, 432), (270, 613)])

    d.nota(660, 675, "Procesos en rect\u00e1ngulos redondeados; almacenes como bandas abiertas "
                     "(notaci\u00f3n Gane-Sarson). D = almac\u00e9n de datos.")
    return d


# ==================================================================
#  7. Casos de uso
# ==================================================================
def casos_uso():
    d = Diagrama("casos_uso", "Diagrama de casos de uso", 1000, 700)

    d.nodo("admin", "actor", 40, 130, 60, 86, "Administrador")
    d.nodo("empleado", "actor", 40, 470, 60, 86, "Empleado")

    filas = [
        ("c1", "Iniciar sesión", 110, "ambos"),
        ("c2", "Gestionar productos", 175, "admin"),
        ("c3", "Gestionar categorías", 240, "admin"),
        ("c4", "Gestionar proveedores", 305, "admin"),
        ("c5", "Registrar movimientos", 370, "admin"),
        ("c6", "Registrar venta", 435, "ambos"),
        ("c7", "Generar reportes", 500, "ambos"),
        ("c8", "Administrar usuarios", 565, "admin"),
    ]
    for cid, tit, y, _ in filas:
        d.nodo(cid, "caso", 340, y, 240, 44, tit)

    for cid, tit, y, quien in filas:
        cy = y + 22
        d.conectar("admin", "E", cid, "W", "",
                   via=[(250, 173), (250, cy)], color=GRIS, grosor=1.2, dash="5,4")
        if quien == "ambos":
            d.conectar("empleado", "E", cid, "W", "",
                       via=[(170, 513), (170, cy)], color=GRIS, grosor=1.2, dash="5,4")

    d.nota(500, 660, "El Administrador accede a todas las funciones; el Empleado registra "
                     "ventas y consulta reportes.")
    return d


TODOS = [mer_conceptual, modelo_relacional, diagrama_clases,
         arquitectura, dfd_nivel0, dfd_nivel1, casos_uso]


def main():
    problemas = 0
    for construir in TODOS:
        d = construir()
        errores = d.verificar()
        if errores:
            problemas += 1
            print(f"[X] {d.nombre}")
            for e in errores:
                print("      ", e)
        else:
            print(f"[OK] {d.nombre}")
        with open(os.path.join(DIAG, d.nombre + ".drawio"), "w", encoding="utf-8") as f:
            f.write(render_drawio(d))
        with open(os.path.join(DIAG, d.nombre + ".svg"), "w", encoding="utf-8") as f:
            f.write(render_svg(d))
    print()
    if problemas:
        print(f"{problemas} diagrama(s) con cruces. Corregir.")
        return 1
    print("Todos los diagramas sin cruces.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
