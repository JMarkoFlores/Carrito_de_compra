from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from io import BytesIO


def generate_operational_report(pedidos, fecha_inicio, fecha_fin):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter))
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=16, alignment=1)
    story.append(Paragraph("Reporte Operacional de Pedidos", title_style))
    story.append(Paragraph(
        f"Período: {fecha_inicio.strftime('%d/%m/%Y')} - {fecha_fin.strftime('%d/%m/%Y')}",
        styles['Normal']
    ))
    story.append(Spacer(1, 0.2 * inch))

    data = [["ID Pedido", "Fecha", "Usuario", "Total", "Items"]]
    for p in pedidos:
        items_str = ", ".join([f"{item.producto.nombre} x{item.cantidad}" for item in p.items])
        data.append([
            str(p.id),
            p.fecha.strftime("%d/%m/%Y %H:%M"),
            p.usuario.nombre or p.usuario.email,
            f"${p.total:.2f}",
            items_str[:100]
        ])

    table = Table(data, colWidths=[60, 100, 100, 80, 300])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
    ]))
    story.append(table)
    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_management_report(metricas, estadisticas, evolucion):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=16, alignment=1)
    story.append(Paragraph("Reporte de Gestión - KPIs", title_style))
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("<b>Métricas Clave</b>", styles['Heading2']))
    story.append(Paragraph(f"Ventas del día: ${metricas['ventas_hoy']:.2f}", styles['Normal']))
    if metricas['producto_mas_vendido']:
        story.append(Paragraph(
            f"Producto más vendido: {metricas['producto_mas_vendido']['nombre']} "
            f"(cantidad: {metricas['producto_mas_vendido']['total_vendido']})",
            styles['Normal']
        ))
    story.append(Paragraph(f"Ingresos totales: ${metricas['ingresos_totales']:.2f}", styles['Normal']))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("<b>Estadísticas Descriptivas</b>", styles['Heading2']))
    story.append(Paragraph(
        f"Promedio de compra por usuario: ${estadisticas['promedio_compra_por_usuario']:.2f}",
        styles['Normal']
    ))
    story.append(Paragraph("Distribución por categorías:", styles['Normal']))
    for cat, cant in estadisticas['distribucion_categorias'].items():
        story.append(Paragraph(f"  - {cat}: {cant} unidades", styles['Normal']))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("<b>Evolución de Ventas (últimos 30 días)</b>", styles['Heading2']))
    data = [["Fecha", "Total Ventas"]]
    for item in evolucion:
        data.append([item['fecha'], f"${item['total']:.2f}"])

    table = Table(data, colWidths=[100, 100])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(table)
    doc.build(story)
    buffer.seek(0)
    return buffer
