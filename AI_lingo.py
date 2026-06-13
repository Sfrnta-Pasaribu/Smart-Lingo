import streamlit as st
from google import genai
from google.genai import types
import sqlite3
from datetime import datetime
import random
from gtts import gTTS
import io

# ==========================================
# 1. KONFIGURASI HALAMAN WEB
# ==========================================
st.set_page_config(page_title="AI_lingo", page_icon="🌍", layout="wide")

# ==========================================
# 2. KONFIGURASI DATABASE SQLITE
# ==========================================
def inisialisasi_db():
    conn = sqlite3.connect("ai_lingo.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kamus_pribadi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bahasa TEXT NOT NULL,
            kata_asli TEXT NOT NULL,
            artinya TEXT NOT NULL,
            gaya_bahasa TEXT NOT NULL,
            waktu_disimpan TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def simpan_kata_ke_db(bahasa, kata, arti, gaya):
    conn = sqlite3.connect("ai_lingo.db")
    cursor = conn.cursor()
    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO kamus_pribadi (bahasa, kata_asli, artinya, gaya_bahasa, waktu_disimpan)
        VALUES (?, ?, ?, ?, ?)
    """, (bahasa, kata, arti, gaya, waktu_sekarang))
    conn.commit()
    conn.close()

def ambil_semua_kata():
    conn = sqlite3.connect("ai_lingo.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, bahasa, kata_asli, artinya, gaya_bahasa, waktu_disimpan FROM kamus_pribadi ORDER BY id DESC")
    data = cursor.fetchall()
    conn.close()
    return data

def hapus_kata_dari_db(id_kata):
    conn = sqlite3.connect("ai_lingo.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM kamus_pribadi WHERE id = ?", (id_kata,))
    conn.commit()
    conn.close()

inisialisasi_db()

# ==========================================
# 3. FUNGSI TEXT-TO-SPEECH (SUARA AI)
# ==========================================
# Kamus kode bahasa untuk gTTS
kode_suara = {
    "Prancis": "fr",
    "Jepang": "ja",
    "Korea": "ko",
    "Inggris": "en"
}

def buat_suara(teks, bahasa):
    try:
        # Mengubah teks dari AI menjadi file audio dalam memori
        tts = gTTS(text=teks, lang=kode_suara[bahasa], slow=False)
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        return fp.read()
    except Exception as e:
        return None

# ==========================================
# 4. INTERFACE UTAMA & SIDEBAR
# ==========================================
st.title("🌍 AI_lingo")
st.subheader("Platform Belajar Bahasa Asing Komprehensif Bareng AI")

# Masukkan API Key Pribadi Kamu di sini
API_KEY = "AIzaSyC9xHMAQKoo5j6MGftZPCxqorXixIf4uI4"

st.sidebar.title("⚙️ Pengaturan Belajar")
pilihan_bahasa = st.sidebar.selectbox("Pilih Bahasa:", ("Prancis", "Jepang", "Korea", "Inggris"))
gaya_bahasa = st.sidebar.radio("Fokus Gaya Bahasa:", ("Semua (Campuran)", "Formal (Baku / Bisnis / Akademis)", "Kasual (Sehari-hari / Percakapan)", "Slang (Gaul / Pop Culture)"))

# Setup Karakter Guru
if pilihan_bahasa == "Prancis":
    nama_guru, karakter_guru = "Pierre", "guru bahasa Prancis profesional."
    sapaan_awal = f"Salut Sofran! Pierre di sini. Mode: [{gaya_bahasa}]. Mau mulai dari mana?"
elif pilihan_bahasa == "Jepang":
    nama_guru, karakter_guru = "Kenji", "guru bahasa Jepang ahli."
    sapaan_awal = f"Konnichiwa Sofran! Kenji Sensei siap membantu. Mode: [{gaya_bahasa}]. Ada pola kalimat yang membingungkan?"
elif pilihan_bahasa == "Korea":
    nama_guru, karakter_guru = "Minho", "instruktur bahasa Korea komprehensif."
    sapaan_awal = f"Annyeonghaseyo Sofran! Minho di sini. Mode: [{gaya_bahasa}]. Mau bahas kosakata apa hari ini?"
elif pilihan_bahasa == "Inggris":
    nama_guru, karakter_guru = "Jack", "tutor bahasa Inggris bersertifikat."
    sapaan_awal = f"Hello Sofran! Jack's here. Mode: [{gaya_bahasa}]. What would you like to improve today?"

# Sinkronisasi Memori Chat 
kondisi_aktif = f"{pilihan_bahasa}_{gaya_bahasa}"
if "kondisi_aktif" not in st.session_state or st.session_state.kondisi_aktif != kondisi_aktif:
    st.session_state.kondisi_aktif = kondisi_aktif
    
    # Generate suara untuk sapaan awal
    suara_awal = buat_suara(sapaan_awal, pilihan_bahasa)
    st.session_state.messages = [{"role": "assistant", "content": sapaan_awal, "audio": suara_awal}]
    
    st.session_state.rp_messages = [] 
    st.session_state.rp_aktif = False

# ==========================================
# 5. PEMBUATAN TAB PADA HALAMAN WEB
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs(["💬 Chat Tutor", "📖 Kamus Pribadi Saya", "🎭 Simulasi Roleplay", "🎮 Uji Kemampuan"])

# --- TAB 1: CHAT TUTOR DENGAN SUARA ---
with tab1:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            # Jika ada file suara yang tersimpan di memori, tampilkan audio player
            if "audio" in msg and msg["audio"] is not None:
                st.audio(msg["audio"], format="audio/mp3")

    prompt_tutor = st.chat_input(f"Tanya {nama_guru} di sini...", key="input_tutor")
    if prompt_tutor:
        with st.chat_message("user"):
            st.markdown(prompt_tutor)
        st.session_state.messages.append({"role": "user", "content": prompt_tutor})
        
        with st.chat_message("assistant"):
            try:
                client = genai.Client(api_key=API_KEY)
                contents_history = [types.Content(role="user" if m["role"] == "user" else "model", parts=[types.Part.from_text(text=m["content"])]) for m in st.session_state.messages]
                
                instruksi_tutor = (
                    f"Kamu AI_lingo. Peranmu: {karakter_guru} bernama {nama_guru}. Bimbing mahasiswa Sofran berbahasa {pilihan_bahasa}. "
                    f"Gaya saat ini: {gaya_bahasa}. Jelaskan dengan ramah dalam bahasa Indonesia."
                )
                config = types.GenerateContentConfig(system_instruction=instruksi_tutor)
                response = client.models.generate_content(model="gemini-2.5-flash", contents=contents_history, config=config)
                
                st.markdown(response.text)
                
                # Proses text-to-speech di balik layar untuk balasan baru AI
                suara_baru = buat_suara(response.text, pilihan_bahasa)
                
                if suara_baru:
                    st.audio(suara_baru, format="audio/mp3")
                    
                st.session_state.messages.append({"role": "assistant", "content": response.text, "audio": suara_baru})
            except Exception as e:
                st.error(f"Oops, ada error: {e}")

# --- TAB 2: KAMUS PRIBADI ---
with tab2:
    st.header("📚 Bank Kosakata Kamu")
    with st.expander("➕ Tambah Kosakata Baru Secara Manual"):
        with st.form("form_kamus"):
            lang_input = st.selectbox("Bahasa:", ("Prancis", "Jepang", "Korea", "Inggris"))
            gaya_input = st.selectbox("Kategori Gaya Bahasa:", ("Formal", "Kasual", "Slang"))
            kata_input = st.text_input("Kata Asing:")
            arti_input = st.text_input("Arti Makna:")
            if st.form_submit_button("Simpan ke Kamus"):
                if kata_input and arti_input:
                    simpan_kata_ke_db(lang_input, kata_input, arti_input, gaya_input)
                    st.success(f"Berhasil menyimpan '{kata_input}'!")
                    st.rerun()
                else:
                    st.warning("Isi kolom kata dan artinya dulu!")

    st.subheader("📋 Daftar Kata yang Tersimpan")
    daftar_kosakata = ambil_semua_kata()
    if not daftar_kosakata:
        st.info("Kamusmu masih kosong.")
    else:
        for item in daftar_kosakata:
            id_kata, db_bahasa, db_kata, db_arti, db_gaya, db_waktu = item
            with st.container():
                col1, col2, col3 = st.columns([2, 4, 1])
                with col1:
                    st.markdown(f"**{db_kata}**")
                    st.caption(f"🌍 {db_bahasa} • *{db_gaya}*")
                with col2:
                    st.write(db_arti)
                with col3:
                    if st.button("🗑️", key=f"del_{id_kata}"):
                        hapus_kata_dari_db(id_kata)
                        st.rerun()
                st.markdown("---")

# --- TAB 3: SIMULASI ROLEPLAY DENGAN SUARA NPC ---
with tab3:
    st.header("🎭 Simulasi Roleplay")
    skenario_dict = {
        "Prancis": ["Memesan Croissant di Kafe Paris", "Bertanya Arah Stasiun Metro ke Polisi"],
        "Jepang": ["Membeli Tiket Kereta Shinkansen", "Bertemu Teman Lama di Shibuya"],
        "Korea": ["Makan Tteokbokki dan Ngobrol dengan Ahjumma", "Meminta Bantuan Memotret di Namsan Tower"],
        "Inggris": ["Interview Kerja Kasual di Startup IT", "Mengobrol Santai dengan Penumpang Pesawat"]
    }
    pilihan_skenario = st.selectbox("Pilih Skenario Cerita:", skenario_dict[pilihan_bahasa])
    if st.button("🎬 Mulai / Reset Skenario"):
        st.session_state.rp_aktif = pilihan_skenario
        st.session_state.rp_messages = [{"role": "user", "content": "Tolong mulai skenario sekarang. Bertindaklah sebagai NPC dan deskripsikan suasananya."}]
        st.rerun()

    if "rp_aktif" in st.session_state and st.session_state.rp_aktif:
        st.success(f"Skenario Berjalan: **{st.session_state.rp_aktif}**")
        for msg in st.session_state.rp_messages[1:]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if "audio" in msg and msg["audio"] is not None:
                    st.audio(msg["audio"], format="audio/mp3")
                    
        prompt_rp = st.chat_input("Balas dialog NPC di sini...", key="input_rp")
        if prompt_rp:
            with st.chat_message("user"):
                st.markdown(prompt_rp)
            st.session_state.rp_messages.append({"role": "user", "content": prompt_rp})
            with st.chat_message("assistant"):
                try:
                    client = genai.Client(api_key=API_KEY)
                    contents_history = [types.Content(role="user" if m["role"] == "user" else "model", parts=[types.Part.from_text(text=m["content"])]) for m in st.session_state.rp_messages]
                    instruksi_roleplay = f"MODE SIMULASI ROLEPLAY bahasa {pilihan_bahasa}. Skenario: {st.session_state.rp_aktif}. Kamu NPC, bukan guru. Bangun suasana. Balas dialog Sofran lalu beri terjemahan Indonesianya di dalam kurung (). "
                    config = types.GenerateContentConfig(system_instruction=instruksi_roleplay)
                    response = client.models.generate_content(model="gemini-2.5-flash", contents=contents_history, config=config)
                    
                    st.markdown(response.text)
                    
                    # Generate suara NPC
                    suara_npc = buat_suara(response.text, pilihan_bahasa)
                    if suara_npc:
                        st.audio(suara_npc, format="audio/mp3")
                        
                    st.session_state.rp_messages.append({"role": "assistant", "content": response.text, "audio": suara_npc})
                except Exception as e:
                    st.error(f"Oops, ada error: {e}")

# --- TAB 4: UJI KEMAMPUAN ---
with tab4:
    st.header("🎮 Kuis Kosakata (Flashcard)")
    daftar_kosakata = ambil_semua_kata()

    if len(daftar_kosakata) < 4:
        st.warning("⚠️ Kamu butuh minimal 4 kosakata di Kamus Pribadi untuk mulai bermain kuis.")
    else:
        if "kuis_mulai" not in st.session_state:
            st.session_state.kuis_mulai = False
        if "skor" not in st.session_state:
            st.session_state.skor = 0
            st.session_state.total_soal = 0
        if "soal_saat_ini" not in st.session_state:
            st.session_state.soal_saat_ini = None

        col_kiri, col_kanan = st.columns([1, 1])
        with col_kiri:
            if st.button("🔄 Mulai / Reset Kuis"):
                st.session_state.kuis_mulai = True
                st.session_state.skor, st.session_state.total_soal = 0, 0
                st.session_state.soal_saat_ini = None
                st.rerun()
        with col_kanan:
            if st.session_state.kuis_mulai:
                st.info(f"🏆 Poin Kemenangan: **{st.session_state.skor}** (dari {st.session_state.total_soal} soal)")

        if st.session_state.kuis_mulai:
            st.divider()
            if st.session_state.soal_saat_ini is None:
                kata_benar = random.choice(daftar_kosakata)
                opsi_salah = random.sample([k for k in daftar_kosakata if k[0] != kata_benar[0]], 3)
                semua_opsi = [kata_benar] + opsi_salah
                random.shuffle(semua_opsi)

                st.session_state.soal_saat_ini = {
                    "kata": kata_benar[2], "bahasa": kata_benar[1], "arti_benar": kata_benar[3],
                    "opsi": [opsi[3] for opsi in semua_opsi], "terjawab": False, "jawaban_user": None
                }

            soal = st.session_state.soal_saat_ini
            st.markdown(f"### Apa arti dari kata: **{soal['kata']}** ?")
            
            if not soal["terjawab"]:
                for idx, opsi_jawaban in enumerate(soal["opsi"]):
                    if st.button(f"{chr(65+idx)}. {opsi_jawaban}", key=f"opsi_{idx}", use_container_width=True):
                        st.session_state.soal_saat_ini["terjawab"] = True
                        st.session_state.soal_saat_ini["jawaban_user"] = opsi_jawaban
                        st.session_state.total_soal += 1
                        if opsi_jawaban == soal["arti_benar"]:
                            st.session_state.skor += 1
                        st.rerun()
            else:
                if soal["jawaban_user"] == soal["arti_benar"]:
                    st.success(f"✅ TEPAT SEKALI! Artinya adalah **{soal['arti_benar']}**.")
                    st.balloons()
                else:
                    st.error(f"❌ Kurang tepat. Jawaban yang benar adalah **{soal['arti_benar']}**.")

                if st.button("⏩ Lanjut ke Soal Berikutnya", type="primary"):
                    st.session_state.soal_saat_ini = None
                    st.rerun()