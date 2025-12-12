import flet as ft
from datetime import datetime, date
from database import (
    listar_categorias,
    crear_categoria,
    eliminar_categoria,
    listar_transacciones,
    crear_transaccion,
    eliminar_transaccion,
    listar_alertas,
    resumen_periodo,
    crear_alerta,
)
from validators import validar_monto, validar_texto, validar_fecha
from ui.components import (
    mostrar_error,
    mostrar_exito,
    confirmar_accion,
    crear_tarjeta_metrica,
    crear_boton_exportar,
    DatePickerField,
    formatear_moneda,
    formatear_numero,
    MoneyInputField,
)
from reports import exportar_excel, exportar_pdf, generar_grafico_matplotlib
import os

# Importar funciones de actualización
try:
    from database import actualizar_categoria, actualizar_transaccion
except ImportError:
    # Si no existen, las definimos aquí temporalmente
    def actualizar_categoria(id_, nombre, presupuesto=None):
        from database import get_conn
        conn = get_conn()
        c = conn.cursor()
        c.execute("UPDATE categorias SET nombre = ?, presupuesto = ? WHERE id = ?", (nombre, presupuesto, id_))
        conn.commit()
        conn.close()


    def actualizar_transaccion(id_, tipo, monto, fecha, descripcion, categoria_id=None):
        from database import get_conn
        conn = get_conn()
        c = conn.cursor()
        c.execute(
            "UPDATE transacciones SET tipo = ?, monto = ?, fecha = ?, descripcion = ?, categoria_id = ? WHERE id = ?",
            (tipo, monto, fecha, descripcion, categoria_id, id_)
        )
        conn.commit()
        conn.close()


# ==========================================
#   DASHBOARD
# ==========================================
def dashboard_view(page: ft.Page):
    hoy = date.today()
    inicio_mes = hoy.replace(day=1).isoformat()
    fin_mes = hoy.isoformat()

    resumen = resumen_periodo(inicio_mes, fin_mes)
    # Asegurar que los valores sean números flotantes
    ingresos = float(resumen["totales"].get("ingreso", 0) or 0)
    gastos = float(resumen["totales"].get("gasto", 0) or 0)
    saldo = ingresos - gastos

    metricas = ft.Row(
        [
            crear_tarjeta_metrica("💰 Ingresos", formatear_moneda(ingresos), ft.Icons.ARROW_UPWARD, ft.Colors.GREEN),
            crear_tarjeta_metrica("💸 Gastos", formatear_moneda(gastos), ft.Icons.ARROW_DOWNWARD, ft.Colors.RED),
            crear_tarjeta_metrica("💳 Saldo", formatear_moneda(saldo), ft.Icons.ACCOUNT_BALANCE_WALLET,
                                  ft.Colors.BLUE if saldo >= 0 else ft.Colors.ORANGE),
        ],
        wrap=True,
        spacing=20,
    )

    max_valor = max(float(ingresos), float(gastos), 100)

    bar_chart = ft.BarChart(
        bar_groups=[
            ft.BarChartGroup(
                x=0,
                bar_rods=[
                    ft.BarChartRod(from_y=0, to_y=ingresos, color=ft.Colors.GREEN, width=40, tooltip=formatear_moneda(ingresos),
                                   border_radius=5)],
            ),
            ft.BarChartGroup(
                x=1,
                bar_rods=[ft.BarChartRod(from_y=0, to_y=gastos, color=ft.Colors.RED, width=40, tooltip=formatear_moneda(gastos),
                                         border_radius=5)],
            ),
        ],
        bottom_axis=ft.ChartAxis(
            labels=[
                ft.ChartAxisLabel(value=0, label=ft.Container(ft.Text("Ingresos"), padding=10)),
                ft.ChartAxisLabel(value=1, label=ft.Container(ft.Text("Gastos"), padding=10)),
            ],
            labels_size=60,
        ),
        left_axis=ft.ChartAxis(labels_size=50, title=ft.Text("Monto ($)"), title_size=40),
        horizontal_grid_lines=ft.ChartGridLines(
            interval=max_valor / 5 if max_valor > 0 else 20,
            color=ft.Colors.with_opacity(0.2, ft.Colors.ON_SURFACE),
            width=1,
        ),
        max_y=max_valor * 1.2,
        interactive=True,
        expand=True,
    )

    pie_data = []
    colores = [ft.Colors.BLUE_400, ft.Colors.RED_400, ft.Colors.GREEN_400, ft.Colors.ORANGE_400, ft.Colors.PURPLE_400,
               ft.Colors.PINK_400]

    for idx, (cat, total) in enumerate(resumen["por_categoria"].items()):
        if total and float(total) > 0:
            total_float = float(total)
            pie_data.append(
                ft.PieChartSection(value=total_float, title=f"{cat}\n{formatear_moneda(total_float)}", color=colores[idx % len(colores)],
                                   radius=100))

    pie_chart = ft.PieChart(
        sections=pie_data if pie_data else [ft.PieChartSection(100, title="Sin datos", color=ft.Colors.GREY_400)],
        sections_space=2,
        center_space_radius=40,
        expand=True,
    )

    transacciones = listar_transacciones()[:5]

    tabla_recientes = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Fecha", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Tipo", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Monto", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Categoría", weight=ft.FontWeight.BOLD)),
        ],
        rows=[
            ft.DataRow(cells=[
                ft.DataCell(ft.Text(t["fecha"])),
                ft.DataCell(
                    ft.Text(t["tipo"].upper(), color=ft.Colors.GREEN if t["tipo"] == "ingreso" else ft.Colors.RED,
                            weight=ft.FontWeight.BOLD)),
                ft.DataCell(ft.Text(formatear_moneda(float(t['monto']) if t['monto'] else 0))),
                ft.DataCell(ft.Text(t["categoria_nombre"] or "Sin cat.")),
            ]) for t in transacciones
        ],
        border=ft.border.all(1, ft.Colors.GREY_400),
        border_radius=10,
    )

    def generar_grafico_avanzado(e):
        try:
            archivo = generar_grafico_matplotlib("lineas", "tendencia_financiera.png")
            mostrar_exito(page, f"Gráfico generado: {archivo}")
            os.system(f'start {archivo}' if os.name == 'nt' else f'open {archivo}')
        except Exception as ex:
            mostrar_error(page, f"Error: {str(ex)}")

    return ft.Column([
        ft.Text("📊 Dashboard", size=28, weight=ft.FontWeight.BOLD),
        ft.Divider(height=2, thickness=2),
        metricas,
        ft.Divider(),
        ft.Text("Ingresos vs Gastos (Mes Actual)", size=18, weight=ft.FontWeight.BOLD),
        ft.Container(content=bar_chart, height=300, padding=10, border=ft.border.all(1, ft.Colors.GREY_300),
                     border_radius=10),
        ft.Divider(),
        ft.Text("Distribución de Gastos", size=18, weight=ft.FontWeight.BOLD),
        ft.Container(content=pie_chart, height=300, padding=10, border=ft.border.all(1, ft.Colors.GREY_300),
                     border_radius=10),
        ft.Divider(),
        ft.ElevatedButton("📈 Análisis Avanzado", icon=ft.Icons.ANALYTICS, on_click=generar_grafico_avanzado,
                          bgcolor=ft.Colors.PURPLE_700, color=ft.Colors.WHITE),
        ft.Divider(),
        ft.Text("🕒 Últimas Transacciones", size=18, weight=ft.FontWeight.BOLD),
        tabla_recientes,
    ], scroll=ft.ScrollMode.AUTO, spacing=10)


# ==========================================
#   TRANSACCIONES
# ==========================================
def transacciones_view(page: ft.Page):
    tipo_dropdown = ft.Dropdown(label="Tipo", options=[ft.dropdown.Option("ingreso", "💰 Ingreso"),
                                                       ft.dropdown.Option("gasto", "💸 Gasto")], width=150)
    monto_field = MoneyInputField("Monto", width=150)
    fecha_picker = DatePickerField(page, "Fecha", datetime.now().strftime("%Y-%m-%d"))
    descripcion_field = ft.TextField(label="Descripción", width=300)

    def get_categorias_dropdown():
        categorias = listar_categorias()
        return ft.Dropdown(label="Categoría (opcional)",
                           options=[ft.dropdown.Option(str(c["id"]), c["nombre"]) for c in categorias], width=200)

    categoria_dropdown = get_categorias_dropdown()
    tabla_container = ft.Column()

    filtro_tipo = ft.Dropdown(label="Filtrar tipo",
                              options=[ft.dropdown.Option("todos", "Todos"), ft.dropdown.Option("ingreso", "Ingresos"),
                                       ft.dropdown.Option("gasto", "Gastos")], value="todos", width=150)
    filtro_categoria = ft.Dropdown(label="Filtrar categoría", options=[ft.dropdown.Option("todos", "Todas")] + [
        ft.dropdown.Option(str(c["id"]), c["nombre"]) for c in listar_categorias()], value="todos", width=200)
    busqueda_field = ft.TextField(label="Buscar", width=250, suffix_icon=ft.Icons.SEARCH)

    def refresh_tabla():
        transacciones = listar_transacciones()

        tipo_filtro = filtro_tipo.value
        cat_filtro = filtro_categoria.value
        busqueda = (busqueda_field.value or "").lower()

        if tipo_filtro != "todos":
            transacciones = [t for t in transacciones if t["tipo"] == tipo_filtro]
        if cat_filtro != "todos":
            transacciones = [t for t in transacciones if str(t["categoria_id"]) == cat_filtro]
        if busqueda:
            transacciones = [t for t in transacciones if busqueda in (t["descripcion"] or "").lower()]

        def crear_acciones(t):
            return ft.Row([
                ft.IconButton(icon=ft.Icons.EDIT, icon_color=ft.Colors.BLUE, tooltip="Editar",
                              on_click=lambda e, trans=t: editar_trans(trans)),
                ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED, tooltip="Eliminar",
                              on_click=lambda e, tid=t["id"]: eliminar_trans(tid)),
            ], spacing=0)

        tabla_container.controls = [
            ft.DataTable(
                columns=[
                    ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Fecha", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Tipo", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Monto", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Categoría", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Descripción", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Acciones", weight=ft.FontWeight.BOLD)),
                ],
                rows=[
                    ft.DataRow(cells=[
                        ft.DataCell(ft.Text(str(t["id"]))),
                        ft.DataCell(ft.Text(t["fecha"])),
                        ft.DataCell(ft.Text(t["tipo"].upper(),
                                            color=ft.Colors.GREEN if t["tipo"] == "ingreso" else ft.Colors.RED,
                                            weight=ft.FontWeight.BOLD)),
                        ft.DataCell(ft.Text(formatear_moneda(t['monto']))),
                        ft.DataCell(ft.Text(t["categoria_nombre"] or "Sin cat.")),
                        ft.DataCell(ft.Text((t["descripcion"] or "")[:30])),
                        ft.DataCell(crear_acciones(t)),
                    ]) for t in transacciones
                ],
                border=ft.border.all(1, ft.Colors.GREY_400),
                border_radius=10,
            )
        ]
        page.update()

    def crear_trans(e):
        if not tipo_dropdown.value:
            mostrar_error(page, "Seleccione un tipo")
            return

        ok, msg = validar_monto(monto_field.value)
        if not ok:
            mostrar_error(page, msg)
            return

        ok2, msg2 = validar_fecha(fecha_picker.value)
        if not ok2:
            mostrar_error(page, msg2)
            return

        cat_id = int(categoria_dropdown.value) if categoria_dropdown.value else None

        def confirmar():
            crear_transaccion(tipo=tipo_dropdown.value, monto=float(monto_field.value), fecha=fecha_picker.value,
                              descripcion=descripcion_field.value, categoria_id=cat_id)

            if cat_id and tipo_dropdown.value == "gasto":
                verificar_presupuesto(cat_id)

            tipo_dropdown.value = None
            monto_field.value = ""
            descripcion_field.value = ""
            categoria_dropdown.value = None
            refresh_tabla()
            mostrar_exito(page, "Transacción creada")

        confirmar_accion(page, "¿Crear transacción?", confirmar)

    def editar_trans(trans):
        """Abre diálogo para editar transacción"""
        edit_tipo = ft.Dropdown(label="Tipo", value=trans["tipo"], options=[ft.dropdown.Option("ingreso", "💰 Ingreso"),
                                                                            ft.dropdown.Option("gasto", "💸 Gasto")],
                                width=150)
        edit_monto = MoneyInputField("Monto", width=150, value=formatear_numero(trans["monto"]))
        edit_fecha = ft.TextField(label="Fecha", value=trans["fecha"], width=150)
        edit_desc = ft.TextField(label="Descripción", value=trans["descripcion"] or "", width=300)
        edit_cat = ft.Dropdown(label="Categoría", value=str(trans["categoria_id"]) if trans["categoria_id"] else None,
                               options=[ft.dropdown.Option(str(c["id"]), c["nombre"]) for c in listar_categorias()],
                               width=200)

        def guardar_cambios(e):
            actualizar_transaccion(trans["id"], edit_tipo.value, float(edit_monto.value), edit_fecha.value,
                                   edit_desc.value, int(edit_cat.value) if edit_cat.value else None)
            page.close(dlg_edit)
            refresh_tabla()
            mostrar_exito(page, "Transacción actualizada")

        def cerrar(e):
            page.close(dlg_edit)

        dlg_edit = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"Editar Transacción #{trans['id']}"),
            content=ft.Column([edit_tipo, edit_monto.get_control(), edit_fecha, edit_cat, edit_desc], tight=True, height=300),
            actions=[ft.TextButton("Cancelar", on_click=cerrar),
                     ft.ElevatedButton("Guardar", on_click=guardar_cambios)],
        )
        page.open(dlg_edit)

    def verificar_presupuesto(cat_id):
        categorias = listar_categorias()
        categoria = next((c for c in categorias if c["id"] == cat_id), None)
        if not categoria or not categoria["presupuesto"]:
            return
        hoy = date.today()
        inicio_mes = hoy.replace(day=1).isoformat()
        transacciones = listar_transacciones()
        gastos_cat = sum(t["monto"] for t in transacciones if
                         t["categoria_id"] == cat_id and t["tipo"] == "gasto" and t["fecha"] >= inicio_mes)
        presupuesto = categoria["presupuesto"]
        porcentaje = (gastos_cat / presupuesto) * 100
        if porcentaje >= 100:
            crear_alerta(cat_id, f"¡Presupuesto excedido! {formatear_moneda(gastos_cat)} de {formatear_moneda(presupuesto)}")
        elif porcentaje >= 80:
            crear_alerta(cat_id, f"⚠️ Alerta: {formatear_numero(porcentaje, 1)}% usado")

    def eliminar_trans(tid):
        def confirmar():
            eliminar_transaccion(tid)
            refresh_tabla()
            mostrar_exito(page, "Transacción eliminada")

        confirmar_accion(page, "¿Eliminar transacción?", confirmar)

    filtro_tipo.on_change = lambda e: refresh_tabla()
    filtro_categoria.on_change = lambda e: refresh_tabla()
    busqueda_field.on_change = lambda e: refresh_tabla()

    def exportar_excel_handler(e):
        try:
            nombre = f"transacciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            exportar_excel(nombre)
            mostrar_exito(page, f"Exportado: {nombre}")
            os.system(f'start {nombre}' if os.name == 'nt' else f'open {nombre}')
        except Exception as ex:
            mostrar_error(page, str(ex))

    def exportar_pdf_handler(e):
        try:
            nombre = f"reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            exportar_pdf(nombre)
            mostrar_exito(page, f"Exportado: {nombre}")
            os.system(f'start {nombre}' if os.name == 'nt' else f'open {nombre}')
        except Exception as ex:
            mostrar_error(page, str(ex))

    refresh_tabla()

    return ft.Column([
        ft.Text("💳 Transacciones", size=28, weight=ft.FontWeight.BOLD),
        ft.Divider(height=2, thickness=2),
        ft.Container(
            content=ft.Column([
                ft.Text("➕ Nueva Transacción", size=18, weight=ft.FontWeight.BOLD),
                ft.Row([tipo_dropdown, monto_field.get_control(), fecha_picker.get_control(), categoria_dropdown], wrap=True,
                       spacing=10),
                ft.Row([descripcion_field,
                        ft.ElevatedButton("Crear", icon=ft.Icons.ADD, on_click=crear_trans, bgcolor=ft.Colors.GREEN_700,
                                          color=ft.Colors.WHITE)], spacing=10),
            ]),
            padding=15,
            border=ft.border.all(2, ft.Colors.BLUE_200),
            border_radius=10,
        ),
        ft.Divider(),
        ft.Text("🔍 Filtros", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([filtro_tipo, filtro_categoria, busqueda_field], wrap=True, spacing=10),
        ft.Divider(),
        ft.Row([
            crear_boton_exportar("📊 Excel", ft.Icons.TABLE_CHART, exportar_excel_handler),
            crear_boton_exportar("📄 PDF", ft.Icons.PICTURE_AS_PDF, exportar_pdf_handler),
        ], spacing=10),
        ft.Divider(),
        tabla_container,
    ], scroll=ft.ScrollMode.AUTO, spacing=10)


# ==========================================
#   CATEGORÍAS
# ==========================================
def categorias_view(page: ft.Page):
    name = ft.TextField(label="Nombre", width=250)
    presup = MoneyInputField("Presupuesto", width=200)
    lista = ft.Column()

    def refresh_list():
        rows = listar_categorias()

        def crear_acciones(r):
            return ft.Row([
                ft.IconButton(icon=ft.Icons.EDIT, icon_color=ft.Colors.BLUE, tooltip="Editar",
                              on_click=lambda e, cat=r: editar_cat(cat)),
                ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED, tooltip="Eliminar",
                              on_click=lambda e, rid=r["id"]: eliminar_cat(rid)),
            ], spacing=0)

        lista.controls = [
            ft.Card(
                content=ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.CATEGORY, color=ft.Colors.BLUE, size=30),
                        ft.Column([
                            ft.Text(r["nombre"], size=16, weight=ft.FontWeight.BOLD),
                            ft.Text(f"Presupuesto: {formatear_moneda(r['presupuesto'])}" if r["presupuesto"] else "Sin presupuesto",
                                    size=12, color=ft.Colors.GREY_700),
                        ], spacing=2, expand=True),
                        crear_acciones(r),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    padding=15,
                ),
                elevation=2,
            ) for r in rows
        ]
        page.update()

    def crear(e):
        ok, msg = validar_texto(name.value or "", 1, 100)
        if not ok:
            mostrar_error(page, msg)
            return
        pres = None
        if (presup.value or "").strip():
            ok2, msg2 = validar_monto(presup.value)
            if not ok2:
                mostrar_error(page, msg2)
                return
            pres = float(presup.value)

        def confirmar():
            crear_categoria(name.value, pres)
            name.value = ""
            presup.value = ""
            refresh_list()
            mostrar_exito(page, "Categoría creada")

        confirmar_accion(page, f"¿Crear '{name.value}'?", confirmar)

    def editar_cat(cat):
        """Abre diálogo para editar categoría"""
        edit_name = ft.TextField(label="Nombre", value=cat["nombre"], width=250)
        edit_presup = MoneyInputField("Presupuesto", width=200, value=formatear_numero(cat["presupuesto"]) if cat["presupuesto"] else "")

        def guardar_cambios(e):
            pres = float(edit_presup.value) if edit_presup.value.strip() else None
            actualizar_categoria(cat["id"], edit_name.value, pres)
            page.close(dlg_edit)
            refresh_list()
            mostrar_exito(page, "Categoría actualizada")

        def cerrar(e):
            page.close(dlg_edit)

        dlg_edit = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"Editar Categoría"),
            content=ft.Column([edit_name, edit_presup.get_control()], tight=True),
            actions=[ft.TextButton("Cancelar", on_click=cerrar),
                     ft.ElevatedButton("Guardar", on_click=guardar_cambios)],
        )
        page.open(dlg_edit)

    def eliminar_cat(rid):
        def confirmar():
            eliminar_categoria(rid)
            refresh_list()
            mostrar_exito(page, "Categoría eliminada")

        confirmar_accion(page, "¿Eliminar categoría?", confirmar)

    refresh_list()

    return ft.Column([
        ft.Text("📂 Categorías", size=28, weight=ft.FontWeight.BOLD),
        ft.Divider(height=2, thickness=2),
        ft.Container(
            content=ft.Column([
                ft.Text("➕ Nueva Categoría", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([name, presup.get_control(),
                        ft.ElevatedButton("Crear", icon=ft.Icons.ADD, on_click=crear, bgcolor=ft.Colors.BLUE_700,
                                          color=ft.Colors.WHITE)], wrap=True, spacing=10),
            ]),
            padding=15,
            border=ft.border.all(2, ft.Colors.BLUE_200),
            border_radius=10,
        ),
        ft.Divider(),
        ft.Text("📋 Lista", size=18, weight=ft.FontWeight.BOLD),
        lista
    ], scroll=ft.ScrollMode.AUTO, spacing=10)


# ==========================================
#   ALERTAS
# ==========================================
def alertas_view(page: ft.Page):
    lista = ft.Column()

    def refresh():
        rows = listar_alertas()
        if not rows:
            lista.controls = [
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.CHECK_CIRCLE, color=ft.Colors.GREEN, size=60),
                        ft.Text("¡Sin alertas!", size=18, weight=ft.FontWeight.BOLD),
                        ft.Text("Todo está bajo control", size=14, color=ft.Colors.GREY_600),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
                    padding=40,
                    alignment=ft.alignment.center,
                )
            ]
        else:
            lista.controls = [
                ft.Card(
                    content=ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.Icons.WARNING_AMBER if "80%" in r['mensaje'] else ft.Icons.ERROR,
                                    color=ft.Colors.ORANGE_700 if "80%" in r['mensaje'] else ft.Colors.RED_700,
                                    size=35),
                            ft.Column([
                                ft.Text(r['categoria_nombre'] or 'Sin categoría', size=16, weight=ft.FontWeight.BOLD),
                                ft.Text(r['mensaje'], size=13),
                                ft.Text(r['fecha'], size=11, color=ft.Colors.GREY_600),
                            ], spacing=3, expand=True),
                        ], spacing=15),
                        padding=15,
                    ),
                    color=ft.Colors.ORANGE_50 if "80%" in r['mensaje'] else ft.Colors.RED_50,
                    elevation=3,
                ) for r in rows
            ]
        page.update()

    refresh()

    return ft.Column([
        ft.Text("🔔 Alertas", size=28, weight=ft.FontWeight.BOLD),
        ft.Divider(height=2, thickness=2),
        ft.Container(
            content=ft.Text("Alertas de presupuestos", size=14, color=ft.Colors.BLACK,
                            text_align=ft.TextAlign.CENTER),
            padding=10,
            bgcolor=ft.Colors.BLUE_50,
            border_radius=10,
        ),
        ft.Divider(),
        lista
    ], scroll=ft.ScrollMode.AUTO, spacing=10)