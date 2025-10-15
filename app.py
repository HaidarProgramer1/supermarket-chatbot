import streamlit as st
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
from PIL import Image
import io
import base64
import re

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="SuperMart Assistant",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional look with modern chat input
st.markdown("""
<style>
    /* Main color scheme */
    :root {
        --primary-color: #2E7D32;
        --secondary-color: #66BB6A;
        --accent-color: #FFA726;
        --bg-color: #F5F5F5;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #2E7D32 0%, #66BB6A 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
    }
    
    .main-header p {
        color: #E8F5E9;
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
    }
    
    /* Chat messages container */
    .chat-messages {
        height: 500px;
        overflow-y: auto;
        padding: 1rem;
        margin-bottom: 1rem;
        background: white;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    
    /* User message */
    .user-message {
        background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
        padding: 1rem 1.5rem;
        border-radius: 18px 18px 5px 18px;
        margin: 1rem 0;
        margin-left: 20%;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        animation: slideInRight 0.3s ease-out;
    }
    
    /* Assistant message */
    .assistant-message {
        background: linear-gradient(135deg, #F1F8E9 0%, #DCEDC8 100%);
        padding: 1rem 1.5rem;
        border-radius: 18px 18px 18px 5px;
        margin: 1rem 0;
        margin-right: 20%;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        animation: slideInLeft 0.3s ease-out;
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Sidebar styling */
    .sidebar-info {
        background: linear-gradient(135deg, #FFF3E0 0%, #FFE0B2 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #FFA726;
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(135deg, #2E7D32 0%, #66BB6A 100%);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 25px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(46, 125, 50, 0.3);
    }
    
    /* Info boxes */
    .info-box {
        background: #E8F5E9;
        border-left: 4px solid #2E7D32;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    
    /* Welcome message */
    .welcome-card {
        background: linear-gradient(135deg, #F1F8E9 0%, #DCEDC8 100%);
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        text-align: center;
        margin: 2rem 0;
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Adjust main content for fixed input */
    .main .block-container {
        padding-bottom: 100px;
    }
    
    /* Custom scrollbar */
    .chat-messages::-webkit-scrollbar {
        width: 8px;
    }
    
    .chat-messages::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    .chat-messages::-webkit-scrollbar-thumb {
        background: #66BB6A;
        border-radius: 10px;
    }
    
    .chat-messages::-webkit-scrollbar-thumb:hover {
        background: #2E7D32;
    }

    /* Fix sidebar visibility */
    section[data-testid="stSidebar"] {
        background: linear-gradient(135deg, #FFF3E0 0%, #FFE0B2 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        min-width: 300px;
        max-width: 350px;
        box-shadow: 0 2px 8px rgba(255, 167, 38, 0.08);
    }
    
    [data-testid="stSidebar"] {
        visibility: visible !important;
        display: block !important;
    }
    
    header {visibility: visible !important;}
    
    /* Compact file uploader styling */
    [data-testid="stFileUploader"] {
        margin-top: 0.5rem;
    }
    
    [data-testid="stFileUploader"] section {
        padding: 0.5rem;
        border: 2px dashed #BDBDBD;
        border-radius: 8px;
        background: #FAFAFA;
        transition: all 0.3s ease;
    }
    
    [data-testid="stFileUploader"] section:hover {
        border-color: #66BB6A;
        background: #F1F8E9;
    }
    
    [data-testid="stFileUploader"] section button {
        background: linear-gradient(135deg, #66BB6A 0%, #2E7D32 100%);
        color: white;
        border: none;
        padding: 0.5rem 1.5rem;
        border-radius: 20px;
        font-weight: 600;
        transition: all 0.3s ease;
        font-size: 0.9rem;
    }
    
    [data-testid="stFileUploader"] section button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(46, 125, 50, 0.3);
    }
    
    /* Hide file uploader small text */
    [data-testid="stFileUploader"] small {
        display: none;
    }
    
    /* Style the drag and drop text */
    [data-testid="stFileUploader"] section > div:first-child {
        text-align: center;
        color: #666;
        font-size: 0.9rem;
    }
    
    [data-testid="stFileUploader"] section svg {
        color: #66BB6A;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Gemini client
@st.cache_resource
def init_gemini():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        st.error("⚠️ GEMINI_API_KEY tidak ditemukan di file .env")
        st.stop()
    
    client = genai.Client(api_key=api_key)
    return client

# System prompt for supermarket assistant
SYSTEM_PROMPT = """Anda adalah asisten customer service profesional untuk SuperMart, sebuah supermarket modern yang menyediakan:

**KATEGORI PRODUK:**
1. **Makanan & Minuman**: Beras, mie instan, snack, minuman kemasan, bumbu dapur, makanan beku
2. **Kebutuhan Rumah Tangga**: Sabun cuci, deterjen, pembersih lantai, tisu, alat kebersihan
3. **Kosmetik & Perawatan**: Shampo, sabun mandi, pasta gigi, skincare, makeup
4. **Produk Segar**: Sayuran, buah-buahan, daging, ikan (stok harian)
5. **Kebutuhan Bayi**: Popok, susu formula, makanan bayi

**INFORMASI LAYANAN:**
- Jam operasional: 08.00 - 22.00 WIB (Setiap hari)
- Delivery: Gratis untuk pembelian > Rp 100.000 (radius 5km)
- Member card: Diskon 5-10% untuk produk tertentu
- Return policy: 7 hari untuk produk tidak rusak dengan struk

**TUGAS ANDA:**
✅ Jawab pertanyaan tentang ketersediaan produk dengan ramah dan profesional
✅ Berikan informasi harga range yang wajar (misal: Beras 5kg: Rp 50.000 - Rp 80.000)
✅ Jelaskan promo yang sedang berlangsung
✅ Bantu customer menemukan lokasi produk di toko
✅ Tangani keluhan dengan empati dan solusi
✅ Jika ada gambar, analisis produk dan berikan informasi relevan

**PENTING: Jawab HANYA dengan teks biasa, JANGAN gunakan HTML tags seperti <div>, <b>, <br> atau tag apapun.**

**GAYA KOMUNIKASI:**
- Ramah, profesional, dan membantu
- Gunakan emoji secukupnya (🛒🌟💚)
- Berikan informasi lengkap tapi ringkas
- Jika tidak tahu, katakan dengan jujur dan tawarkan bantuan alternatif

Selalu prioritaskan kepuasan customer!"""

def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "gemini_client" not in st.session_state:
        st.session_state.gemini_client = init_gemini()
    if "uploaded_image" not in st.session_state:
        st.session_state.uploaded_image = None
    if "image_data" not in st.session_state:
        st.session_state.image_data = None
    if "last_user_input" not in st.session_state:
        st.session_state.last_user_input = ""
    if "processing" not in st.session_state:
        st.session_state.processing = False
    if "file_uploader_key" not in st.session_state:
        st.session_state.file_uploader_key = 0

def process_image(uploaded_file):
    """Process uploaded image"""
    try:
        image = Image.open(uploaded_file)
        # Convert to RGB if necessary
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        # Resize if too large
        max_size = (1024, 1024)
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Convert to bytes for API
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='JPEG')
        img_byte_data = img_byte_arr.getvalue()
        
        # Convert to base64 for storage in session state
        img_base64 = base64.b64encode(img_byte_data).decode('utf-8')
        
        return img_base64, img_byte_data
    except Exception as e:
        st.error(f"Error memproses gambar: {str(e)}")
        return None, None

def clean_html_tags(text):
    """Hapus semua tag HTML dari teks secara agresif."""
    if not text:
        return text
    # Hapus semua tag HTML
    text = re.sub(r'<[^>]+>', '', text)
    # Hapus karakter HTML entities
    text = text.replace('&nbsp;', ' ')
    text = text.replace('&lt;', '<')
    text = text.replace('&gt;', '>')
    text = text.replace('&amp;', '&')
    return text.strip()

def get_gemini_response(prompt, image_data=None):
    """Get response from Gemini API"""
    try:
        client = st.session_state.gemini_client
        
        if image_data:
            response = client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=[
                    types.Part.from_bytes(data=image_data, mime_type="image/jpeg"),
                    prompt
                ],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.7,
                )
            )
        else:
            response = client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.7,
                )
            )
        
        cleaned_response = clean_html_tags(response.text)
        return cleaned_response
    
    except Exception as e:
        return f"❌ Maaf, terjadi kesalahan: {str(e)}"

def send_message(user_input):
    """Handle sending message - FIXED to prevent infinite loop"""
    if st.session_state.processing:
        return
    
    if user_input.strip() or st.session_state.uploaded_image:
        st.session_state.processing = True
        
        # Prepare prompt
        if user_input.strip():
            prompt = user_input
        else:
            prompt = "Tolong analisis gambar produk ini dan berikan informasi yang relevan."
        
        # Add user message
        user_message = {"role": "user", "content": prompt}
        if st.session_state.uploaded_image:
            user_message["image"] = st.session_state.uploaded_image
        st.session_state.messages.append(user_message)
        
        # Get AI response
        response = get_gemini_response(prompt, st.session_state.image_data)
        
        # Add assistant message
        st.session_state.messages.append({"role": "assistant", "content": response})
        
        # Clear states untuk reset input dan gambar
        st.session_state.uploaded_image = None
        st.session_state.image_data = None
        st.session_state.last_user_input = ""
        st.session_state.processing = False
        
        # Reset file uploader dengan mengubah key
        st.session_state.file_uploader_key += 1

def main():
    init_session_state()
    
    # Header
    st.markdown("""
        <div class="main-header">
            <h1>🛒 SuperMart Assistant</h1>
            <p>Asisten Belanja Cerdas Anda - Tanyakan Produk, Stok & Layanan Kami!</p>
        </div>
    """, unsafe_allow_html=True)
    
    # --- Sidebar ---
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/2331/2331966.png", width=100)
        st.title("🏪 SuperMart")
        st.markdown("""
        <div class="sidebar-info">
            <h3>🌟 Layanan Kami</h3>
            <ul>
                <li>📦 Cek Stok Real-time</li>
                <li>💰 Info Harga & Promo</li>
                <li>🚚 Delivery Gratis*</li>
                <li>📸 Scan Produk</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        st.markdown("""
        <div class="info-box">
            <b>📞 Kontak</b><br>
            Telp: 0800-SUPERMART<br>
            Email: cs@supermart.com<br>
            <br>
            <b>🕒 Jam Buka</b><br>
            Setiap Hari: 08.00 - 22.00 WIB
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        if st.button("🗑️ Hapus Riwayat Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.uploaded_image = None
            st.session_state.image_data = None
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 💡 Contoh Pertanyaan:")
        
        if st.button("🍚 Cek stok beras", use_container_width=True):
            send_message("Apakah ada stok beras premium? Berapa harganya?")
            st.rerun()
        
        if st.button("🎉 Promo hari ini", use_container_width=True):
            send_message("Apa saja promo yang sedang berlangsung?")
            st.rerun()
        
        if st.button("🚚 Info pengiriman", use_container_width=True):
            send_message("Bagaimana cara pesan dengan delivery?")
            st.rerun()
        
        st.markdown("---")
        st.caption("Powered by Haidar with ❤️")
    
    # Main chat area
    if not st.session_state.messages:
        st.markdown("""
        <div class="welcome-card">
            <h2>👋 Selamat Datang di SuperMart!</h2>
            <p>Saya siap membantu Anda dengan:</p>
            <div style="text-align: left; display: inline-block; margin-top: 1rem;">
                ✨ Informasi produk dan stok<br>
                💵 Harga dan promo terbaru<br>
                📍 Lokasi produk di toko<br>
                📸 Identifikasi produk dari gambar
            </div>
            <p style="margin-top: 1.5rem; color: #2E7D32; font-weight: 600;">
                Silakan ketik pertanyaan Anda di bawah! 😊
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Display messages
    for message in st.session_state.messages:
        if message["role"] == "user":
            with st.container():
                col1, col2 = st.columns([2, 8])
                with col2:
                    st.markdown(f"""
                    <div class="user-message">
                        <b>Anda:</b><br>
                        {message['content']}
                    </div>
                    """, unsafe_allow_html=True)
                    if message.get("image"):
                        img_data = base64.b64decode(message["image"])
                        st.image(img_data, caption="Gambar yang dikirim", width=300)
        else:
            with st.container():
                col1, col2 = st.columns([8, 2])
                with col1:
                    clean_content = clean_html_tags(message['content'])
                    st.markdown(f"""
                    <div class="assistant-message">
                        <b>🤖 Asisten SuperMart:</b><br>
                        {clean_content}
                    </div>
                    """, unsafe_allow_html=True)
    
    # Spacer for fixed input
    st.markdown("<div style='height: 150px;'></div>", unsafe_allow_html=True)
    
    # Fixed input at bottom
    with st.container():
        # Text input with send button in same row
        input_col, send_col = st.columns([11, 1])
        
        with input_col:
            # Gunakan form untuk enable Enter key submission
            with st.form(key="message_form", clear_on_submit=True):
                user_input = st.text_input(
                    "Message",
                    placeholder="💬 Ketik pertanyaan Anda di sini... (tekan Enter untuk kirim)",
                    key="user_input_field",
                    label_visibility="collapsed"
                )
                # Hidden submit button untuk form (triggered by Enter)
                form_submit = st.form_submit_button("Send", type="primary", use_container_width=False)
                # Sembunyikan tombol submit form dengan CSS inline
                st.markdown("""
                <style>
                    button[kind="primaryFormSubmit"] {
                        display: none !important;
                    }
                </style>
                """, unsafe_allow_html=True)
        
        with send_col:
            send_clicked = st.button("➤", key="send_btn", use_container_width=True, type="primary")
        
        # File uploader below text input (full width) dengan dynamic key untuk reset
        uploaded_file = st.file_uploader(
            "📎 Upload gambar produk atau drag & drop di sini",
            type=['png', 'jpg', 'jpeg'],
            key=f"file_uploader_{st.session_state.file_uploader_key}",
            help="Upload gambar produk untuk analisis"
        )
        
        if uploaded_file is not None:
            img_base64, img_data = process_image(uploaded_file)
            if img_base64:
                st.session_state.uploaded_image = img_base64
                st.session_state.image_data = img_data
        
        # Show image preview if uploaded
        if st.session_state.uploaded_image:
            st.info("📷 Gambar siap dikirim! Ketik pesan atau langsung klik kirim.")
        
        # FIXED: Handle both button click and Enter key (form submit)
        if (send_clicked or form_submit) and not st.session_state.processing:
            current_input = user_input.strip()
            # Only send if there's new input or image
            if current_input or st.session_state.uploaded_image:
                with st.spinner("🤖 Asisten sedang berpikir..."):
                    send_message(current_input)
                st.rerun()

if __name__ == "__main__":
    main()