import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.chart import BarChart, PieChart, Reference
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib

matplotlib.use('Agg')  # Backend sin GUI
from database import listar_transacciones, resumen_periodo
import io
import os


def exportar_excel(nombre_archivo: str, fecha_desde: str = None, fecha_hasta: str = None):
    """
    Exporta el historial de transacciones a Excel con pandas y gráficos.
    """
    # Obtener transacciones
    transacciones = listar_transacciones()

    # Convertir a DataFrame
    data = []
    for t in transacciones:
        # Filtrar por fechas si se proporcionan
        if fecha_desde and t["fecha"] < fecha_desde:
            continue
        if fecha_hasta and t["fecha"] > fecha_hasta:
            continue

        data.append({
            "ID": t["id"],
            "Tipo": t["tipo"].upper(),
            "Monto": t["monto"],
            "Fecha": t["fecha"],
            "Categoría": t["categoria_nombre"] or "Sin categoría",
            "Descripción": t["descripcion"] or ""
        })

    df = pd.DataFrame(data)

    # Crear archivo Excel
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Transacciones"

    # Escribir datos con pandas
    for r_idx, row in enumerate(df.itertuples(index=False), start=1):
        for c_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)

            # Estilo para encabezados
            if r_idx == 1:
                cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                cell.font = Font(bold=True, color="FFFFFF")
                cell.alignment = Alignment(horizontal="center")

            # Colorear según tipo
            if r_idx > 1 and c_idx == 2:  # Columna Tipo
                if value == "INGRESO":
                    cell.font = Font(color="008000", bold=True)
                else:
                    cell.font = Font(color="FF0000", bold=True)

            if r_idx > 1 and c_idx == 3:  # Columna Monto
                tipo_cell = ws.cell(row=r_idx, column=2)
                if tipo_cell.value == "INGRESO":
                    cell.font = Font(color="008000")
                else:
                    cell.font = Font(color="FF0000")

    # Ajustar anchos
    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 12
    ws.column_dimensions['C'].width = 12
    ws.column_dimensions['D'].width = 12
    ws.column_dimensions['E'].width = 20
    ws.column_dimensions['F'].width = 40

    # Hoja de resumen con pandas
    ws_resumen = wb.create_sheet("Resumen")

    if fecha_desde and fecha_hasta:
        resumen = resumen_periodo(fecha_desde, fecha_hasta)
    else:
        resumen = resumen_periodo("2020-01-01", "2030-12-31")

    ws_resumen.append(["Resumen Financiero"])
    ws_resumen.cell(1, 1).font = Font(size=16, bold=True)
    ws_resumen.append([])

    # Resumen por tipo
    ws_resumen.append(["Tipo", "Total"])
    for tipo, total in resumen["totales"].items():
        ws_resumen.append([tipo.capitalize(), total])

    # Agregar gráfico de barras
    chart = BarChart()
    chart.title = "Ingresos vs Gastos"
    chart.x_axis.title = "Tipo"
    chart.y_axis.title = "Monto ($)"

    data_ref = Reference(ws_resumen, min_col=2, min_row=3, max_row=3 + len(resumen["totales"]))
    cats_ref = Reference(ws_resumen, min_col=1, min_row=4, max_row=3 + len(resumen["totales"]))
    chart.add_data(data_ref, titles_from_data=False)
    chart.set_categories(cats_ref)
    ws_resumen.add_chart(chart, "E3")

    ws_resumen.append([])
    ws_resumen.append(["Categoría", "Total"])
    for cat, total in resumen["por_categoria"].items():
        ws_resumen.append([cat, total])

    # Agregar gráfico circular
    pie = PieChart()
    pie.title = "Gastos por Categoría"

    labels = Reference(ws_resumen, min_col=1, min_row=8, max_row=7 + len(resumen["por_categoria"]))
    data_pie = Reference(ws_resumen, min_col=2, min_row=7, max_row=7 + len(resumen["por_categoria"]))
    pie.add_data(data_pie, titles_from_data=True)
    pie.set_categories(labels)
    ws_resumen.add_chart(pie, "E15")

    wb.save(nombre_archivo)
    return nombre_archivo


def exportar_pdf(nombre_archivo: str, fecha_desde: str = None, fecha_hasta: str = None):
    """
    Exporta un reporte de transacciones a PDF con gráficos de matplotlib.
    """
    doc = SimpleDocTemplate(nombre_archivo, pagesize=letter)
    elementos = []
    styles = getSampleStyleSheet()

    # Título
    titulo = Paragraph("Reporte de Transacciones", styles['Title'])
    elementos.append(titulo)
    elementos.append(Spacer(1, 12))

    # Fecha del reporte
    fecha_reporte = Paragraph(
        f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        styles['Normal']
    )
    elementos.append(fecha_reporte)
    elementos.append(Spacer(1, 12))

    # Obtener transacciones
    transacciones = listar_transacciones()

    # Filtrar por fechas
    if fecha_desde or fecha_hasta:
        transacciones = [
            t for t in transacciones
            if (not fecha_desde or t["fecha"] >= fecha_desde) and
               (not fecha_hasta or t["fecha"] <= fecha_hasta)
        ]

    # Crear tabla
    data = [["Fecha", "Tipo", "Monto", "Categoría", "Descripción"]]

    for trans in transacciones[:20]:  # Limitar a 20 para que quepa
        data.append([
            trans["fecha"],
            trans["tipo"].upper(),
            f"${trans['monto']:.2f}",
            trans["categoria_nombre"] or "Sin cat.",
            (trans["descripcion"] or "")[:30]
        ])

    tabla = Table(data, colWidths=[80, 60, 70, 100, 180])

    # Estilo de tabla
    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))

    elementos.append(tabla)
    elementos.append(Spacer(1, 20))

    # Resumen con matplotlib
    if fecha_desde and fecha_hasta:
        resumen = resumen_periodo(fecha_desde, fecha_hasta)
    else:
        resumen = resumen_periodo("2020-01-01", "2030-12-31")

    total_ingresos = resumen["totales"].get("ingreso", 0)
    total_gastos = resumen["totales"].get("gasto", 0)
    saldo = total_ingresos - total_gastos

    # Crear gráfico con matplotlib
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

    # Gráfico de barras
    tipos = ['Ingresos', 'Gastos']
    valores = [total_ingresos, total_gastos]
    colores_bar = ['#2ecc71', '#e74c3c']
    ax1.bar(tipos, valores, color=colores_bar)
    ax1.set_title('Ingresos vs Gastos')
    ax1.set_ylabel('Monto ($)')

    # Gráfico circular
    if resumen["por_categoria"]:
        categorias = list(resumen["por_categoria"].keys())
        totales_cat = list(resumen["por_categoria"].values())
        ax2.pie(totales_cat, labels=categorias, autopct='%1.1f%%', startangle=90)
        ax2.set_title('Distribución por Categoría')

    # Guardar gráfico temporalmente
    img_buffer = io.BytesIO()
    plt.tight_layout()
    plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
    img_buffer.seek(0)
    plt.close()

    # Agregar imagen al PDF
    img = Image(img_buffer, width=500, height=200)
    elementos.append(img)
    elementos.append(Spacer(1, 20))

    # Resumen textual
    resumen_texto = Paragraph("<b>Resumen:</b>", styles['Heading2'])
    elementos.append(resumen_texto)
    elementos.append(Paragraph(f"Ingresos: ${total_ingresos:.2f}", styles['Normal']))
    elementos.append(Paragraph(f"Gastos: ${total_gastos:.2f}", styles['Normal']))
    elementos.append(Paragraph(f"<b>Saldo: ${saldo:.2f}</b>", styles['Normal']))

    doc.build(elementos)
    return nombre_archivo


def generar_grafico_matplotlib(tipo: str = "barras", guardar_como: str = "grafico.png"):
    """
    Genera gráficos avanzados con matplotlib para análisis profundo.
    tipo: 'barras', 'lineas', 'pastel'
    """
    transacciones = listar_transacciones()

    # Crear DataFrame
    df = pd.DataFrame([
        {
            "fecha": t["fecha"],
            "tipo": t["tipo"],
            "monto": t["monto"],
            "categoria": t["categoria_nombre"] or "Sin categoría"
        }
        for t in transacciones
    ])

    df['fecha'] = pd.to_datetime(df['fecha'])

    plt.figure(figsize=(12, 6))

    if tipo == "barras":
        # Gráfico de barras por categoría
        gastos = df[df['tipo'] == 'gasto'].groupby('categoria')['monto'].sum().sort_values(ascending=False)
        gastos.plot(kind='bar', color='#e74c3c')
        plt.title('Gastos por Categoría', fontsize=16)
        plt.ylabel('Monto ($)')
        plt.xlabel('Categoría')
        plt.xticks(rotation=45, ha='right')

    elif tipo == "lineas":
        # Tendencia de gastos en el tiempo
        df_sorted = df.sort_values('fecha')
        gastos_tiempo = df_sorted[df_sorted['tipo'] == 'gasto'].set_index('fecha').resample('M')['monto'].sum()
        ingresos_tiempo = df_sorted[df_sorted['tipo'] == 'ingreso'].set_index('fecha').resample('M')['monto'].sum()

        plt.plot(gastos_tiempo.index, gastos_tiempo.values, marker='o', label='Gastos', color='#e74c3c')
        plt.plot(ingresos_tiempo.index, ingresos_tiempo.values, marker='o', label='Ingresos', color='#2ecc71')
        plt.title('Tendencia de Ingresos y Gastos', fontsize=16)
        plt.ylabel('Monto ($)')
        plt.xlabel('Fecha')
        plt.legend()
        plt.grid(True, alpha=0.3)

    elif tipo == "pastel":
        # Distribución de gastos
        gastos = df[df['tipo'] == 'gasto'].groupby('categoria')['monto'].sum()
        plt.pie(gastos, labels=gastos.index, autopct='%1.1f%%', startangle=90)
        plt.title('Distribución de Gastos por Categoría', fontsize=16)

    plt.tight_layout()
    plt.savefig(guardar_como, dpi=150, bbox_inches='tight')
    plt.close()

    return guardar_como