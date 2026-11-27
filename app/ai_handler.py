import os
import groq
from dotenv import load_dotenv

# Muat variabel environment dari file .env secara otomatis
load_dotenv()

def get_health_advice(user_data):
    """
    Fungsi untuk mengambil saran kesehatan dari Groq AI (Llama-3.3-70b-versatile).
    Menerima dictionary user_data berisi: name, age, gender, height, weight, activity, goal.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return (
            "⚠️ ERROR: GROQ_API_KEY tidak ditemukan!\n\n"
            "Mohon pastikan kamu sudah membuat file '.env' di folder project\n"
            "dan menyisipkan baris: GROQ_API_KEY=gsk_xxx"
        )

    try:
        client = groq.Groq(api_key=api_key)

        prompt = f"""
        Anda adalah seorang Ahli Gizi dan Penasihat Kesehatan profesional.
        Berikan analisis lengkap, empati, dan saran praktis berdasarkan data pengguna berikut:

        - Nama: {user_data.get('name', 'Pengguna')}
        - Umur: {user_data.get('age', '-')} tahun
        - Gender: {user_data.get('gender', '-')}
        - Tinggi Badan: {user_data.get('height', '-')} cm
        - Berat Badan: {user_data.get('weight', '-')} kg
        - Aktivitas: {user_data.get('activity', '-')}
        - Target / Status: {user_data.get('goal', '-')}

        Format Jawaban:
        1. 📊 Analisis Kondisi Fisik Singkat
        2. 🥗 Rekomendasi Nutrisi & Pola Makan
        3. 🏋️ Tips Olahraga & Gaya Hidup
        4. 💡 Catatan Tambahan Khusus
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1200,
        )
        return response.choices[0].message.content

    except groq.APIConnectionError:
        return "🌐 ERROR KONEKSI INTERNET!\n\nAplikasi tidak dapat terhubung ke server Groq. Silakan periksa koneksi internet kamu."
    except groq.AuthenticationError:
        return "🔑 ERROR AUTENTIKASI!\n\nAPI Key Groq kamu tidak valid. Periksa kembali GROQ_API_KEY di file .env."
    except groq.APIStatusError as e:
        return f"🚨 ERROR SERVER GROQ ({e.status_code})!\n\nPesan: {e.message}"
    except Exception as e:
        return f"❌ TERJADI ERROR TIDAK TERDUGA!\n\nDetail: {str(e)}"