import chromadb
from sentence_transformers import SentenceTransformer
import json

# -------------------------
# 1️⃣ Initialiser le modèle d'embeddings
# -------------------------
model = SentenceTransformer('all-MiniLM-L6-v2')

# -------------------------
# 2️⃣ Créer / connecter la base Chroma
# -------------------------
client = chromadb.PersistentClient(path="db")  # dossier pour stocker les vecteurs
collection_name = "legal_articles"

# Vérifier si la collection existe, sinon créer
if collection_name in [c.name for c in client.list_collections()]:
    collection = client.get_collection(name=collection_name)
else:
    collection = client.create_collection(name=collection_name)

# -------------------------
# 3️⃣ Charger les données JSONL et indexer si la collection est vide
# -------------------------
# On vérifie si la collection est vide pour ne pas recréer à chaque exécution
# -------------------------
# 3️⃣ Charger les données JSONL et indexer si la collection est vide
# -------------------------
# On vérifie si la collection est vide pour ne pas recréer à chaque exécution
if len(collection.get(include=["documents"])["documents"]) == 0:
    jsonl_file = "C:\nlp\data\code_travail_clean.jsonl"

    with open(jsonl_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, start=1):
            try:
                doc = json.loads(line)
            except json.JSONDecodeError:
                print(f"Ligne {line_num} ignorée : JSON invalide")
                continue

            text = doc.get("text", "").strip()
            source = doc.get("source", "Unknown Source")
            source_name = doc.get("source_name", "Unknown Source Name")
            doc_id = doc.get("id", f"line{line_num}")

            if not text:
                continue

            embedding = model.encode(text).tolist()

            collection.add(
                documents=[text],
                metadatas=[{"source": source, "source_name": source_name}],
                ids=[doc_id],
                embeddings=[embedding]
            )

    print("Index vectoriel créé avec succès !")


# -------------------------
# 4️⃣ Fonction RAG
# -------------------------
def generate_rag_response(query, n_results=3):
    # Récupérer les passages les plus proches
    results = collection.query(query_texts=[query], n_results=n_results)
    passages = results['documents'][0]

    # Tentative d'utiliser Ollama / Qwen3B
    try:
        from ollama import Ollama
        client_ollama = Ollama()
        context = "\n\n".join(passages)
        prompt = f"Réponds à la question suivante en utilisant uniquement les informations ci-dessous et cite les sources :\n\n{context}\n\nQuestion : {query}\nRéponse :"
        response = client_ollama.chat(model="qwen-3b", messages=[{"role": "user", "content": prompt}])
        return response['content']
    except ImportError:
        # fallback simple si Ollama n'est pas installé
        return " | ".join(passages)

