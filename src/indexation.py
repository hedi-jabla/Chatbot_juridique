import json
import chromadb
from sentence_transformers import SentenceTransformer

# 1️⃣ Charger le modèle d'embeddings
model = SentenceTransformer('all-MiniLM-L6-v2')  # rapide et précis pour du texte court

# 2️⃣ Créer/Connecter la base Chroma
client = chromadb.PersistentClient(path="db")  # dossier pour stocker les vecteurs
collection_name = "legal_articles"

# Supprimer si la collection existe déjà (reconstruction)
if collection_name in [c.name for c in client.list_collections()]:
    client.delete_collection(collection_name)

collection = client.create_collection(name=collection_name)

# 3️⃣ Charger ton fichier JSONL
jsonl_file = "c:/final/data/code_travail_clean.jsonl"

with open(jsonl_file, 'r', encoding='utf-8') as f:
    for line_num, line in enumerate(f, start=1):
        try:
            doc = json.loads(line)
        except json.JSONDecodeError:
            print(f"Ligne {line_num} ignorée : JSON invalide")
            continue

        # Récupérer les champs avec valeurs par défaut si absents
        text = doc.get("text", "").strip()
        source = doc.get("source", f"Unknown Source {line_num}")
        source_name = doc.get("source_name", f"Unknown Source Name {line_num}")
        doc_id = doc.get("id", f"line{line_num}")

        # Ignorer les chunks trop courts
        if len(text.split()) < 10:
            print(f"Ligne {line_num} ignorée : texte trop court")
            continue

        # Créer un vecteur
        embedding = model.encode(text).tolist()

        # Ajouter à la collection Chroma
        collection.add(
            documents=[text],
            metadatas=[{"source": source, "source_name": source_name}],
            ids=[doc_id],
            embeddings=[embedding]
        )

        # Afficher la progression tous les 100 documents
        if line_num % 100 == 0:
            print(f"{line_num} documents indexés...")

print("✅ Index vectoriel créé avec succès !")
