import os
from pathlib import Path
from groq import Groq

BASE_DIR = Path(__file__).resolve().parent.parent
KB_FILE_PATH = BASE_DIR / "app" / "knowledge_base.txt"

class MedicalRAGEngine:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        self.groq_client = Groq(api_key=api_key) if api_key else None
        self.knowledge_docs = self._load_knowledge_base()

    def _load_knowledge_base(self):
        """Memuat berkas teks panduan medis resmi."""
        if not KB_FILE_PATH.exists():
            return []
        
        with open(KB_FILE_PATH, "r", encoding="utf-8") as f:
            content = f.read()
            
        # Potong dokumen berdasarkan header [DOKUMEN_...]
        docs = [d.strip() for d in content.split("\n\n") if d.strip()]
        return docs

    def retrieve_context(self, query):
        """Mencari paragraf dokumen yang paling relevan dengan pertanyaan."""
        if not self.knowledge_docs:
            return "Tidak ada dokumen acuan medis lokal."

        query_words = set(query.lower().split())
        scored_docs = []

        for doc in self.knowledge_docs:
            doc_words = set(doc.lower().split())
            # Hitung skor kemiripan sederhana berbasis overlap kata kunci
            overlap = len(query_words.intersection(doc_words))
            scored_docs.append((overlap, doc))

        # Urutkan berdasarkan skor tertinggi
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        
        # Ambil top 2 dokumen teratas
        relevant_texts = [doc for score, doc in scored_docs[:2] if score > 0]
        
        if not relevant_texts:
            return self.knowledge_docs[0] # Default acuan pertama jika tidak ada kata kunci yang cocok

        return "\n---\n".join(relevant_texts)

    def answer_with_rag(self, query, patient_info=""):
        """Menjawab pertanyaan berbasis konteks RAG Dokumen Medis Resmi."""
        if not self.groq_client:
            return "Error: GROQ_API_KEY tidak ditemukan."

        retrieved_context = self.retrieve_context(query)

        prompt_system = (
            "Kamu adalah AI Medical Advisor Berbasis RAG (Retrieval-Augmented Generation).\n"
            "Tugasmu: Jawab pertanyaan medis/kesehatan berdasarkan DOKUMEN ACUAN RESMI yang disediakan.\n"
            "Aturan Penting:\n"
            "1. Selalu sertakan sitasi/sumber kode dokumen (contoh: [DOKUMEN_SOP_01]) dalam jawabanmu.\n"
            "2. Jangan memberikan saran di luar dokumen acuan resmi ini demi menjaga akurasi klinis."
        )

        prompt_user = (
            f"--- DOKUMEN ACUAN MEDIS RESMI ---\n{retrieved_context}\n\n"
            f"--- DATA PASIEN ---\n{patient_info}\n\n"
            f"--- PERTANYAAN USER ---\n{query}"
        )

        try:
            response = self.groq_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": prompt_system},
                    {"role": "user", "content": prompt_user}
                ],
                model="llama-3.3-70b-versatile",
                temperature=0.1
            )
            return response.choices[0].message.content.strip()
        except Exception as ex:
            return f"Gagal mengeksekusi RAG AI: {ex}"