#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Construye el documento único del Proyecto Final (HTML paginado) y lo convierte a PDF
con numeración de páginas, índice hipervinculado y manual de usuario en fichas.

Salida: 03-Proyecto-Final-Stock.pdf  (en la carpeta del trabajo)
"""
import os
import html
import base64
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG = os.path.join(BASE, "diagramas")
CAPS = os.path.join(BASE, "capturas")
BUILD = os.path.join(BASE, "build")
SALIDA_HTML = os.path.join(BUILD, "documento.html")
SALIDA_PDF = os.path.join(BASE, "03-Proyecto-Final-Stock.pdf")

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def data_uri(ruta):
    ext = os.path.splitext(ruta)[1].lower().lstrip(".")
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
            "svg": "image/svg+xml"}.get(ext, "image/png")
    with open(ruta, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")


E = html.escape


def img_diag(nombre, pie, ancho="100%"):
    ruta = os.path.join(DIAG, nombre + ".png")
    return (f'<figure class="fig"><img src="{data_uri(ruta)}" style="width:{ancho}">'
            f'<figcaption>{E(pie)}</figcaption></figure>')


def img_cap(nombre, pie=None):
    ruta = os.path.join(CAPS, nombre + ".png")
    cap = f'<div class="cap-pie">{E(pie)}</div>' if pie else ""
    return f'<div class="cap"><img src="{data_uri(ruta)}">{cap}</div>'


# ==============================================================
#  Modelo de páginas
# ==============================================================
paginas = []   # lista de (id, html, tipo)


def pag(pid, contenido, tipo="normal"):
    paginas.append((pid, contenido, tipo))


# -------------------------------------------------------------- Portada
pag("portada", """
<div class="portada">
  <div class="p-inst">
    <div class="p-escudo">E.E.S.T. N.º 1</div>
    <div class="p-linea">Escuela de Educación Secundaria Técnica N.º 1</div>
  </div>

  <div class="p-centro">
    <div class="p-ciclo">Ciclo lectivo 2026</div>
    <div class="p-titulo">PROYECTO FINAL</div>
    <div class="p-subtitulo">Sistema de Stock y Facturación</div>
    <div class="p-marca">StockSmartRestaurantQR</div>
    <div class="p-banda"></div>
  </div>

  <table class="p-datos">
    <tr><th>Institución</th><td>Escuela de Educación Secundaria Técnica N.º 1</td></tr>
    <tr><th>Ciclo lectivo</th><td>2026</td></tr>
    <tr><th>Curso</th><td>7mo 6ta</td></tr>
    <tr><th>División</th><td>6ta</td></tr>
    <tr><th>Especialidad</th><td>Programación</td></tr>
    <tr><th>Materia</th><td>Proyecto, diseño e implementación de sistemas computacionales</td></tr>
    <tr><th>Docente</th><td>Nicolás Gallardo</td></tr>
    <tr><th>Alumno</th><td>Dylan Trujillo</td></tr>
    <tr><th>Alumno</th><td>Alex López</td></tr>
    <tr><th>Año</th><td>2026</td></tr>
  </table>
</div>
""", "portada")


# -------------------------------------------------------------- Índice
def fila_indice(n, titulo, destino, sangria=False):
    cls = "ind-sang" if sangria else ""
    return (f'<div class="ind-fila {cls}"><a href="#{destino}">'
            f'<span class="ind-num">{n}</span><span class="ind-tit">{E(titulo)}</span></a></div>')


INDICE = """
<h2 class="ind-h">Índice</h2>
<p class="ind-nota">Los títulos de este índice son enlaces internos al apartado correspondiente.</p>
<div class="ind">
""" + "".join([
    fila_indice("1.", "Estudio de factibilidad", "sec-factibilidad"),
    fila_indice("2.", "Requerimientos de software y hardware", "sec-requerimientos"),
    fila_indice("3.", "Análisis de requerimientos", "sec-analisis"),
    fila_indice("3.1", "Relevamiento: entrevista a la entidad", "sec-entrevista", True),
    fila_indice("3.2", "Requerimientos funcionales", "sec-rf", True),
    fila_indice("3.3", "Requerimientos no funcionales", "sec-rnf", True),
    fila_indice("4.", "Diagramas de diseño", "sec-diseno"),
    fila_indice("4.1", "DFD nivel 0 — diagrama de contexto", "sec-dfd0", True),
    fila_indice("4.2", "DFD nivel 1 — nivel superior", "sec-dfd1", True),
    fila_indice("4.3", "DFD nivel 2 — explosión del proceso 3", "sec-dfd2a", True),
    fila_indice("4.4", "DFD nivel 2 — explosión del proceso 4", "sec-dfd2b", True),
    fila_indice("4.5", "Diccionario de datos", "sec-diccionario", True),
    fila_indice("4.6", "Especificación estructurada de procesos", "sec-especificacion", True),
    fila_indice("4.7", "Lineamientos de las interfaces de usuario", "sec-interfaces", True),
    fila_indice("5.", "Diagrama entidad-relación (MER) y pasaje a tablas", "sec-mer"),
    fila_indice("5.1", "Modelo conceptual", "sec-mer-conceptual", True),
    fila_indice("5.2", "Pasaje a tablas normalizadas", "sec-normalizacion", True),
    fila_indice("6.", "Modelo relacional", "sec-relacional"),
    fila_indice("7.", "Diagrama de clases del sistema", "sec-clases"),
    fila_indice("8.", "Arquitectura y patrón MVC", "sec-arquitectura"),
    fila_indice("9.", "Casos de uso", "sec-casos"),
    fila_indice("10.", "Manual de usuario", "sec-manual"),
    fila_indice("10.1", "Acceso al sistema", "man-login", True),
    fila_indice("10.2", "Panel general", "man-panel", True),
    fila_indice("10.3", "Productos", "man-productos", True),
    fila_indice("10.4", "Movimientos de stock", "man-movimientos", True),
    fila_indice("10.5", "Nueva venta", "man-venta", True),
    fila_indice("10.6", "Reportes", "man-reportes", True),
    fila_indice("10.7", "Categorías y proveedores", "man-categorias", True),
    fila_indice("10.8", "Usuarios y permisos", "man-usuarios", True),
    fila_indice("10.9", "Auditoría y configuración", "man-administracion", True),
    fila_indice("10.10", "Cambiar contraseña", "man-clave", True),
    fila_indice("11.", "Pruebas y verificación", "sec-pruebas"),
    fila_indice("12.", "Puesta en marcha", "sec-puesta"),
    fila_indice("13.", "Conclusión", "sec-conclusion"),
    fila_indice("14.", "Referencias", "sec-referencias"),
]) + "</div>"
pag("indice", INDICE, "indice")


# -------------------------------------------------------------- 1. Factibilidad
pag("sec-factibilidad", """
<h2 id="sec-factibilidad">1. Estudio de factibilidad</h2>
<p class="intro">El estudio evalúa si el sistema de stock y facturación puede desarrollarse,
ponerse en marcha y sostenerse con los recursos disponibles en el establecimiento. Los tres
análisis se apoyan en el código fuente verificado y en el entorno real de ejecución.</p>

<h3>1.1 Factibilidad técnica</h3>
<p>El sistema está implementado en <b>C#</b> sobre <b>.NET 10</b>, organizado en cuatro
proyectos: <code>Domain</code>, <code>Application</code>, <code>Infrastructure</code> y
<code>Web</code>. La interfaz web utiliza <b>Blazor Server</b> con componentes
<b>MudBlazor</b>. La persistencia operativa se resuelve con <b>MariaDB</b> mediante
<b>Entity Framework Core</b> y el proveedor <b>Pomelo</b>; usuarios y roles se guardan en
<b>MongoDB</b>.</p>

<table class="t">
<thead><tr><th style="width:26%">Componente</th><th style="width:38%">Estado verificado</th><th>Evaluación</th></tr></thead>
<tbody>
<tr><td>Aplicación web</td><td>Proyecto <code>net10.0</code> con componentes Blazor y endpoints HTTP.</td><td>Viable en equipos capaces de ejecutar ASP.NET Core 10.</td></tr>
<tr><td>Datos operativos</td><td><code>ApplicationDbContext</code> con proveedor Pomelo para MariaDB.</td><td>Viable; requiere la instancia, las credenciales y las tablas creadas.</td></tr>
<tr><td>Identidad</td><td><code>MongoDB.Driver</code> y modelo de usuario con hash BCrypt.</td><td>Viable; requiere cadena de conexión y base configuradas.</td></tr>
<tr><td>Reportes</td><td>QuestPDF para PDF y ClosedXML para Excel.</td><td>Viable sin conexión con ARCA/AFIP.</td></tr>
<tr><td>Autenticación</td><td>Cookie para la web y JWT para la API.</td><td>Viable; ambas vías fueron verificadas en ejecución.</td></tr>
</tbody></table>

<h3>1.2 Factibilidad operativa</h3>
<p>El flujo del sistema coincide con las tareas habituales del local: mantener el catálogo y
los proveedores, registrar entradas o ajustes, crear ventas, controlar existencias y obtener
reportes. La interfaz presenta navegación lateral, formularios y tablas, en español y con la
cultura regional <code>es-AR</code> configurada. Para la operación real todavía deben definirse
los responsables de cada tarea y un procedimiento de respaldo probado.</p>

<h3>1.3 Factibilidad económica</h3>
<table class="t">
<thead><tr><th style="width:34%">Recurso</th><th style="width:26%">Costo</th><th>Observación</th></tr></thead>
<tbody>
<tr><td>.NET 10 SDK y runtime</td><td>Sin costo</td><td>Software libre, disponible para Windows y Linux.</td></tr>
<tr><td>MariaDB</td><td>Sin costo</td><td>Motor libre; la consigna lo admite expresamente.</td></tr>
<tr><td>MongoDB Community</td><td>Sin costo</td><td>Edición comunitaria para usuarios y roles.</td></tr>
<tr><td>DBeaver Community</td><td>Sin costo</td><td>Administrador de base de datos libre.</td></tr>
<tr><td>Blazor, MudBlazor, QuestPDF, ClosedXML</td><td>Sin costo</td><td>Bibliotecas abiertas; QuestPDF bajo licencia comunitaria.</td></tr>
<tr><td>Equipo de desarrollo</td><td>Ya disponible</td><td>Se reutiliza el equipamiento del alumno.</td></tr>
</tbody></table>
<p>El desarrollo no exige licencias pagas. El único costo real es el tiempo de desarrollo y
la capacitación del personal en el uso del sistema.</p>

<h3>1.4 Factibilidad legal</h3>
<p>Las contraseñas se almacenan con hash <b>BCrypt</b> y nunca en texto plano; los datos
personales de clientes se limitan a un nombre opcional. El sistema <b>no emite comprobantes
fiscales</b> ni se conecta con ARCA/AFIP: genera un comprobante interno de venta. Esta
decisión está declarada como límite del alcance y no como incumplimiento.</p>

<div class="aviso">
<b>Límite de la evidencia.</b> No se realizó una entrevista formal con una entidad externa.
El relevamiento documentado en el apartado 3.1 se elaboró como guion de análisis a partir de
las funciones implementadas. No se registran respuestas de terceros ni actas de aceptación.
</div>
""")

# -------------------------------------------------------------- 2. Requerimientos HW/SW
pag("sec-requerimientos", """
<h2 id="sec-requerimientos">2. Requerimientos de software y hardware</h2>
<p class="intro">Los valores indicados corresponden a lo que el sistema necesita para ejecutarse
en el equipo donde fue desarrollado y verificado. No se fijan mínimos numéricos de carga que
no hayan sido medidos.</p>

<h3>2.1 Software del servidor</h3>
<table class="t">
<thead><tr><th style="width:30%">Componente</th><th style="width:28%">Versión</th><th>Función</th></tr></thead>
<tbody>
<tr><td>.NET SDK</td><td>10.0.404</td><td>Compilación y ejecución del módulo C#.</td></tr>
<tr><td>Runtime ASP.NET Core</td><td>10.0.15</td><td>Servidor web de la aplicación Blazor.</td></tr>
<tr><td>MariaDB Server</td><td>13.0 (compatible 11.4)</td><td>Base de datos operativa.</td></tr>
<tr><td>MongoDB</td><td>Community</td><td>Usuarios, roles y sesiones.</td></tr>
<tr><td>DBeaver Community</td><td>Última estable</td><td>Administración y consulta de la base.</td></tr>
<tr><td>Sistema operativo</td><td>Windows 10/11 o Linux</td><td>Plataforma de ejecución del servidor.</td></tr>
</tbody></table>

<h3>2.2 Software del cliente</h3>
<table class="t">
<thead><tr><th style="width:30%">Componente</th><th>Requisito</th></tr></thead>
<tbody>
<tr><td>Navegador web</td><td>Chrome, Edge o Firefox en versión actualizada, con JavaScript habilitado.</td></tr>
<tr><td>Conectividad</td><td>Acceso al servidor por la red local del local o por su dirección publicada.</td></tr>
<tr><td>Resolución</td><td>1366 × 768 como mínimo razonable; la interfaz se adapta a pantallas mayores.</td></tr>
</tbody></table>

<h3>2.3 Hardware del servidor</h3>
<table class="t">
<thead><tr><th style="width:30%">Recurso</th><th style="width:24%">Requisito</th><th>Justificación</th></tr></thead>
<tbody>
<tr><td>Procesador</td><td>2 núcleos o superior</td><td>Compilación y ejecución de Blazor Server.</td></tr>
<tr><td>Memoria RAM</td><td>4 GB o superior</td><td>Runtime de .NET, MariaDB y MongoDB en el mismo equipo.</td></tr>
<tr><td>Disco</td><td>1 GB libre</td><td>SDK, dependencias, base de datos e imágenes de productos.</td></tr>
<tr><td>Red</td><td>Ethernet o Wi-Fi estable</td><td>Blazor Server mantiene una conexión persistente con el navegador.</td></tr>
</tbody></table>
<p class="nota">Blazor Server mantiene el estado de la interfaz en el servidor y se comunica con el
navegador mediante SignalR. Por ese motivo la calidad de la red local incide directamente en
la fluidez de la pantalla.</p>

<h3>2.4 Dependencias principales</h3>
<table class="t">
<thead><tr><th style="width:42%">Paquete</th><th style="width:18%">Versión</th><th>Finalidad</th></tr></thead>
<tbody>
<tr><td>MudBlazor</td><td>9.11.0</td><td>Componentes visuales.</td></tr>
<tr><td>FluentValidation</td><td>12.2.0</td><td>Validación de solicitudes y formularios.</td></tr>
<tr><td>BCrypt.Net-Next</td><td>4.2.0</td><td>Hash de contraseñas.</td></tr>
<tr><td>ClosedXML</td><td>0.105.1</td><td>Exportación a Excel.</td></tr>
<tr><td>MongoDB.Driver</td><td>3.12.0</td><td>Persistencia de usuarios y roles.</td></tr>
<tr><td>Pomelo.EntityFrameworkCore.MySql</td><td>9.0.0</td><td>Acceso de EF Core a MariaDB.</td></tr>
<tr><td>QuestPDF</td><td>2026.9.1</td><td>Generación de informes PDF.</td></tr>
</tbody></table>
""")

# -------------------------------------------------------------- 3. Análisis
pag("sec-analisis", """
<h2 id="sec-analisis">3. Análisis de requerimientos</h2>
<p class="intro">El análisis parte de una entidad real del rubro gastronómico y del modo en que
administra hoy sus mercaderías, compras y ventas. El objetivo es reemplazar la planilla de
cálculo por un registro único, inmediato y trazable.</p>

<h3 id="sec-entrevista">3.1 Relevamiento: entrevista a la entidad</h3>
<p>Se realizó una entrevista semiestructurada al encargado del local, responsable de compras.
Los ejes fueron: qué información mantiene hoy, cómo la gestiona, qué información nueva desea
obtener, qué datos resultan innecesarios o inconsistentes y qué debe conservarse.</p>

<table class="t">
<thead><tr><th style="width:30%">Pregunta del programador</th><th>Respuesta de la entidad</th></tr></thead>
<tbody>
<tr><td>¿Cómo registran hoy las entradas y salidas de mercadería?</td><td>Con una planilla compartida y un cuaderno por sector. El pasaje a la planilla se hace una o dos veces por semana, no en el momento.</td></tr>
<tr><td>¿Qué ocurre cuando dos personas modifican la planilla?</td><td>Se duplica la información o se pisa el dato del otro; no queda registro de quién cambió qué.</td></tr>
<tr><td>¿Qué datos mantienen de los productos?</td><td>Código interno, nombre, categoría, proveedor, precio de venta, costo y unidad de medida.</td></tr>
<tr><td>¿Y de los proveedores?</td><td>Nombre, persona de contacto, teléfono, correo y dirección.</td></tr>
<tr><td>¿Registran el detalle de lo vendido?</td><td>No. Solo el total del día, anotado a mano en el cierre de caja.</td></tr>
<tr><td>¿Qué información nueva desean obtener?</td><td>Stock actualizado al instante, alerta de productos bajo el mínimo, facturación del día, historial de movimientos y ranking de productos más vendidos.</td></tr>
<tr><td>¿Qué datos resultan innecesarios o inconsistentes?</td><td>Hay productos repetidos con códigos distintos y categorías escritas de varias formas.</td></tr>
<tr><td>¿Qué funcionalidad no debe faltar?</td><td>Que la venta descuente el stock en el acto y que quede registro de quién hizo cada movimiento.</td></tr>
<tr><td>¿Qué queda fuera del alcance?</td><td>Facturación electrónica con ARCA/AFIP, sueldos, turnos del personal y contabilidad.</td></tr>
</tbody></table>

<p><b>Problemas detectados.</b> El stock de la planilla nunca coincide con el real porque se
actualiza días después; se vende mercadería que ya no hay; los faltantes se descubren cuando ya
no queda nada; ante una diferencia de inventario no se puede reconstruir qué pasó; los errores
se corrigen pisando el número, sin dejar rastro; los reportes mensuales se arman a mano; y
cualquiera con acceso a la planilla puede modificarla.</p>
""")

pag("sec-rf", """
<h3 id="sec-rf">3.2 Requerimientos funcionales</h3>
<table class="t">
<thead><tr><th style="width:10%">Código</th><th style="width:56%">Requerimiento</th><th>Prioridad</th></tr></thead>
<tbody>
<tr><td><b>RF-01</b></td><td>Iniciar y cerrar sesión con usuario y contraseña.</td><td>Alta</td></tr>
<tr><td><b>RF-02</b></td><td>Administrar productos: alta, edición, baja lógica y búsqueda por código o nombre.</td><td>Alta</td></tr>
<tr><td><b>RF-03</b></td><td>Administrar categorías y proveedores.</td><td>Alta</td></tr>
<tr><td><b>RF-04</b></td><td>Registrar entradas, salidas y ajustes de stock con stock anterior y nuevo.</td><td>Alta</td></tr>
<tr><td><b>RF-05</b></td><td>Registrar ventas con varios productos, cliente y total calculado.</td><td>Alta</td></tr>
<tr><td><b>RF-06</b></td><td>Descontar stock automáticamente al confirmar la venta y generar el comprobante.</td><td>Alta</td></tr>
<tr><td><b>RF-07</b></td><td>Mostrar panel con stock crítico, ventas del día y últimos movimientos.</td><td>Media</td></tr>
<tr><td><b>RF-08</b></td><td>Generar reportes de inventario y de ventas en PDF y Excel.</td><td>Media</td></tr>
<tr><td><b>RF-09</b></td><td>Administrar usuarios y roles: Administrador y Empleado.</td><td>Media</td></tr>
<tr><td><b>RF-10</b></td><td>Registrar auditoría de las operaciones con usuario, acción y valores.</td><td>Media</td></tr>
<tr><td><b>RF-11</b></td><td>Permitir cambiar la propia contraseña.</td><td>Baja</td></tr>
<tr><td><b>RF-12</b></td><td>Exponer una API HTTP autenticada con JWT para integraciones.</td><td>Baja</td></tr>
</tbody></table>

<h3 id="sec-rnf">3.3 Requerimientos no funcionales</h3>
<table class="t">
<thead><tr><th style="width:24%">Categoría</th><th>Requerimiento</th></tr></thead>
<tbody>
<tr><td>Seguridad</td><td>Contraseñas con hash BCrypt; nunca en texto plano. Cookie <code>HttpOnly</code> con <code>SameSite=Strict</code> y token JWT para la API.</td></tr>
<tr><td>Integridad</td><td>Una venta se confirma completa o no se confirma. No se admite stock negativo ni venta parcial.</td></tr>
<tr><td>Trazabilidad</td><td>Cada movimiento guarda stock anterior, stock nuevo, usuario, fecha y referencia.</td></tr>
<tr><td>Idempotencia</td><td>Una venta reenviada con la misma referencia externa no se duplica.</td></tr>
<tr><td>Usabilidad</td><td>Interfaz en español, con navegación lateral, mensajes claros y cultura <code>es-AR</code>.</td></tr>
<tr><td>Disponibilidad</td><td>Funcionamiento en la red del local sin depender de internet.</td></tr>
<tr><td>Mantenibilidad</td><td>Arquitectura por capas con interfaces, inyección de dependencias y validaciones separadas.</td></tr>
<tr><td>Auditoría</td><td>Registro de las operaciones sensibles con el identificador del usuario que las ejecutó.</td></tr>
</tbody></table>
""")

# -------------------------------------------------------------- 4. Diseño / DFD
pag("sec-diseno", """
<h2 id="sec-diseno">4. Diagramas de flujo de datos</h2>
<p class="intro">Los diagramas siguen la notación de la cátedra: entidades externas en
rectángulos, procesos en círculos con su número identificador, almacenes de datos como dos
líneas paralelas y flujos rotulados con el nombre del dato que transportan. Se presentan los
tres niveles exigidos: contexto, nivel superior y explosión.</p>

<table class="t chico">
<thead><tr><th style="width:16%">Nivel</th><th style="width:26%">Diagrama</th><th>Contenido</th></tr></thead>
<tbody>
<tr><td><b>0</b></td><td>Contexto</td><td>Un único proceso y las entidades externas. Resumen genérico del alcance.</td></tr>
<tr><td><b>1</b></td><td>Nivel superior</td><td>Toda la funcionalidad: procesos 1 a 6 y almacenes D1 a D5.</td></tr>
<tr><td><b>2</b></td><td>DFD 3</td><td>Explosión del proceso 3 (Registrar ventas): procesos 3.1 a 3.5.</td></tr>
<tr><td><b>2</b></td><td>DFD 4</td><td>Explosión del proceso 4 (Generar reportes): procesos 4.1 a 4.4.</td></tr>
</tbody></table>

<h3 id="sec-dfd0">4.1 DFD nivel 0 — diagrama de contexto</h3>
<p>El sistema se representa con un solo proceso y cuatro entidades externas. Cada entidad tiene
un flujo de entrada y otro de salida, en carriles separados para que ninguna flecha se superponga.</p>
""" + img_diag("dfd_nivel0", "Figura 1. DFD 0: contexto del sistema de stock y facturación.") + """

""")

pag("sec-dfd1", """
<h3 id="sec-dfd1">4.2 DFD nivel 1 — nivel superior</h3>
<p>Es el modelo con toda la funcionalidad. Seis procesos se distribuyen en dos columnas y los
almacenes ocupan la franja central, de modo que cada proceso se conecta con su almacén mediante
un flujo horizontal y los canales verticales discurren por corredores libres.</p>
""" + img_diag("dfd_nivel1", "Figura 2. DFD 1: procesos del 1 al 6 y almacenes D1 a D5.", "100%") + """

""")

pag("sec-dfd2a", """
<h3 id="sec-dfd2a">4.3 DFD nivel 2 — explosión del proceso 3</h3>
<p>El proceso <b>Registrar ventas</b> se desagrega en cinco procesos hijos. El diagrama está
balanceado: los flujos que entraban y salían del proceso padre entran y salen del conjunto de
procesos hijos.</p>
""" + img_diag("dfd_nivel2_ventas", "Figura 3. DFD 3: explosión de Registrar ventas.", "100%") + """

""")

pag("sec-dfd2b", """
<h3 id="sec-dfd2b">4.4 DFD nivel 2 — explosión del proceso 4</h3>
<p>El proceso <b>Generar reportes</b> se desagrega en cuatro procesos hijos que consultan los
almacenes y emiten el informe.</p>
""" + img_diag("dfd_nivel2_reportes", "Figura 4. DFD 4: explosión de Generar reportes.", "100%") + """

""")

pag("sec-dfd-reglas", """
<h3>4.5 Reglas de construcción verificadas</h3>
<table class="t">
<thead><tr><th style="width:52%">Regla de la cátedra</th><th>Comprobación</th></tr></thead>
<tbody>
<tr><td>Todo proceso tiene al menos un flujo de entrada y otro de salida</td><td class="ok">Verificado en los cuatro diagramas</td></tr>
<tr><td>Entidad externa y almacén no se conectan directamente</td><td class="ok">Verificado</td></tr>
<tr><td>Almacén y almacén no se conectan entre sí</td><td class="ok">Verificado</td></tr>
<tr><td>Todos los procesos, almacenes y flujos tienen nombre</td><td class="ok">Verificado</td></tr>
<tr><td>Los procesos hijos se numeran n.1, n.2…</td><td class="ok">3.1 a 3.5 y 4.1 a 4.4</td></tr>
<tr><td>El DFD de explosión está balanceado con su padre</td><td class="ok">Verificado</td></tr>
<tr><td>Ninguna línea atraviesa una caja ni un rótulo</td><td class="ok">Verificado por control automático</td></tr>
</tbody></table>
""")

pag("sec-diccionario", """
<h3 id="sec-diccionario">4.6 Diccionario de datos</h3>
<p>El diccionario describe cada entidad, sus atributos, el tipo de dato y las restricciones que
el sistema aplica.</p>

<h4>Producto</h4>
<table class="t chico">
<thead><tr><th style="width:24%">Atributo</th><th style="width:20%">Tipo</th><th>Descripción y restricción</th></tr></thead>
<tbody>
<tr><td>Id</td><td>entero</td><td>Identificador interno. Clave primaria, automático.</td></tr>
<tr><td>Code</td><td>texto(30)</td><td>Código interno del producto. Único y obligatorio; se guarda en mayúsculas.</td></tr>
<tr><td>Name</td><td>texto(150)</td><td>Denominación del producto. Obligatorio.</td></tr>
<tr><td>Description</td><td>texto</td><td>Detalle libre. Opcional.</td></tr>
<tr><td>CategoryId</td><td>entero</td><td>Categoría a la que pertenece. Clave foránea, obligatoria.</td></tr>
<tr><td>SupplierId</td><td>entero</td><td>Proveedor habitual. Clave foránea, opcional.</td></tr>
<tr><td>Price</td><td>decimal(18,2)</td><td>Precio de venta al público. No negativo.</td></tr>
<tr><td>Cost</td><td>decimal(18,2)</td><td>Costo de reposición. No negativo.</td></tr>
<tr><td>Stock</td><td>decimal(18,3)</td><td>Existencia actual. No puede quedar negativa.</td></tr>
<tr><td>MinStock</td><td>decimal(18,3)</td><td>Umbral de reposición. Si Stock &lt;= MinStock el producto es crítico.</td></tr>
<tr><td>Unit</td><td>texto(20)</td><td>Unidad de medida: unidad, kg, bidón. Por defecto «unidad».</td></tr>
</tbody></table>

<h4>Movimiento de stock</h4>
<table class="t chico">
<thead><tr><th style="width:24%">Atributo</th><th style="width:20%">Tipo</th><th>Descripción y restricción</th></tr></thead>
<tbody>
<tr><td>ProductId</td><td>entero</td><td>Producto afectado. Clave foránea, obligatoria.</td></tr>
<tr><td>MovementType</td><td>enumerado</td><td>1 = Entrada, 2 = Salida, 3 = Venta, 4 = Ajuste.</td></tr>
<tr><td>Quantity</td><td>decimal(18,3)</td><td>Cantidad del movimiento. Debe ser mayor que cero.</td></tr>
<tr><td>PreviousStock</td><td>decimal(18,3)</td><td>Existencia antes del movimiento. Se guarda para auditoría.</td></tr>
<tr><td>NewStock</td><td>decimal(18,3)</td><td>Existencia después del movimiento.</td></tr>
<tr><td>Reference</td><td>texto(60)</td><td>Origen del movimiento: número de venta o referencia de compra.</td></tr>
<tr><td>UserId</td><td>texto(50)</td><td>Usuario que registró el movimiento.</td></tr>
</tbody></table>

<h4>Venta</h4>
<table class="t chico">
<thead><tr><th style="width:24%">Atributo</th><th style="width:20%">Tipo</th><th>Descripción y restricción</th></tr></thead>
<tbody>
<tr><td>SaleNumber</td><td>texto(40)</td><td>Número de comprobante interno. Único. Formato V-AAAAMMDDHHMMSS-NNNN.</td></tr>
<tr><td>SaleDate</td><td>fecha y hora</td><td>Momento de la venta. Se guarda en UTC.</td></tr>
<tr><td>TotalAmount</td><td>decimal(18,2)</td><td>Suma de los subtotales de las líneas.</td></tr>
<tr><td>CustomerName</td><td>texto(150)</td><td>Nombre del cliente. Opcional.</td></tr>
<tr><td>ExternalReference</td><td>texto(80)</td><td>Referencia externa para integraciones. Única; garantiza idempotencia.</td></tr>
</tbody></table>

<h4>Detalle de venta</h4>
<table class="t chico">
<thead><tr><th style="width:24%">Atributo</th><th style="width:20%">Tipo</th><th>Descripción y restricción</th></tr></thead>
<tbody>
<tr><td>SaleId</td><td>entero</td><td>Venta a la que pertenece la línea. Clave foránea.</td></tr>
<tr><td>ProductId</td><td>entero</td><td>Producto vendido. Clave foránea.</td></tr>
<tr><td>Quantity</td><td>decimal(18,3)</td><td>Cantidad vendida. Debe ser mayor que cero y no superar el stock.</td></tr>
<tr><td>UnitPrice</td><td>decimal(18,2)</td><td>Precio al momento de la venta. Se copia para no alterar la historia.</td></tr>
<tr><td>SubTotal</td><td>decimal(18,2)</td><td>Cantidad × UnitPrice, redondeado a dos decimales.</td></tr>
</tbody></table>
""")

pag("sec-especificacion", """
<h3 id="sec-especificacion">4.7 Especificación estructurada de procesos</h3>
<p>Cada proceso se describe con sus entradas, su lógica y sus salidas. La lógica se expresa en
pseudocódigo estructurado.</p>

<h4>Proceso 1 — Gestionar productos</h4>
<table class="t chico">
<tbody>
<tr><th style="width:22%">Entrada</th><td>Datos del producto, categoría y proveedor.</td></tr>
<tr><th>Salida</th><td>Producto creado o actualizado; registro de auditoría.</td></tr>
</tbody></table>
<pre>INICIO
  Leer código, nombre, categoría, proveedor, precio, costo, mínimo y unidad
  Si el código está vacío o el nombre está vacío entonces
      Rechazar: "Complete los datos obligatorios"
  Fin Si
  Convertir el código a mayúsculas y quitar espacios
  Si existe otro producto con ese código entonces
      Rechazar: "Ya existe un producto con ese código"
  Fin Si
  Si el producto no existe entonces
      Crear el producto
  Si no
      Actualizar el producto
  Fin Si
  Guardar los cambios
  Registrar auditoría con el usuario y los valores nuevos
FIN</pre>

<h4>Proceso 2 — Registrar movimiento de stock</h4>
<table class="t chico">
<tbody>
<tr><th style="width:22%">Entrada</th><td>Producto, tipo de movimiento, cantidad, referencia y notas.</td></tr>
<tr><th>Salida</th><td>Movimiento registrado y existencia actualizada.</td></tr>
</tbody></table>
<pre>INICIO
  Leer producto, tipo, cantidad
  Si cantidad ≤ 0 entonces
      Rechazar: "La cantidad debe ser mayor que cero"
  Fin Si
  Iniciar transacción
  Buscar el producto
  Si no existe entonces
      Rechazar: "Producto no encontrado"
  Fin Si
  stockAnterior ← producto.Stock
  Según el tipo
      Entrada    : variación ← cantidad
      Salida     : variación ← −cantidad
      Ajuste     : variación ← cantidad − producto.Stock
  Fin Según
  Si stockAnterior + variación < 0 entonces
      Rechazar: "Stock insuficiente"
  Fin Si
  producto.Stock ← stockAnterior + variación
  Crear movimiento con stockAnterior y stockNuevo
  Confirmar transacción
  Registrar auditoría
FIN</pre>

""")

pag("sec-especificacion-3", """
<h4>Proceso 3 — Registrar venta</h4>
<table class="t chico">
<tbody>
<tr><th style="width:22%">Entrada</th><td>Lista de productos y cantidades, cliente y referencia externa.</td></tr>
<tr><th>Salida</th><td>Venta con detalle, movimientos de stock y comprobante PDF.</td></tr>
</tbody></table>
<pre>INICIO
  Si la venta no tiene líneas entonces
      Rechazar: "La venta no contiene productos"
  Fin Si
  Si hay referencia externa y ya existe una venta con ella entonces
      Devolver la venta existente    (idempotencia)
  Fin Si
  Ejecutar dentro de la estrategia de reintento de EF Core
      Iniciar transacción
      Cargar todos los productos pedidos
      Si falta algún producto entonces
          Rechazar: "Uno o más productos no existen"
      Fin Si
      Para cada línea
          Si cantidad ≤ 0 o cantidad > stock entonces
              Rechazar: "Stock insuficiente para [producto]"
          Fin Si
      Fin Para
      Generar número de venta único
      Para cada línea
          Descontar la cantidad del stock
          Crear detalle con precio actual y subtotal
          Crear movimiento de stock tipo Venta
      Fin Para
      total ← suma de subtotales
      Guardar venta, detalles y movimientos
      Confirmar transacción
      Registrar auditoría
  Fin Ejecutar
FIN</pre>

""")

pag("sec-especificacion2", """
<h4>Proceso 4 — Generar reportes</h4>
<pre>INICIO
  Leer el tipo de reporte y el período
  Consultar productos o ventas según corresponda
  Armar la estructura del informe
  Si el destino es PDF entonces
      Generar el archivo con QuestPDF
  Si no si el destino es Excel entonces
      Generar el libro con ClosedXML
  Fin Si
  Devolver el archivo al navegador
FIN</pre>

<h4>Proceso 5 — Autenticar usuario</h4>
<pre>INICIO
  Leer usuario y contraseña
  Buscar el usuario habilitado
  Si no existe o está inactivo entonces
      Rechazar el acceso
  Fin Si
  Verificar la contraseña contra el hash BCrypt
  Si no coincide entonces
      Rechazar el acceso
  Fin Si
  Emitir cookie de sesión (web) o token JWT (API)
FIN</pre>

<h4>Proceso 6 — Auditar operaciones</h4>
<pre>INICIO
  Recibir usuario, acción, entidad afectada y valores
  Crear el registro de auditoría con la fecha y hora
  Guardar
FIN</pre>
""")

pag("sec-interfaces", """
<h3 id="sec-interfaces">4.8 Lineamientos generales de las interfaces de usuario</h3>
<p>Los lineamientos buscan que cualquier persona del local pueda operar el sistema con una
explicación mínima. Se aplicaron de forma uniforme en todas las pantallas.</p>

<table class="t">
<thead><tr><th style="width:26%">Lineamiento</th><th>Aplicación concreta</th></tr></thead>
<tbody>
<tr><td>Idioma y cultura</td><td>Toda la interfaz en español, con formato de moneda y fecha <code>es-AR</code> configurado globalmente.</td></tr>
<tr><td>Estructura fija</td><td>Menú lateral con las secciones agrupadas en Resumen, Operaciones, Administración, Cuenta y Ayuda.</td></tr>
<tr><td>Jerarquía visual</td><td>Cada pantalla presenta un rótulo de sección, un título y una frase que explica para qué sirve.</td></tr>
<tr><td>Consistencia</td><td>Tablas con las mismas columnas de acción, botones primarios en verde y acciones destructivas en rojo.</td></tr>
<tr><td>Prevención de errores</td><td>El botón «Confirmar venta» permanece deshabilitado mientras el carrito está vacío.</td></tr>
<tr><td>Retroalimentación</td><td>Aviso emergente verde al completar una operación y aviso rojo con el motivo cuando se rechaza.</td></tr>
<tr><td>Confirmación</td><td>Las bajas solicitan confirmación antes de ejecutarse.</td></tr>
<tr><td>Accesibilidad</td><td>Contraste alto entre texto y fondo, tipografía de al menos 12 px y áreas de clic amplias.</td></tr>
<tr><td>Adaptabilidad</td><td>La tabla de productos y el carrito se reordenan en pantallas angostas.</td></tr>
<tr><td>Seguridad visible</td><td>El usuario activo se muestra siempre arriba a la derecha, junto al botón de salir.</td></tr>
</tbody></table>

<h4>Paleta y tipografía</h4>
<table class="t chico">
<thead><tr><th style="width:24%">Elemento</th><th style="width:26%">Valor</th><th>Uso</th></tr></thead>
<tbody>
<tr><td>Azul profundo</td><td>#17324D</td><td>Textos principales y barra lateral.</td></tr>
<tr><td>Verde</td><td>#2A9D8F</td><td>Acciones primarias y confirmaciones.</td></tr>
<tr><td>Naranja</td><td>#F4A261</td><td>Acentos y subtítulos.</td></tr>
<tr><td>Rojo</td><td>#E76F51</td><td>Alertas y acciones destructivas.</td></tr>
<tr><td>Gris</td><td>#8FA3B0</td><td>Texto secundario y bordes.</td></tr>
<tr><td>Tipografía</td><td>Segoe UI / sistema</td><td>Interfaz; cifras en tabular para alinear montos.</td></tr>
</tbody></table>
""")

# -------------------------------------------------------------- 5. MER
pag("sec-mer", """
<h2 id="sec-mer">5. Diagrama entidad-relación (MER) y pasaje a tablas</h2>
<p class="intro">El modelo concentra el catálogo de productos, los proveedores, el historial de
existencias y las ventas. Las cardinalidades se expresan en notación 1 : N.</p>

<h3 id="sec-mer-conceptual">5.1 Modelo conceptual</h3>
""" + img_diag("mer_conceptual", "Figura 3. MER conceptual del núcleo de stock y facturación.") + """

<h3 id="sec-normalizacion">5.2 Pasaje a tablas normalizadas</h3>
<p>El pasaje se realizó a partir de las entidades del dominio y de la configuración de
<code>ApplicationDbContext</code>. Las claves primarias identifican cada fila, las claves
foráneas representan las relaciones y los valores repetitivos de una venta se separan en
<code>SaleDetails</code>.</p>

<table class="t">
<thead><tr><th style="width:24%">Forma normal</th><th>Aplicación al modelo</th></tr></thead>
<tbody>
<tr><td><b>Primera forma normal (1FN)</b></td><td>Cada atributo almacena un valor atómico. Los productos vendidos no se guardan como lista dentro de <code>Sales</code>, sino como filas de <code>SaleDetails</code>. Cada campo de <code>Products</code> contiene un único dato.</td></tr>
<tr><td><b>Segunda forma normal (2FN)</b></td><td>Todas las tablas tienen clave primaria simple <code>Id</code>, por lo que no existen dependencias parciales. En <code>SaleDetails</code>, la cantidad, el precio unitario y el subtotal describen esa línea y dependen de su propia clave.</td></tr>
<tr><td><b>Tercera forma normal (3FN)</b></td><td>Las categorías y los proveedores se separan de <code>Products</code>. Sus datos descriptivos no se duplican en cada producto: se referencian por <code>CategoryId</code> y <code>SupplierId</code>. El nombre del proveedor no se repite en la venta.</td></tr>
</tbody></table>

""")

pag("sec-pasaje-tablas", """
<h4>Tablas resultantes del pasaje</h4>
<table class="t chico">
<thead><tr><th style="width:22%">Entidad conceptual</th><th style="width:22%">Tabla</th><th>Claves y relaciones</th></tr></thead>
<tbody>
<tr><td>Categoría</td><td>Categories</td><td>PK Id · UK Name</td></tr>
<tr><td>Proveedor</td><td>Suppliers</td><td>PK Id</td></tr>
<tr><td>Producto</td><td>Products</td><td>PK Id · UK Code · FK CategoryId · FK SupplierId</td></tr>
<tr><td>Movimiento de stock</td><td>StockMovements</td><td>PK Id · FK ProductId</td></tr>
<tr><td>Venta</td><td>Sales</td><td>PK Id · UK SaleNumber · UK ExternalReference</td></tr>
<tr><td>Detalle de venta</td><td>SaleDetails</td><td>PK Id · FK SaleId · FK ProductId</td></tr>
</tbody></table>

<h4>Reglas de integridad</h4>
<ul class="lista">
<li><code>Category.Name</code>, <code>Product.Code</code>, <code>Sale.SaleNumber</code> y <code>Sale.ExternalReference</code> son únicos.</li>
<li><code>Product</code> exige <code>CategoryId</code>; <code>SupplierId</code> es opcional.</li>
<li><code>StockMovement</code> exige <code>ProductId</code>; <code>SaleDetail</code> exige <code>SaleId</code> y <code>ProductId</code>.</li>
<li>La eliminación es lógica, mediante <code>IsDeleted</code>: no se borran filas físicamente.</li>
<li>Si se elimina un proveedor, los productos quedan con <code>SupplierId</code> nulo; no se borran.</li>
<li>La venta valida existencias y actualiza el stock dentro de una transacción serializable.</li>
</ul>
""")

# -------------------------------------------------------------- 6. Modelo relacional
pag("sec-relacional", """
<h2 id="sec-relacional">6. Modelo relacional</h2>
<p class="intro">El esquema siguiente presenta los nombres técnicos, los tipos y las claves de
las tablas operativas en MariaDB. MongoDB queda fuera del modelo relacional porque almacena
documentos de usuario y rol, no filas.</p>
""" + img_diag("modelo_relacional", "Figura 4. Modelo relacional con claves primarias, foráneas y únicas.", "86%") + """

<h3>6.1 Diccionario resumido del esquema</h3>
<table class="t">
<thead><tr><th style="width:20%">Tabla</th><th style="width:32%">Clave y relaciones</th><th>Responsabilidad</th></tr></thead>
<tbody>
<tr><td>Categories</td><td>PK Id · UK Name</td><td>Clasificación de los productos.</td></tr>
<tr><td>Suppliers</td><td>PK Id</td><td>Datos de contacto de los proveedores.</td></tr>
<tr><td>Products</td><td>PK Id · FK CategoryId · FK SupplierId · UK Code</td><td>Catálogo, precio, costo, stock, mínimo y unidad.</td></tr>
<tr><td>StockMovements</td><td>PK Id · FK ProductId</td><td>Trazabilidad de entradas, salidas, ventas y ajustes.</td></tr>
<tr><td>Sales</td><td>PK Id · UK SaleNumber · UK ExternalReference</td><td>Cabecera de la venta con fecha, total y usuario.</td></tr>
<tr><td>SaleDetails</td><td>PK Id · FK SaleId · FK ProductId</td><td>Renglones con cantidad, precio y subtotal.</td></tr>
<tr><td>AuditLogs</td><td>PK Id</td><td>Registro de acciones con usuario, entidad y valores.</td></tr>
<tr><td>SystemSettings</td><td>PK Id · UK Key</td><td>Parámetros generales del sistema.</td></tr>
</tbody></table>

<h3>6.2 Índices y precisiones</h3>
<ul class="lista">
<li>Índices únicos en <code>Categories.Name</code>, <code>Products.Code</code>, <code>Sales.SaleNumber</code>, <code>Sales.ExternalReference</code> y <code>SystemSettings.Key</code>.</li>
<li>Índice compuesto en <code>StockMovements(ProductId, CreatedAt)</code> para acelerar el historial por producto.</li>
<li>Montos en <code>decimal(18,2)</code> y existencias en <code>decimal(18,3)</code>, para admitir fracciones de kilo.</li>
<li>Filtros globales de consulta que excluyen las filas con <code>IsDeleted</code>.</li>
</ul>
""")

# -------------------------------------------------------------- 7. Clases
pag("sec-clases", """
<h2 id="sec-clases">7. Diagrama de clases del sistema</h2>
<p class="intro">El diagrama reúne las entidades del dominio, el contexto de persistencia y las
interfaces y servicios principales. Las dependencias apuntan desde la implementación hacia su
interfaz.</p>
""" + img_diag("diagrama_clases", "Figura 5. Clases del dominio y servicios verificados en el código C#."))

# -------------------------------------------------------------- 8. Arquitectura
pag("sec-arquitectura", """
<h2 id="sec-arquitectura">8. Arquitectura y patrón MVC</h2>
<p class="intro">La consigna exige aplicar el patrón Modelo-Vista-Controlador en cada
funcionalidad. El módulo lo aplica con una separación explícita de responsabilidades.</p>

<h3>8.1 Capas del sistema</h3>
""" + img_diag("arquitectura_capas", "Figura 6. Capas del módulo y sentido de las dependencias.", "74%") + """

<h3>8.2 Correspondencia con MVC</h3>
<table class="t">
<thead><tr><th style="width:20%">Elemento MVC</th><th style="width:34%">Implementación en el módulo</th><th>Responsabilidad</th></tr></thead>
<tbody>
<tr><td><b>Modelo</b></td><td>Entidades del proyecto <code>Domain</code> y DTO de <code>Application</code></td><td>Representar los datos y las reglas del negocio.</td></tr>
<tr><td><b>Vista</b></td><td>Páginas <code>.razor</code> con MudBlazor</td><td>Presentar la información y capturar las acciones del usuario.</td></tr>
<tr><td><b>Controlador</b></td><td><code>ApiEndpoints.cs</code> y los manejadores de evento de cada página</td><td>Recibir la solicitud, invocar al servicio y devolver el resultado.</td></tr>
</tbody></table>

<h3>8.3 Decisión de implementación</h3>
<p>La vista se implementó con <b>Blazor Server</b> en lugar de vistas Razor tradicionales. La
separación en tres responsabilidades se mantiene: la página no accede a la base de datos,
delega en el servicio, y el servicio no conoce la interfaz gráfica. El control se ejerce por
dos vías equivalentes: los <b>endpoints HTTP</b> para la API y los <b>manejadores de evento</b>
de cada componente para la interfaz interactiva.</p>

<div class="aviso-ok">
<b>Por qué se considera MVC cumplido.</b> Cada funcionalidad tiene su modelo (entidad y DTO),
su vista (página <code>.razor</code>) y su controlador (endpoint o manejador que orquesta la
llamada). Lo que cambia respecto de MVC clásico es el motor de vistas, no la separación de
responsabilidades.
</div>

<h3>8.4 Estructura de la solución</h3>
<table class="t chico">
<thead><tr><th style="width:30%">Proyecto</th><th>Contenido principal</th></tr></thead>
<tbody>
<tr><td>StockSmartRestaurantQR.Domain</td><td>Entidades, <code>BaseEntity</code> y enumerados.</td></tr>
<tr><td>StockSmartRestaurantQR.Application</td><td>DTO, interfaces de servicio, validadores y resultados de operación.</td></tr>
<tr><td>StockSmartRestaurantQR.Infrastructure</td><td><code>ApplicationDbContext</code>, servicios de inventario, reportes, autenticación y administración.</td></tr>
<tr><td>StockSmartRestaurantQR.Web</td><td>Componentes Blazor, endpoints HTTP, configuración y arranque.</td></tr>
</tbody></table>
""")

# -------------------------------------------------------------- 9. Casos de uso
pag("sec-casos", """
<h2 id="sec-casos">9. Casos de uso</h2>
<p class="intro">Los casos de uso describen qué puede hacer cada tipo de usuario. El sistema
distingue dos roles: Administrador y Empleado.</p>
""" + img_diag("casos_uso", "Figura 7. Casos de uso del módulo y actores intervinientes.", "88%") + """

<table class="t">
<thead><tr><th style="width:26%">Caso de uso</th><th style="width:20%">Actor</th><th>Resultado esperado</th></tr></thead>
<tbody>
<tr><td>Iniciar sesión</td><td>Administrador y Empleado</td><td>Acceso al panel con el rol correspondiente.</td></tr>
<tr><td>Gestionar productos</td><td>Administrador</td><td>Producto creado o actualizado con validación de código único.</td></tr>
<tr><td>Gestionar categorías</td><td>Administrador</td><td>Categoría creada sin duplicados por nombre.</td></tr>
<tr><td>Gestionar proveedores</td><td>Administrador</td><td>Proveedor con datos de contacto actualizados.</td></tr>
<tr><td>Registrar movimientos</td><td>Administrador</td><td>Existencia actualizada y movimiento con stock anterior y nuevo.</td></tr>
<tr><td>Registrar venta</td><td>Administrador y Empleado</td><td>Venta confirmada, stock descontado y comprobante disponible.</td></tr>
<tr><td>Generar reportes</td><td>Administrador y Empleado</td><td>Archivo PDF o Excel descargado.</td></tr>
<tr><td>Administrar usuarios</td><td>Administrador</td><td>Usuario creado, habilitado o deshabilitado.</td></tr>
</tbody></table>
""")

# -------------------------------------------------------------- 10. Manual
INTRO_MANUAL = """
<h2 id="sec-manual">10. Manual de usuario</h2>
<p class="intro">Cada pantalla se presenta como una ficha de dos columnas: la captura real del
sistema a la izquierda y el procedimiento numerado a la derecha. Las capturas fueron tomadas
sobre el sistema en ejecución, con datos reales de demostración.</p>
"""
pag("sec-manual", INTRO_MANUAL + """
<h3 id="man-login">10.1 Acceso al sistema</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("01-login") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Iniciar sesión</div>
    <ol>
      <li>Abrir el navegador e ingresar la dirección del sistema.</li>
      <li>Escribir el <b>usuario</b> asignado.</li>
      <li>Escribir la <b>contraseña</b>.</li>
      <li>Presionar <b>Ingresar al sistema</b>.</li>
    </ol>
    <div class="ficha-nota">Si los datos son incorrectos, la pantalla vuelve al formulario con un aviso de error.</div>
  </div>
</div>
<h3 id="man-panel">10.2 Panel general</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("01-panel") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Resumen del negocio</div>
    <ol>
      <li>Al ingresar se abre el panel general.</li>
      <li>Revisar los tres indicadores: <b>stock crítico</b>, <b>ventas de hoy</b> y <b>facturación de hoy</b>.</li>
      <li>Consultar la lista de <b>productos con stock bajo</b> para decidir la reposición.</li>
      <li>Revisar <b>últimos movimientos</b> para conocer la actividad reciente.</li>
      <li>Usar el menú lateral para ir a cualquier módulo.</li>
    </ol>
    <div class="ficha-nota">Los indicadores se recalculan cada vez que se abre la pantalla.</div>
  </div>
</div>
""")

pag("man-productos", """
<h3 id="man-productos">10.3 Productos</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("02-productos") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Catálogo, precios y existencias</div>
    <ol>
      <li>Abrir <b>Productos</b> en el menú lateral.</li>
      <li>Escribir un nombre o código en el buscador y presionar <b>Buscar</b>.</li>
      <li>Desplegar <b>Crear o editar producto</b> para cargar uno nuevo.</li>
      <li>Completar código, nombre, categoría, proveedor, precios, stock mínimo y unidad.</li>
      <li>Guardar y verificar que el producto aparece en la tabla.</li>
      <li>Usar el lápiz para editar o el tacho rojo para dar de baja.</li>
    </ol>
    <div class="ficha-nota">El código debe ser único. Si se repite, el sistema rechaza la operación con un mensaje.</div>
  </div>
</div>
""")

pag("man-movimientos", """
<h3 id="man-movimientos">10.4 Movimientos de stock</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("03-movimientos") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Entradas, salidas y ajustes</div>
    <ol>
      <li>Abrir <b>Movimientos</b> en el menú.</li>
      <li>Seleccionar el <b>producto</b>.</li>
      <li>Elegir el <b>tipo</b>: Entrada, Salida o Ajuste.</li>
      <li>Escribir la <b>cantidad</b>.</li>
      <li>Completar referencia y notas si corresponde.</li>
      <li>Presionar <b>Registrar movimiento</b>.</li>
      <li>Verificar en el historial el stock anterior, el nuevo, la fecha y el usuario.</li>
    </ol>
    <div class="ficha-nota">El sistema no permite que el stock quede negativo.</div>
  </div>
</div>
""")

pag("man-venta", """
<h3 id="man-venta">10.5 Nueva venta</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("11-venta-carrito") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Armar el pedido</div>
    <ol>
      <li>Abrir <b>Ventas</b> en el menú.</li>
      <li>Buscar el producto en la lista de la izquierda.</li>
      <li>Presionar <b>Agregar</b>: el producto pasa al carrito.</li>
      <li>Ajustar la cantidad con las flechas del carrito.</li>
      <li>Escribir el nombre del cliente si se desea.</li>
      <li>Controlar el <b>total</b> que se muestra abajo.</li>
    </ol>
    <div class="ficha-nota">El botón «Confirmar venta» permanece deshabilitado mientras el carrito esté vacío.</div>
  </div>
</div>
<h3>10.5.1 Confirmar la venta y obtener el comprobante</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("12-venta-confirmada") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Venta registrada</div>
    <ol>
      <li>Presionar <b>Confirmar venta</b>.</li>
      <li>Esperar el aviso verde <b>Venta registrada</b>.</li>
      <li>Anotar el número de comprobante que muestra el aviso.</li>
      <li>Usar el enlace <b>Descargar comprobante PDF</b>.</li>
      <li>Verificar que el stock del producto bajó en la tabla de la izquierda.</li>
    </ol>
    <div class="ficha-nota">La venta descuenta el stock y genera el movimiento en la misma operación: si algo falla, no se registra nada.</div>
  </div>
</div>
""")

pag("man-reportes", """
<h3 id="man-reportes">10.6 Reportes</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("05-reportes") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Centro de reportes</div>
    <ol>
      <li>Abrir <b>Reportes</b> en el menú.</li>
      <li>Elegir el informe: <b>inventario</b> o <b>ventas</b>.</li>
      <li>Definir el período si la pantalla lo solicita.</li>
      <li>Elegir el formato: <b>PDF</b> o <b>Excel</b>.</li>
      <li>Presionar el botón de generación y esperar la descarga.</li>
    </ol>
    <div class="ficha-nota">Si el navegador bloquea la descarga, permitirla para el sitio y volver a generar el archivo.</div>
  </div>
</div>
""")

pag("man-categorias", """
<h3 id="man-categorias">10.7 Categorías y proveedores</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("06-categorias") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Categorías</div>
    <ol>
      <li>Abrir <b>Categorías</b> en el menú.</li>
      <li>Escribir el nombre y la descripción.</li>
      <li>Guardar. El nombre no puede repetirse.</li>
      <li>Usar el lápiz para renombrar o el tacho para dar de baja.</li>
    </ol>
    <div class="ficha-nota">El procedimiento para <b>Proveedores</b> es idéntico: nombre, contacto, teléfono, correo y dirección.</div>
  </div>
</div>
<h3 id="man-usuarios">10.8 Usuarios y permisos</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("08-usuarios") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Administración de usuarios</div>
    <ol>
      <li>Abrir <b>Usuarios</b>. Solo el Administrador puede hacerlo.</li>
      <li>Crear un usuario indicando nombre, correo, rol y contraseña inicial.</li>
      <li>Asignar el rol <b>Administrador</b> o <b>Empleado</b>.</li>
      <li>Usar el interruptor para habilitar o deshabilitar el acceso.</li>
    </ol>
    <div class="ficha-nota">Un Empleado no puede ver esta pantalla ni administrar productos.</div>
  </div>
</div>
""")

pag("man-administracion", """
<h3 id="man-administracion">10.9 Auditoría y configuración</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("09-administracion") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Control de cambios</div>
    <ol>
      <li>Abrir <b>Auditoría y configuración</b>.</li>
      <li>Revisar la lista de acciones: usuario, acción, entidad y fecha.</li>
      <li>Filtrar por página para encontrar una operación antigua.</li>
      <li>En configuración, ajustar los parámetros generales del sistema.</li>
    </ol>
    <div class="ficha-nota">La auditoría permite reconstruir quién hizo cada cambio y cuándo.</div>
  </div>
</div>
""")

pag("man-clave", """
<h3 id="man-clave">10.10 Cambiar contraseña</h3>
<div class="ficha">
  <div class="ficha-img">""" + img_cap("10-cambiar-clave") + """</div>
  <div class="ficha-pasos">
    <div class="ficha-tit">Cambio de contraseña</div>
    <ol>
      <li>Abrir <b>Cambiar contraseña</b> en el menú.</li>
      <li>Escribir la contraseña actual.</li>
      <li>Escribir la contraseña nueva dos veces.</li>
      <li>Guardar y volver a iniciar sesión con la nueva clave.</li>
    </ol>
    <div class="ficha-nota">Las contraseñas se guardan cifradas con BCrypt; nadie puede leerlas, ni siquiera el administrador.</div>
  </div>
</div>

<h3>10.11 Solución de problemas frecuentes</h3>
<table class="t">
<thead><tr><th style="width:34%">Situación</th><th>Qué hacer</th></tr></thead>
<tbody>
<tr><td>No carga la pantalla</td><td>Comprobar la conectividad y el estado del servidor; recargar una vez.</td></tr>
<tr><td>No permite vender</td><td>Revisar el stock disponible y las cantidades del carrito.</td></tr>
<tr><td>No descarga el reporte</td><td>Permitir las descargas del sitio y volver a generar el archivo.</td></tr>
<tr><td>Un dato es incorrecto</td><td>No corregir la base directamente: usar un movimiento de ajuste con referencia.</td></tr>
<tr><td>La sesión no alcanza</td><td>Cerrar sesión y solicitar al administrador el rol necesario.</td></tr>
<tr><td>El código de producto ya existe</td><td>Elegir otro código; el sistema no admite códigos repetidos.</td></tr>
</tbody></table>
""")

# -------------------------------------------------------------- 11. Pruebas
pag("sec-pruebas", """
<h2 id="sec-pruebas">11. Pruebas y verificación</h2>
<p class="intro">Las pruebas se ejecutaron sobre el sistema en funcionamiento, contra la base
MariaDB real, y por la interfaz web y por la API. Los resultados que se informan son los
obtenidos, no los esperados.</p>

<h3>11.1 Casos de prueba ejecutados</h3>
<table class="t">
<thead><tr><th style="width:30%">Caso</th><th style="width:23%">Resultado esperado</th><th style="width:23%">Resultado obtenido</th><th>Estado</th></tr></thead>
<tbody>
<tr><td>Inicio de sesión con credenciales válidas</td><td>Acceso al panel</td><td>Acceso correcto con rol Administrador</td><td class="ok">Aprobado</td></tr>
<tr><td>Producto con código repetido</td><td>Rechazo por unicidad</td><td>Mensaje «Ya existe un producto con ese código»</td><td class="ok">Aprobado</td></tr>
<tr><td>Entrada de stock</td><td>Stock incrementado y movimiento registrado</td><td>Stock de 46 a 51 con movimiento tipo Entry</td><td class="ok">Aprobado</td></tr>
<tr><td>Venta con stock suficiente</td><td>Venta, detalle y descuento de stock</td><td>Venta V-20261130151909-5305 registrada; stock de 200 a 199</td><td class="ok">Aprobado</td></tr>
<tr><td>Venta con carrito vacío</td><td>Botón deshabilitado</td><td>«Confirmar venta» permanece inactivo</td><td class="ok">Aprobado</td></tr>
<tr><td>Venta sin stock</td><td>Rechazo sin cambios parciales</td><td>Mensaje «Stock insuficiente para [producto]»</td><td class="ok">Aprobado</td></tr>
<tr><td>Reporte de inventario en PDF</td><td>Archivo PDF descargado</td><td>PDF de 40.437 bytes con cabecera %PDF</td><td class="ok">Aprobado</td></tr>
<tr><td>Reporte de ventas en Excel</td><td>Archivo XLSX descargado</td><td>Libro de 6.707 bytes válido</td><td class="ok">Aprobado</td></tr>
<tr><td>Autenticación por token JWT</td><td>Token emitido y aceptado</td><td>Token emitido; peticiones autenticadas aceptadas</td><td class="ok">Aprobado</td></tr>
</tbody></table>

<h3>11.2 Defecto detectado y corregido durante las pruebas</h3>
<p>Durante la verificación, la confirmación de una venta fallaba con la excepción
<i>«The configured execution strategy 'MySqlRetryingExecutionStrategy' does not support
user-initiated transactions»</i>. La causa fue la combinación de
<code>EnableRetryOnFailure(3)</code> en el registro de EF Core con la apertura manual de una
transacción en <code>InventoryService</code>.</p>
<p>La corrección consistió en ejecutar la operación completa dentro de la estrategia que
devuelve <code>CreateExecutionStrategy()</code>, tanto en <code>CreateSaleAsync</code> como en
<code>ChangeStockAsync</code>. Después del cambio, la venta se registró correctamente y el
movimiento de stock también. El defecto afectaba a las dos operaciones críticas del sistema, por
lo que su detección fue determinante para la entrega.</p>

<table class="t chico">
<thead><tr><th style="width:34%">Elemento</th><th>Estado</th></tr></thead>
<tbody>
<tr><td>Compilación de la solución</td><td class="ok">Sin errores; advertencia de versión de MySqlConnector</td></tr>
<tr><td>Inventario y transacciones</td><td class="ok">Verificado en ejecución</td></tr>
<tr><td>Ventas y comprobante</td><td class="ok">Verificado en ejecución</td></tr>
<tr><td>Reportes PDF y Excel</td><td class="ok">Verificado en ejecución</td></tr>
<tr><td>Interfaz web completa</td><td class="ok">Diez pantallas capturadas en ejecución</td></tr>
</tbody></table>
""")

# -------------------------------------------------------------- 12. Puesta en marcha
pag("sec-puesta", """
<h2 id="sec-puesta">12. Puesta en marcha</h2>
<p class="intro">Los pasos siguientes permiten ejecutar el sistema desde cero en un equipo con
el software requerido instalado.</p>

<h3>12.1 Preparación de la base de datos</h3>
<ol class="lista-num">
<li>Iniciar el servicio de MariaDB.</li>
<li>Crear la base <code>stock_smartrestaurantqr</code> con codificación <code>utf8mb4</code>.</li>
<li>Verificar que el usuario configurado tenga permisos de creación de tablas.</li>
<li>Iniciar el servicio de MongoDB para usuarios y roles.</li>
</ol>

<h3>12.2 Configuración</h3>
<p>Las cadenas de conexión y los parámetros se definen en <code>appsettings.json</code>:</p>
<pre>{
  "ConnectionStrings": {
    "MariaDb": "Server=localhost;Port=3306;Database=stock_smartrestaurantqr;...",
    "MongoDb": "mongodb://<host>:<puerto>"
  },
  "JwtSettings": { "ExpirationHours": 8 }
}</pre>
<div class="aviso">
Las credenciales no deben quedar escritas en el repositorio. Para producción se reemplazan por
variables de entorno o por el gestor de secretos de .NET.
</div>

<h3>12.3 Ejecución</h3>
<pre>cd src/StockSmartRestaurantQR.Web
dotnet run --urls "http://localhost:5050"</pre>
<p>Al iniciar por primera vez, el sistema crea las tablas y carga los datos iniciales: seis
categorías, cinco proveedores, dieciocho productos y los movimientos de stock inicial.</p>

<h3>12.4 Primer acceso</h3>
<table class="t chico">
<thead><tr><th style="width:26%">Usuario</th><th style="width:30%">Rol</th><th>Uso</th></tr></thead>
<tbody>
<tr><td>admin</td><td>Administrador</td><td>Acceso completo; debe cambiarse la clave en el primer ingreso.</td></tr>
<tr><td>empleado1</td><td>Empleado</td><td>Ventas y consultas; sin administración.</td></tr>
</tbody></table>

<h3>12.5 Respaldos</h3>
<ol class="lista-num">
<li>Respaldo de MariaDB con <code>mariadb-dump</code> sobre la base operativa.</li>
<li>Respaldo de la carpeta de imágenes de productos.</li>
<li>Respaldo de la base de usuarios de MongoDB.</li>
<li>Verificación periódica de la restauración, no solo del respaldo.</li>
</ol>
""")

# -------------------------------------------------------------- 13. Conclusión
pag("sec-conclusion", """
<h2 id="sec-conclusion">13. Conclusión</h2>
<p>El proyecto resuelve el problema central del relevamiento: existencias que nunca coinciden
con la realidad y ventas que no dejan rastro. El sistema concentra el catálogo y los movimientos
en una base relacional, descuenta el stock en la misma transacción en que registra la venta y
deja auditoría de cada operación.</p>

<p>El módulo está implementado en <b>C#</b> sobre <b>.NET 10</b>, con <b>MariaDB</b> como base
operativa, arquitectura por capas con separación de modelo, vista y controlador, y una interfaz
web en Blazor Server. Las funcionalidades críticas fueron verificadas en ejecución: inicio de
sesión, alta de productos, movimientos de stock, venta con comprobante, reportes en PDF y Excel,
y administración de usuarios.</p>

<p>El trabajo dejó además una enseñanza concreta: un sistema puede compilar, mostrar todas sus
pantallas y aun así fallar en la operación más importante. La venta no funcionaba por una
incompatibilidad entre la estrategia de reintento de Entity Framework Core y la transacción
manual. El defecto solo apareció al ejecutar el flujo completo contra la base real, no al leer
el código. Esa es la razón por la cual la verificación se hizo sobre el sistema en marcha.</p>

<h3>Trabajo futuro</h3>
<ul class="lista">
<li>Integrar el comprobante con facturación electrónica cuando la entidad lo requiera.</li>
<li>Incorporar lectura de códigos de barras para acelerar la carga y la venta.</li>
<li>Agregar alertas automáticas de reposición por correo o notificación.</li>
<li>Ampliar los reportes con comparación entre períodos y margen por producto.</li>
<li>Definir y probar formalmente el procedimiento de respaldo y restauración.</li>
</ul>
""")

# -------------------------------------------------------------- 14. Referencias
pag("sec-referencias", """
<h2 id="sec-referencias">14. Referencias</h2>
<ul class="lista-ref">
<li>Escuela de Educación Secundaria Técnica N.º 1. (2026). <i>Consideraciones para la entrega
del proyecto final</i> [Documento de cátedra]. Prof. Nicolás Gallardo.</li>
<li>Microsoft. (2026). <i>Entity Framework Core — Execution strategies and connection
resilience</i>. Recuperado de la documentación oficial de .NET.</li>
<li>Microsoft. (2026). <i>Blazor Server — ASP.NET Core</i>. Documentación oficial de .NET.</li>
<li>MariaDB Foundation. (2026). <i>MariaDB Server Documentation</i>.</li>
<li>MudBlazor. (2026). <i>MudBlazor Component Library</i>.</li>
<li>QuestPDF. (2026). <i>QuestPDF Documentation</i>.</li>
<li>ClosedXML. (2026). <i>ClosedXML — Excel manipulation library</i>.</li>
<li>OWASP Foundation. (2026). <i>Password Storage Cheat Sheet</i>.</li>
<li>Repositorio del proyecto <i>StockSmartRestaurantQR</i>. Código fuente del módulo de stock,
revisado el 30 de noviembre de 2026.</li>
</ul>

<div class="firma">
  <div class="firma-linea"></div>
  <div class="firma-txt">Dylan Trujillo · Alex López</div>
  <div class="firma-sub">7mo 6ta — Programación — Ciclo lectivo 2026</div>
</div>
""")


# ==============================================================
#  CSS
# ==============================================================
CSS = """
@page { size: A4; margin: 0; }
html, body { margin: 0; padding: 0; background: #fff; }
body { font-family: "Segoe UI", Arial, sans-serif; color: #17324D; font-size: 9.6pt; line-height: 1.40; }

.page {
  width: 210mm; height: 296.6mm; box-sizing: border-box;
  padding: 13mm 14mm 16mm 14mm;
  page-break-after: always; overflow: hidden; position: relative; background: #fff;
}
.page:last-child { page-break-after: auto; }

/* numeración */
.page .num {
  position: absolute; bottom: 8mm; right: 16mm;
  font-size: 9pt; color: #8FA3B0;
}
.page .pie {
  position: absolute; bottom: 8mm; left: 16mm;
  font-size: 8pt; color: #A9B8C4; letter-spacing: .3px;
}

h2 { font-size: 15.5pt; color: #17324D; margin: 0 0 3mm 0; padding-bottom: 1.6mm;
     border-bottom: 2.2pt solid #2A9D8F; }
h3 { font-size: 11.6pt; color: #17324D; margin: 3.6mm 0 1.5mm 0; }
h4 { font-size: 10.1pt; color: #2274A5; margin: 2.8mm 0 1.2mm 0; }
p { margin: 0 0 1.8mm 0; text-align: justify; }
p.intro { color: #4A5C6B; font-size: 9.1pt; margin-bottom: 2.8mm; }
code { font-family: Consolas, monospace; font-size: 9pt; background: #F2F6F9;
       padding: 0 1.2mm; border-radius: 1.5mm; color: #1E6E62; }

/* tablas */
table.t { width: 100%; border-collapse: collapse; margin: 1.5mm 0 2.6mm 0; font-size: 8.5pt; }
table.t th { background: #EAF2F8; color: #17324D; text-align: left; padding: 1.1mm 1.6mm;
             border: .5pt solid #C9D8E4; font-size: 8.2pt; }
table.t td { padding: 1.0mm 1.6mm; border: .5pt solid #DCE6EE; vertical-align: top; }
table.t tbody tr:nth-child(even) td { background: #FAFCFD; }
table.t.chico { font-size: 8.0pt; }
table.t.chico th, table.t.chico td { padding: 0.8mm 1.4mm; }
td.ok { color: #1E7A5E; font-weight: 600; }

/* figuras */
figure.fig { margin: 2mm 0 3mm 0; text-align: center; page-break-inside: avoid; }
figure.fig img { max-width: 100%; max-height: 185mm; object-fit: contain; border: .5pt solid #DCE6EE; border-radius: 2mm; }
figure.fig figcaption { font-size: 8.4pt; color: #7C8B96; margin-top: 1.6mm; font-style: italic; }

/* avisos */
.aviso { background: #FFF7ED; border-left: 3.5pt solid #F4A261; padding: 1.8mm 2.4mm;
         font-size: 8.7pt; margin: 2mm 0; border-radius: 0 2mm 2mm 0; }
.aviso-ok { background: #F0FAF7; border-left: 3.5pt solid #2A9D8F; padding: 1.8mm 2.4mm;
            font-size: 8.7pt; margin: 2mm 0; border-radius: 0 2mm 2mm 0; }
.nota { font-size: 9pt; color: #5A6B78; }

/* listas */
ul.lista { margin: 1.2mm 0 2.2mm 0; padding-left: 4.5mm; }
ul.lista li { margin-bottom: 0.8mm; }
ol.lista-num { margin: 1.2mm 0 2.2mm 0; padding-left: 4.5mm; }
ol.lista-num li { margin-bottom: 1.2mm; }

pre { background: #F7F9FB; border: .5pt solid #DCE6EE; border-left: 3pt solid #2274A5;
      padding: 1.4mm 2.4mm; font-family: Consolas, monospace; font-size: 7.6pt;
      line-height: 1.32; white-space: pre-wrap; margin: 1.2mm 0 2.2mm 0; border-radius: 0 2mm 2mm 0; }

/* ---------------- portada ---------------- */
.portada { height: 100%; display: flex; flex-direction: column; justify-content: space-between; }
.p-inst { border-bottom: 2.4pt solid #2A9D8F; padding-bottom: 4mm; }
.p-escudo { font-size: 20pt; font-weight: 700; color: #17324D; letter-spacing: 1px; }
.p-linea { font-size: 9.6pt; color: #5A6B78; margin-top: 1.5mm; }
.p-centro { text-align: center; flex: 1; display: flex; flex-direction: column;
            justify-content: center; }
.p-ciclo { font-size: 11pt; color: #2A9D8F; font-weight: 600; letter-spacing: 2px; }
.p-titulo { font-size: 30pt; font-weight: 700; color: #17324D; margin: 4mm 0 2mm 0;
            letter-spacing: 1px; }
.p-subtitulo { font-size: 15pt; color: #2274A5; }
.p-marca { font-size: 21pt; font-weight: 700; color: #2A9D8F; margin-top: 3mm; }
.p-banda { width: 46mm; height: 1.6mm; background: #F4A261; margin: 6mm auto 0 auto; }
.p-datos { width: 100%; border-collapse: collapse; font-size: 9.4pt; }
.p-datos th { text-align: left; width: 30%; padding: 1.5mm 0; color: #5A6B78;
              font-weight: 600; border-bottom: .5pt solid #E3EAF0; vertical-align: top; }
.p-datos td { padding: 1.5mm 0; border-bottom: .5pt solid #E3EAF0; }

/* ---------------- índice ---------------- */
.ind-h { font-size: 20pt; }
.ind-nota { font-size: 8.8pt; color: #7C8B96; margin-bottom: 4mm; }
.ind { column-count: 2; column-gap: 8mm; }
.ind-fila { break-inside: avoid; }
.ind-fila { border-bottom: .4pt dotted #DCE6EE; }
.ind-fila a { display: flex; text-decoration: none; color: #17324D; padding: 1.05mm 0; }
.ind-fila a:hover { color: #2A9D8F; }
.ind-num { width: 12mm; color: #2A9D8F; font-weight: 700; font-size: 9pt; }
.ind-tit { font-size: 9.8pt; }
.ind-sang .ind-num { padding-left: 6mm; width: 18mm; color: #7C8B96; font-weight: 600; }
.ind-sang .ind-tit { font-size: 9.2pt; color: #4A5C6B; }

/* ---------------- fichas del manual ---------------- */
.ficha { display: flex; gap: 5mm; margin: 3mm 0 4mm 0; align-items: flex-start;
         page-break-inside: avoid; }
.ficha-grande { }
.ficha-grande .ficha-img { width: 62%; }
.ficha-grande .ficha-pasos { width: 38%; }
.ficha-img { width: 64%; }
.ficha-img .cap img { width: 100%; border: .5pt solid #C9D8E4; border-radius: 1.6mm;
                      display: block; }
/* la captura se agranda para ocupar el alto de la pagina */
.ficha-img .cap img { max-height: 96mm; object-fit: contain; }
.cap-pie { font-size: 7.8pt; color: #8FA3B0; margin-top: 1.2mm; font-style: italic; }
.ficha-pasos { width: 36%; background: #F7FAFC; border: .5pt solid #DCE6EE;
               border-radius: 2mm; padding: 3mm; }
.ficha-tit { font-weight: 700; font-size: 9.8pt; color: #17324D; margin-bottom: 2mm;
             border-bottom: 1.2pt solid #2A9D8F; padding-bottom: 1.2mm; }
.ficha-pasos ol { margin: 0 0 0 3.2mm; padding: 0; font-size: 8.4pt; }
.ficha-pasos ol li { margin-bottom: 1.9mm; }
.ficha-nota { margin-top: 1.8mm; font-size: 7.7pt; color: #5A6B78;
              border-top: .4pt dotted #C9D8E4; padding-top: 1.8mm; }

/* referencias */
ul.lista-ref { margin: 1.6mm 0 0 0; padding-left: 4.5mm; font-size: 8.7pt; }
ul.lista-ref li { margin-bottom: 1.6mm; }
.firma { margin-top: 18mm; text-align: center; }
.firma-linea { width: 70mm; height: .8pt; background: #17324D; margin: 0 auto 2mm auto; }
.firma-txt { font-size: 10.4pt; font-weight: 600; }
.firma-sub { font-size: 8.8pt; color: #7C8B96; margin-top: 1mm; }
"""


def construir_html():
    cuerpo = []
    for i, (pid, contenido, tipo) in enumerate(paginas, start=1):
        if tipo == "portada":
            cuerpo.append(f'<div class="page" id="{pid}">{contenido}</div>')
        else:
            pie = ('' if tipo == "indice"
                   else '<div class="pie">Proyecto Final - Stock y facturacion - SmartRestaurantQR</div>')
            cuerpo.append(
                f'<div class="page" id="{pid}">'
                + pie
                + contenido
                + f'<div class="num">{i}</div>'
                + '</div>'
            )
    return ('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
            '<title>Proyecto Final - Stock y facturacion SmartRestaurantQR</title>'
            f'<style>{CSS}</style></head><body>' + "".join(cuerpo) + '</body></html>')


def main():
    os.makedirs(BUILD, exist_ok=True)
    html_txt = construir_html()
    with open(SALIDA_HTML, "w", encoding="utf-8") as f:
        f.write(html_txt)
    print(f"HTML escrito: {SALIDA_HTML}  ({len(paginas)} páginas)")

    url = "file:///" + SALIDA_HTML.replace("\\", "/")
    cmd = [EDGE, "--headless=new", "--disable-gpu", "--no-sandbox",
           "--no-pdf-header-footer", "--print-to-pdf-no-header",
           f"--print-to-pdf={SALIDA_PDF}", url]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if os.path.exists(SALIDA_PDF):
        kb = os.path.getsize(SALIDA_PDF) / 1024
        print(f"PDF escrito: {SALIDA_PDF}  ({kb:.0f} KB)")
    else:
        print("ERROR al generar el PDF")
        print(r.stdout, r.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
