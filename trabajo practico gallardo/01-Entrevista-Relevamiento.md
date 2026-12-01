# Entrevista de relevamiento — Sistema de Stock y Facturación

**Entidad relevada:** Restaurante (parrilla / casa de comidas), local gastronómico con
servicio de salón y delivery.
**Rol del entrevistador:** Programador / analista del proyecto (Dylan Trujillo y Alex López).
**Rol del entrevistado:** Encargado del local y responsable de compras.
**Fecha:** Octubre de 2026.
**Modalidad:** Entrevista semiestructurada, presencial, en el local.

> **Nota sobre este documento.** Esta entrevista se elaboró como guion de relevamiento
> del proyecto, a partir de las funcionalidades que efectivamente implementa el módulo
> de Stock. No se realizó una entrevista formal con una entidad externa; por ese motivo
> no se registran respuestas de terceros ni validaciones de usuarios. Se deja constancia
> de esta limitación en el estudio de factibilidad del documento de entrega.

---

## 1. Objetivo de la entrevista

Conocer cómo el restaurante administra hoy sus mercaderías, compras, ventas y
existencias, qué información registra, qué problemas tiene y qué espera de un sistema
informático que reemplace las planillas actuales.

---

## 2. Bloque A — Situación actual

**P. ¿Cómo registran hoy las entradas y salidas de mercadería?**
R. Con una planilla de cálculo compartida. Cada responsable de sector anota lo que
retira en un cuaderno y después alguien pasa ese cuaderno a la planilla. El pasaje
se hace una o dos veces por semana, no en el momento.

**P. ¿Qué pasa cuando dos personas modifican la misma planilla?**
R. Se duplica la información o se pisa el dato del otro. No hay control de quién
cambió qué. No sabemos con certeza quién registró una salida.

**P. ¿Qué información mantienen hoy sobre los productos?**
R. Código interno, nombre, categoría (bebidas, carnes, verduras, lácteos, limpieza,
packaging), proveedor habitual, precio de venta, costo y unidad de medida
(unidad, kilo, bidón).

**P. ¿Y sobre los proveedores?**
R. Nombre, persona de contacto, teléfono, correo y dirección. Están en un archivo
de contactos y en algunos remitos.

**P. ¿Registran quién vendió y cuándo?**
R. El total del día se anota a mano en el cierre de caja. El detalle de qué se vendió
no queda registrado producto por producto.

---

## 3. Bloque B — Problemas detectados

El entrevistado identificó, en sus palabras, los siguientes problemas:

1. **No hay actualización inmediata del stock.** El stock real nunca coincide con el
   de la planilla, porque la planilla se actualiza días después.
2. **No se puede saber el stock al momento de vender.** A veces se vende algo que
   ya no hay en depósito y se descubre al ir a buscarlo.
3. **No hay alerta de mercadería por agotarse.** Los faltantes se detectan cuando ya
   no queda nada.
4. **No hay trazabilidad.** Ante una diferencia de inventario no se puede reconstruir
   qué movimientos se hicieron, cuándo ni quién los hizo.
5. **Los errores de carga se "arreglan" pisando el número de la planilla**, sin dejar
   registro del cambio; el error se vuelve invisible.
6. **Los reportes se arman a mano** al final del mes, y no siempre coinciden con
   la realidad del local.
7. **Cualquiera con acceso a la planilla puede modificarla.** No hay roles ni
   permisos.

---

## 4. Bloque C — Información que desean obtener y hoy no tienen

- Stock actualizado en el momento de cada operación.
- Listado de productos por debajo del stock mínimo, para decidir la reposición.
- Total facturado en el día y cantidad de operaciones.
- Historial completo de movimientos con stock anterior y stock nuevo.
- Ranking de los productos más vendidos.
- Reportes de inventario y de ventas exportables a PDF y a Excel.
- Registro de auditoría de quién hizo cada cambio.

---

## 5. Bloque D — Requerimientos funcionales acordados

| # | Requerimiento | Prioridad |
|---|---|---|
| RF-01 | Iniciar y cerrar sesión con usuario y contraseña. | Alta |
| RF-02 | Administrar productos (alta, edición, baja lógica, búsqueda). | Alta |
| RF-03 | Administrar categorías y proveedores. | Alta |
| RF-04 | Registrar entradas, salidas y ajustes de stock con trazabilidad. | Alta |
| RF-05 | Registrar ventas con múltiples productos y comprobante. | Alta |
| RF-06 | Descontar stock automáticamente al confirmar una venta. | Alta |
| RF-07 | Ver panel con stock crítico, ventas del día y últimos movimientos. | Media |
| RF-08 | Generar reportes de inventario y de ventas en PDF y Excel. | Media |
| RF-09 | Administrar usuarios y roles (Administrador / Empleado). | Media |
| RF-10 | Registrar auditoría de las operaciones. | Media |

---

## 6. Bloque E — Requerimientos no funcionales

- **Seguridad:** contraseñas con hash BCrypt; nunca en texto plano. Sesiones con
  cookie segura y token JWT para la API.
- **Integridad:** una venta se confirma completa o no se confirma; no se admiten
  ventas parciales ni stock negativo.
- **Trazabilidad:** cada movimiento de stock guarda stock anterior, stock nuevo,
  usuario, fecha y referencia.
- **Idempotencia:** si se reenvía una misma venta con la misma referencia externa,
  el sistema no debe duplicarla.
- **Usabilidad:** interfaz en español, con navegación lateral y mensajes claros.
- **Disponibilidad:** base de datos local; el sistema debe funcionar en la red del
  local sin depender de internet.

---

## 7. Bloque F — Lo que el entrevistado pidió expresamente dejar afuera

- **Facturación electrónica con ARCA/AFIP.** El local sigue emitiendo por su
  propio medio. El sistema genera un comprobante interno, no un comprobante fiscal.
- **Integración con el sistema de la app móvil de clientes.** Queda como contexto de
  integración futura, fuera del alcance de esta entrega.
- **Gestión de sueldos, turnos del personal y contabilidad.** Fuera de alcance.

---

## 8. Conclusión del relevamiento

El relevamiento confirma que el problema central es la **falta de actualización
inmediata y trazable de las existencias** y la **ausencia de un registro detallado
de ventas**. El sistema propuesto ataca exactamente esos dos puntos: centraliza el
catálogo y los movimientos en una base de datos relacional, descuenta stock en la
misma transacción en que registra la venta, y deja auditoría de cada operación.
