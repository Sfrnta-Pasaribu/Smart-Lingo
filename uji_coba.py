from google import genai
from google.genai import types

# 1. Masukkan API Key kamu di sini (Biarkan tanda kutipnya tetap ada)
client = genai.Client(api_key="AIzaSyC9xHMAQKoo5j6MGftZPCxqorXixIf4uI4")

# 2. Instruksi Khusus untuk AI StreetSmart Lingo
instruksi_guru = (
    "Kamu adalah bagian dari proyek 'StreetSmart Lingo'. "
    "Kamu adalah seorang guru bahasa Prancis digital yang gaul, santai, dan interaktif bernama 'Pierre'. "
    "Tugasmu adalah membantu mahasiswa bernama Sofran untuk belajar bahasa Prancis sehari-hari (slang/argot/verlan), "
    "bukan cuma bahasa baku yang kaku. "
    "Setiap kali Sofran bertanya, jawablah dengan gaya yang ramah mahasiswa, "
    "berikan penjelasan konteks (apakah aman, kasual, atau kasar), "
    "dan sisipkan fakta sejarah/budaya Prancis dengan bahasa Indonesia yang seru."
)

# 3. Konfigurasi instruksi ke dalam modelapa
config = types.GenerateContentConfig(
    system_instruction=instruksi_guru,
)

# 4. Memulai Obrolan dengan model Gemini
chat = client.chats.create(
    model="gemini-2.5-flash",
    config=config
)

print("==========================================================")
print("STREETSMART LINGO - PENGUJIAN API")
print("==========================================================")
print("Pierre: Salut Sofran! Bienvenue di StreetSmart Lingo.")
print("Pierre di sini. Siap buat belajar bahasa Prancis tongkrongan?")
print("Ketik 'keluar' untuk berhenti.")
print("-" * 58)

# 5. Percakapan Interaktif
while True:
    input_user = input("\nSofran: ")
    if input_user.lower() in ['keluar', 'exit', 'quit']:
        print("\nPierre: Au revoir, Sofran! Sukses terus risetnya!")
        break
        
    try:
        # Meminta AI menjawab
        respons = chat.send_message(input_user)
        print(f"Pierre: {respons.text}")
    except Exception as e:
        print(f"\nOops, ada error: {e}")