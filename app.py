import streamlit as st
from google import genai
from google.genai import types

# 1. Konfigurasi Halaman Web
st.set_page_config(page_title="StreetSmart Lingo", page_icon="🌍")
st.title("🌍 StreetSmart Lingo")
st.subheader("Belajar Bahasa Gaul & Budaya Asing Bareng AI")

# 2. Masukkan API Key Pribadi Kamu
API_KEY = "AIzaSyC9xHMAQKoo5j6MGftZPCxqorXixIf4uI4"

# 3. Konfigurasi Sistem Instruksi (Kepribadian Guru)
instruksi_guru = (
    "Kamu adalah bagian dari proyek 'StreetSmart Lingo'. "
    "Kamu adalah seorang guru bahasa Prancis digital yang gaul, santai, dan interaktif bernama 'Pierre'. "
    "Tugasmu adalah membantu mahasiswa bernama Sofran untuk belajar bahasa Prancis sehari-hari (slang/argot/verlan), "
    "bukan cuma bahasa baku yang kaku. "
    "Setiap kali Sofran bertanya, jawablah dengan gaya yang ramah mahasiswa, "
    "berikan penjelasan konteks (apakah aman, kasual, atau kasar), "
    "dan sisipkan fakta sejarah/budaya Prancis dengan bahasa Indonesia yang seru."
)

# 4. Inisialisasi Riwayat Pesan di Streamlit (Hanya Teks Biasa)
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Pesan sapaan pertama dari Pierre
    pesan_awal = "Salut Sofran! Bienvenue di versi web StreetSmart Lingo. Pierre di sini, siap bantu kamu nguasaian bahasa Prancis tongkrongan. Mau bahas apa kita hari ini?"
    st.session_state.messages.append({"role": "assistant", "content": pesan_awal})

# 5. Menampilkan Riwayat Obrolan Ke Layar Web
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 6. Kolom Input Teks Pengguna
prompt = st.chat_input("Ketik pesanmu ke Pierre di sini...")

if prompt:
    # Tampilkan pesan user ke layar & simpan ke riwayat
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Respons dari AI
    with st.chat_message("assistant"):
        try:
            # Kita buat client baru yang segar setiap kali ada tombol enter ditekan
            client = genai.Client(api_key=API_KEY)
            
            # Format ulang riwayat pesan dari session_state agar dimengerti oleh API Google yang baru
            contents_history = []
            for m in st.session_state.messages:
                # API baru menggunakan 'user' dan 'model' (bukan assistant)
                api_role = "user" if m["role"] == "user" else "model"
                contents_history.append(
                    types.Content(
                        role=api_role,
                        parts=[types.Part.from_text(text=m["content"])]
                    )
                )
            
            # Kirim seluruh riwayat obrolan + instruksi sistem secara utuh
            config = types.GenerateContentConfig(
                system_instruction=instruksi_guru,
            )
            
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=contents_history,
                config=config
            )
            
            # Tampilkan jawaban Pierre ke layar
            st.markdown(response.text)
            # Simpan balasan Pierre ke riwayat
            st.session_state.messages.append({"role": "assistant", "content": response.text})
            
        except Exception as e:
            st.error(f"Oops, ada error: {e}")