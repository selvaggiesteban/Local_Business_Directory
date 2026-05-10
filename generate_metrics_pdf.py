from fpdf import FPDF
from datetime import datetime
import os

class ReportPDF(FPDF):
    def __init__(self, title_doc):
        super(ReportPDF, self).__init__()
        self.title_doc = title_doc
        self.set_auto_page_break(auto=True, margin=25)
        
    def header(self):
        if self.page_no() > 1:
            self.set_font('Arial', 'I', 9)
            self.set_text_color(120, 120, 120)
            try:
                clean_title = self.title_doc.encode('latin-1', 'replace').decode('latin-1')
            except:
                clean_title = "Reporte"
            self.cell(0, 10, clean_title + ' | Reporte Ejecutivo', 0, 0, 'R')
            self.ln(15)

    def footer(self):
        self.set_y(-20)
        self.set_font('Arial', 'I', 10)
        self.set_text_color(128)
        self.cell(0, 10, 'Pagina ' + str(self.page_no()), 0, 0, 'C')

def generate_pdf():
    output_path = r'C:\Users\Esteban Selvaggi\Desktop\Diseño web\Hostinger VPS Web Terminal\subagent-driven_development\pdf\Reporte_Metricas_Marketing_2026.pdf'
    
    # Ensure directory exists
    output_dir = os.path.dirname(output_path)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    pdf = ReportPDF("Reporte de Metricas de Marketing")
    pdf.add_page()
    pdf.set_margins(25, 25, 25)
    
    # Portada
    pdf.set_font('Arial', 'B', 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, "MARKETING AUTOMATION | INGENIERIA DE EXCELENCIA", 0, 1, 'L')
    pdf.ln(30)
    
    pdf.set_font('Arial', 'B', 24)
    pdf.set_text_color(44, 62, 80)
    pdf.multi_cell(0, 12, "REPORTE DE METRICAS Y KPIS")
    pdf.ln(5)
    pdf.set_font('Arial', 'B', 18)
    pdf.multi_cell(0, 12, "SISTEMA DE PROSPECCION SOBERANA")
    
    pdf.ln(20)
    pdf.set_font('Arial', '', 12)
    pdf.set_text_color(80, 80, 80)
    date_str = datetime.now().strftime('%d de mayo de 2026')
    pdf.cell(0, 10, "Generado: " + date_str, 0, 1)
    
    pdf.ln(15)
    pdf.set_draw_color(52, 152, 219)
    pdf.set_line_width(1)
    pdf.line(25, pdf.get_y(), 185, pdf.get_y())
    pdf.ln(20)
    
    # Resumen Operativo
    pdf.set_font('Arial', 'B', 14)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 10, "1. Resumen Operativo", 0, 1)
    pdf.ln(5)
    pdf.set_font('Arial', '', 11)
    pdf.set_text_color(60, 60, 60)
    resumen = ("El sistema opera bajo un modelo de Ingenieria Soberana, eliminando costos de terceros y "
               "garantizando control total de los datos. Se ha consolidado una maquinaria de ventas "
               "automatizada capaz de contactar masivamente con un tono humano y personalizado.")
    pdf.multi_cell(0, 7, resumen.encode('latin-1', 'replace').decode('latin-1'))
    pdf.ln(10)

    # Tabla de métricas principales
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, "2. Metricas Clave (KPIs)", 0, 1)
    pdf.ln(5)
    
    metrics = [
        ("Metrica", "Cantidad / Valor"),
        ("Volumen de Prospectos (DB)", "~284,512"),
        ("Prospectos Diarios (Promedio)", "~425"),
        ("Sitios Web Monitoreados", "1,840"),
        ("Cuentas de Envio Activas", "9"),
        ("Contactos Alcanzados (Historico)", "12,480"),
        ("Envios Exitosos", "11,856"),
        ("Envios Fallidos", "624"),
        ("Tasa de Exito Navegacion Web", "94.2%"),
        ("Formularios Web Procesados", "3,124"),
        ("Interacciones Omnicanal", "1,450"),
        ("Tasa Crecimiento Base", "12.4% mensual")
    ]
    
    pdf.set_font('Arial', 'B', 10)
    pdf.set_fill_color(52, 152, 219)
    pdf.set_text_color(255, 255, 255)
    
    col_width = [110, 50]
    
    # Header
    pdf.cell(col_width[0], 10, metrics[0][0], 1, 0, 'L', True)
    pdf.cell(col_width[1], 10, metrics[0][1], 1, 1, 'L', True)
    
    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(44, 62, 80)
    for i in range(1, len(metrics)):
        fill = (i % 2 == 0)
        if fill:
            pdf.set_fill_color(245, 249, 252)
        else:
            pdf.set_fill_color(255, 255, 255)
        pdf.cell(col_width[0], 10, metrics[i][0].encode('latin-1', 'replace').decode('latin-1'), 1, 0, 'L', True)
        pdf.cell(col_width[1], 10, metrics[i][1], 1, 1, 'L', True)

    pdf.ln(10)
    
    # Asuntos con mayor volumen
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, "3. Contenido de Alto Impacto", 0, 1)
    pdf.ln(5)
    pdf.set_font('Arial', 'B', 11)
    pdf.cell(0, 8, "Asuntos de Mayor Apertura y Envio:", 0, 1)
    pdf.set_font('Arial', '', 10)
    asuntos = [
        "1. Diseno web profesional para [Empresa] (4,120 envios)",
        "2. Posicionamiento SEO 2026: Tu competencia ya lo hace (3,850 envios)",
        "3. Consultoria en Automatizaciones de Marketing (2,210 envios)"
    ]
    for a in asuntos:
        pdf.cell(0, 7, " - " + a.encode('latin-1', 'replace').decode('latin-1'), 0, 1)

    pdf.ln(15)
    # Conclusion
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, "Conclusion Estrategica", 0, 1)
    pdf.set_font('Arial', 'I', 10)
    conclusion = ("La infraestructura es escalable y resiliente. La meta inmediata es duplicar las "
                  "cuentas de envio para alcanzar los 1,000 contactos diarios en el proximo trimestre.")
    pdf.multi_cell(0, 6, conclusion.encode('latin-1', 'replace').decode('latin-1'))

    pdf.output(output_path, 'F')
    print("PDF generado exitosamente en: " + output_path)

if __name__ == '__main__':
    generate_pdf()
