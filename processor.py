import os
import datetime
import re
try:
    import markdown
except ImportError:
    markdown = None

def markdown_to_html(text):
    """Convierte tablas y texto Markdown a HTML básico con clases específicas."""
    if markdown:
        # Convertir tablas markdown automáticamente
        return markdown.markdown(text, extensions=['tables', 'fenced_code'])
    else:
        # Fallback ultra simple si no hay librería
        text = re.sub(r'\|(.*)\|', r'<table class="evaluation-table">', text, count=1)
        return text.replace('\n', '<br>')

def process_article(draft_path):
    """
    Lee un draft .md, extrae metadatos y genera el HTML final usando el template.
    """
    filename = os.path.basename(draft_path)
    with open(draft_path, "r", encoding="utf-8") as f:
        raw_content = f.read()
    
    # Extraer Título e info básica
    title_match = re.search(r"^# (.*)", raw_content, re.MULTILINE)
    title = title_match.group(1) if title_match else "Sin Título"
    
    # Limpiar el título del contenido para que no aparezca duplicado
    content_clean = raw_content.replace(f"# {title}", "").strip()
    
    # Generar Metadatos
    date = datetime.date.today().strftime("%d %b, %Y")
    description = content_clean[:180].replace("#", "").replace("*", "").strip() + "..."
    category = "Análisis Clínico" # Valor por defecto
    
    # Convertir a HTML
    html_body = markdown_to_html(content_clean)
    
    # Leer Template
    template_path = "assets/post-template.html"
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()
    
    # Reemplazar variables
    final_html = template.replace("{{title}}", title)
    final_html = final_html.replace("{{date}}", date)
    final_html = final_html.replace("{{category}}", category)
    final_html = final_html.replace("{{description}}", description)
    final_html = final_html.replace("{{content}}", html_body)
    
    # Guardar Resultado
    post_filename = filename.replace(".md", "").replace(" ", "-").lower() + ".html"
    output_path = os.path.join("posts", post_filename)
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"SUCCESS: Articulo '{title}' publicado en: {output_path}")
    return output_path

def update_index(posts_metadata):
    """Actualiza la página principal con la lista de artículos."""
    template_path = "assets/index-template.html"
    if not os.path.exists(template_path): return
    
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()
    
    list_html = ""
    # Ordenar por fecha (descendente)
    posts_metadata.sort(key=lambda x: x['date_obj'], reverse=True)
    
    for post in posts_metadata:
        list_html += f"""
        <div class="post-card" style="background: white; padding: 2rem; border-radius: 8px; border-left: 6px solid var(--primary-navy); box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <div style="color: var(--accent-gold); font-size: 0.8rem; font-weight: 700; margin-bottom: 0.5rem;">{post['category'].upper()} | {post['date']}</div>
            <h2 style="margin: 0.5rem 0;"><a href="posts/{post['url']}" style="color: var(--primary-navy); text-decoration: none;">{post['title']}</a></h2>
            <p style="color: #4a5568;">{post['description']}</p>
            <a href="posts/{post['url']}" style="display: inline-block; margin-top: 1rem; color: var(--accent-gold); text-decoration: none; font-weight: 600;">Leer análisis completo →</a>
        </div>
        """
    
    final_index = template.replace("{{posts_list}}", list_html)
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(final_index)
    print("SUCCESS: Index.html actualizado correctamente.")

if __name__ == "__main__":
    if not os.path.exists("drafts"): os.makedirs("drafts")
    if not os.path.exists("posts"): os.makedirs("posts")
    
    drafts = [f for f in os.listdir("drafts") if f.endswith(".md")]
    all_metadata = []
    
    for draft in drafts:
        path = os.path.join("drafts", draft)
        post_url = process_article(path)
        # Extraer metadatos para el index
        with open(path, "r", encoding="utf-8") as f: content = f.read()
        title_search = re.search(r"^# (.*)", content, re.MULTILINE)
        title = title_search.group(1) if title_search else draft
        all_metadata.append({
            'title': title,
            'url': os.path.basename(post_url),
            'date': datetime.date.today().strftime("%d %b, %Y"),
            'date_obj': datetime.date.today(),
            'category': "Análisis",
            'description': content[:150].replace("#", "").strip() + "..."
        })
    
    if all_metadata:
        update_index(all_metadata)

