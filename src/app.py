import streamlit as st
from rag_pipeline import generate_rag_response

# Config page
st.set_page_config(page_title="Chatbot Juridique", layout="wide")
st.title("Chatbot Juridique – Droit du Travail")

# Prompt utilisateur
user_question = st.text_input("Posez votre question juridique :")

if st.button("Envoyer") and user_question:
    st.write("Recherche en cours...")
    
    try:
        # Appel à la fonction RAG
        response = generate_rag_response(user_question)
        st.subheader("Réponse :")
        st.write(response)
    except Exception as e:
        st.error(f"Erreur dans le pipeline : {e}")

