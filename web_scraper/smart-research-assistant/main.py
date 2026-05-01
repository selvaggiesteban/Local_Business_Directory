import os
import re
from src.search_engine import SearchEngine
from src.scraper import Scraper
from src.analyzer import Analyzer
from src.html_generator import HTMLArticleGenerator
from src.pdf_generator import ReportGenerator
from src.local_search import LocalSearch
from typing import List, Dict, Any, Optional

# Configuración
LOCAL_DATA_PATH: str = os.path.join("smart-research-assistant", "data")

def main() -> None:
    """Función principal del asistente de investigación inteligente"""
    print("========================================")
    print("   Smart Research Assistant (SEO Mode)  ")
    print("========================================")
    
    query = input("Introduce la palabra clave objetivo: ").strip()
    if not query:
        return

    # 1. Recopilación de datos
    web_engine = SearchEngine(max_results=10)
    results = web_engine.search(query)
    
    scraper = Scraper()
    full_corpus = ""
    
    print("[*] Construyendo el corpus de contenido...")
    for res in results[:5]:
        data = scraper.fetch_content(res['href'])
        if data:
            full_corpus += data['text'] + " "

    # 2. Inicialización de generadores
    html_gen = HTMLArticleGenerator(main_keyword=query)
    analyzer = Analyzer(language="spanish")
    
    # 3. Implementación de la estructura
    
    # H1
    html_gen.add_h1(f"Guía Completa: {query.title()} (Actualización 2026)")
    
    # Introducción (2 párrafos)
    intro_p1 = analyzer.get_narrative_block(full_corpus[:len(full_corpus)//4], 10)
    intro_p2 = analyzer.get_narrative_block(full_corpus[len(full_corpus)//4:], 10)
    html_gen.add_intro([intro_p1, intro_p2])
    
    # Contenido principal (4 secciones)
    subtopics: List[str] = ["Beneficios Clave", "Análisis Técnico", "Revisión Comparativa", "Perspectiva Futura"]
    
    # Dividir el corpus de forma aproximada
    chunk_size = len(full_corpus) // 5
    for i, topic in enumerate(subtopics):
        chunk = full_corpus[i*chunk_size : (i+1)*chunk_size]
        content = analyzer.get_narrative_block(chunk, 15)
        # Verificación de precios para la sección 3 (índice 2)
        is_pricing = (i == 2)
        html_gen.add_core_section(f"{i+1}. {topic}", content, is_pricing)

    # Preguntas frecuentes (FAQ)
    faqs: Dict[str, str] = {
        f"¿Qué es {query}?": analyzer.get_narrative_block(full_corpus, 5),
        f"¿Cómo funciona {query}?": analyzer.get_narrative_block(full_corpus, 5),
        f"¿Es seguro {query}?": analyzer.get_narrative_block(full_corpus, 5),
        f"¿Cuál es el costo de {query}?": analyzer.get_narrative_block(full_corpus, 5),
        f"¿Cuál es la mejor alternativa a {query}?": analyzer.get_narrative_block(full_corpus, 5)
    }
    html_gen.add_faq(faqs)
    
    # Conclusión
    html_gen.add_conclusion(f"Reflexiones finales sobre {query} y por qué es importante.")
    
    # CTA y Meta
    html_gen.add_cta("https://example.com/contact", "Mi Agencia GBP")
    html_gen.add_metadata(query.lower().replace(" ", "-"), f"La mejor guía de {query}", f"Aprende todo sobre {query}.")

    # Guardar resultados
    base_name = f"SEO_Article_{query.replace(' ', '_')}"
    
    # Guardar HTML (Entregable principal)
    html_filename = os.path.join("smart-research-assistant", "reports", base_name + ".html")
    html_gen.save_html(html_filename)
    
    # Guardar PDF (Representación visual)
    pdf_filename = os.path.join("smart-research-assistant", "reports", base_name + ".pdf")
    
    # Renderizado simple en PDF del contenido de texto HTML
    pdf = ReportGenerator(query, pdf_filename)
    pdf.create_cover_page()
    pdf.add_chapter_title("Renderizado del contenido fuente HTML")
    # Volcamos la estructura de texto sin procesar para cumplimiento con PDF
    pdf.add_narrative_section("Cuerpo completo del artículo", "HTML generado", html_gen.get_full_html())
    pdf.save()

    print("\n[ok] Contenido SEO generado (HTML + PDF)")

if __name__ == "__main__":
    main()
