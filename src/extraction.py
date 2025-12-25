import pdfplumber
import os
import json
import re

# FICHIER PDF
pdf_file = "C:\\nlp\\data\\LEGITEXT000006072050.pdf"
output_file = "C:\\nlp\\data\\code_travail_clean.jsonl"

# PARAMÈTRES DE CHUNKING
chunk_size = 800
overlap = 150

# Détection d’un article : exemple "Article L1121-2"
ARTICLE_REGEX = r"(Article\s+[LRD]\d{1,4}-\d+)"

def chunk_text(text, size, overlap):
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + size
        chunk_words = words[start:end]
        chunk_text = " ".join(chunk_words)
        chunks.append(chunk_text)
        start += size - overlap

    return chunks

def clean_text(text):
    return text.replace("\xa0"," ").replace("\n"," ").strip()

# STOCKAGE
articles = []
current_article_title = None
current_article_text = []

with pdfplumber.open(pdf_file) as pdf:
    for page_num, page in enumerate(pdf.pages, start=1):
        text = page.extract_text()

        if not text:
            continue
        
        text = clean_text(text)

        # Trouver les articles dans la page
        splits = re.split(ARTICLE_REGEX, text)

        # Format de splits : ["blabla", "Article L1121-2", "contenu...", "Article L1121-3", "contenu..."]
        i = 0
        while i < len(splits):
            segment = splits[i]

            if re.match(ARTICLE_REGEX, segment):
                # Sauvegarder l’article précédent
                if current_article_title and current_article_text:
                    full_text = " ".join(current_article_text)
                    articles.append((current_article_title, full_text))
                
                current_article_title = segment
                current_article_text = []
                i += 1
            else:
                # Contenu d'article
                if current_article_title:
                    current_article_text.append(segment)
                i += 1

# Ajouter le dernier article
if current_article_title and current_article_text:
    full_text = " ".join(current_article_text)
    articles.append((current_article_title, full_text))

# CHUNKING + SAUVEGARDE
os.makedirs(os.path.dirname(output_file), exist_ok=True)

with open(output_file, "w", encoding="utf-8") as f:
    for idx, (title, text) in enumerate(articles):
        clean = clean_text(text)
        chunks = chunk_text(clean, chunk_size, overlap)

        for j, chunk in enumerate(chunks):
            entry = {
                "id": f"{title}_chunk{j+1}",
                "source_name": title,
                "source_url": "Code du Travail - PDF",
                "text": chunk
            }
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

print(f"Extraction terminée ! {len(articles)} articles récupérés.")