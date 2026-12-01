# Trabajo Práctico — Proyecto Final (Prof. Nicolás Gallardo)

**Sistema de Stock y Facturación — StockSmartRestaurantQR**
Módulo desarrollado en **C# / .NET 10** con **MariaDB**.

---

## Contenido de la carpeta

| Archivo / carpeta | Qué es |
| --- | --- |
| `00-Consigna-consideracionesProyectoFinal.pdf` | La consigna original del profesor, tal como fue entregada. |
| `01-Entrevista-Relevamiento.md` | Entrevista de relevamiento programador → entidad, en formato editable. |
| `03-Proyecto-Final-Stock.pdf` | **Documento único de entrega.** 31 páginas, portada, índice hipervinculado, numeración y manual de usuario. |
| `diagramas/` | Los siete diagramas en tres formatos: `.drawio` (editable), `.svg` (vectorial) y `.png` (alta resolución). |
| `capturas/` | Las trece capturas reales del sistema en ejecución, usadas en el manual. |
| `tools/` | Scripts que generan los diagramas y el documento. Permiten rehacer todo si cambia algo. |

---

## Correspondencia con lo que pide la consigna

| Exigencia del profesor | Dónde está | Estado |
| --- | --- | --- |
| Estudio de factibilidad | Documento, apartado 1 | Cumplido |
| Requerimientos de software y hardware | Documento, apartado 2 | Cumplido |
| Diagrama entidad-relación (MER) | Documento, 5.1 · `diagramas/mer_conceptual.*` | Cumplido |
| Pasaje a tablas normalizado | Documento, 5.2 (1FN, 2FN, 3FN) | Cumplido |
| Modelo relacional | Documento, apartado 6 · `diagramas/modelo_relacional.*` | Cumplido |
| Diagrama de clases | Documento, apartado 7 · `diagramas/diagrama_clases.*` | Cumplido |
| Manual de usuario con capturas | Documento, apartado 10 (fichas de dos columnas) | Cumplido |
| Portada con todos los datos | Documento, página 1 | Cumplido |
| Índice con hipervínculos | Documento, página 2 (34 enlaces verificados) | Cumplido |
| Páginas numeradas salvo la portada | Todas las páginas desde la 2 | Cumplido |
| Diagramas con herramienta de modelado | `diagramas/*.drawio`, abribles en draw.io | Cumplido |
| Un único PDF | `03-Proyecto-Final-Stock.pdf` | Cumplido |
| Manual accesible desde el sistema | Menú **Ayuda → Manual del sistema** | Cumplido |
| Enfoque orientado a objetos | Documento, apartados 7 y 8 | Cumplido |
| Mayoría en C# | Módulo completo en C# / .NET 10 | Cumplido |
| MariaDB como SGBD | Documento, apartado 6 | Cumplido |
| Patrón MVC | Documento, apartado 8 (con la aclaración de Blazor) | Ver nota |

**Nota sobre MVC.** El módulo aplica la separación modelo-vista-controlador, pero la vista se
implementa con Blazor Server en lugar de vistas Razor tradicionales. El apartado 8.3 explica la
correspondencia y por qué se considera cumplido. Conviene mencionarlo en la defensa oral.

---

## Puntos que la documentación declara como límite

Estos puntos **no** están resueltos y el documento lo dice con claridad, en lugar de inventar
evidencia:

1. **La entrevista de relevamiento no se realizó con una entidad externa.** El documento incluye
   el guion completo de preguntas y respuestas esperadas, y declara la limitación en el apartado 1.
2. **No hay facturación electrónica con ARCA/AFIP.** El comprobante es interno.
3. **No hay acta de aceptación con usuarios ni prueba formal de restauración de respaldos.**

---

## Cómo se generó el documento

El PDF se genera desde HTML con un script de Python. Si hay que cambiar un texto o reemplazar una
captura, no se edita el PDF a mano:

```bash
# 1. Regenerar los diagramas (SVG y drawio)
python tools/generar_diagramas.py

# 2. Convertir los SVG a PNG de alta resolución
powershell -File tools/svg-a-png.ps1

# 3. Construir el PDF final
python tools/construir_documento.py
```

El script de captura (`tools/capturar.mjs`, `tools/recorrer.mjs`) toma las pantallas reales del
sistema cuando está corriendo en `http://localhost:5050/stock`.

---

## Un defecto importante que se detectó y corrigió

Durante la verificación, **la confirmación de venta no funcionaba**. El error era:

```
InvalidOperationException: The configured execution strategy 'MySqlRetryingExecutionStrategy'
does not support user-initiated transactions.
```

La causa era la combinación de `EnableRetryOnFailure(3)` en EF Core con la apertura manual de una
transacción en `InventoryService`. Afectaba a las **dos operaciones críticas** del sistema: crear
una venta y registrar un movimiento de stock.

La corrección está aplicada en
`src/StockSmartRestaurantQR.Infrastructure/Services/InventoryService.cs`, ejecutando la operación
completa dentro de `CreateExecutionStrategy()`. Después del arreglo, la venta se registra
correctamente y el stock se descuenta, como muestran las capturas del manual.
