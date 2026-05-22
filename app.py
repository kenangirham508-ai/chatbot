import streamlit as st
from fsm import CoffeeFSM as FSM

# =========================
# CONFIG PAGE
# =========================
st.set_page_config(
    page_title="Logic Coffee Bot",
    page_icon="☕",
    layout="wide"
)

# =========================
# CUSTOM CSS
# =========================
st.markdown("""
<style>
.stMetric {
    background-color: #f0f2f6;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #e0e0e0;
}
.stChatMessage {
    padding: 10px;
}
</style>
""", unsafe_allow_html=True)

# =========================
# INIT SESSION
# =========================
if "bot" not in st.session_state:
    st.session_state.bot = FSM()
    st.session_state.bot.step("")  # trigger awal
    st.session_state.history = [
        {"role": "assistant", "content": st.session_state.bot.get_response()}
    ]

# =========================
# HEADER
# =========================
st.title("☕ Logic Coffee Shop")
st.markdown("---")

# =========================
# TAB LAYOUT
# =========================
tab1, tab2 = st.tabs(["💬 Chat Pemesanan", "📋 Daftar Menu"])

# =========================
# TAB 1: CHATBOT
# =========================
with tab1:
    col_chat, col_info = st.columns([2, 1])

    # ===== KERANJANG =====
    with col_info:
        st.subheader("🛒 Keranjang")

        if st.session_state.bot.cart:
            total = 0
            for item in st.session_state.bot.cart:
                subtotal = item["price"] * item["qty"]
                total += subtotal
                st.markdown(
                    f"{item['emoji']} {item['item'].capitalize()} "
                    f"x {item['qty']} = Rp{subtotal}"
                )

            st.divider()
            st.metric(label="Total Harga", value=f"Rp{total}")

            if st.button("Kosongkan Keranjang"):
                st.session_state.bot.cart = []
                st.rerun()
        else:
            st.info("Keranjang masih kosong.")

        st.divider()
        st.caption(f"Status Bot: {st.session_state.bot.state.name}")

        if st.button("Reset Sistem"):
            st.session_state.clear()
            st.rerun()

    # ===== CHAT =====
    with col_chat:
        chat_container = st.container(height=500)

        # Tampilkan history chat
        with chat_container:
            for msg in st.session_state.history:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        # Input user
        prompt = st.chat_input("Contoh: pesan 2 kopi dan 1 teh...")

        if prompt:
            # tampilkan input user
            st.session_state.history.append({
                "role": "user",
                "content": prompt
            })

            # proses FSM
            st.session_state.bot.step(prompt)
            bot_reply = st.session_state.bot.get_response()

            # simpan respon bot
            st.session_state.history.append({
                "role": "assistant",
                "content": bot_reply
            })

            st.rerun()

# =========================
# TAB 2: DAFTAR MENU
# =========================
with tab2:
    st.header("Daftar Menu Kami")
    st.markdown("Semua menu tersedia melalui chatbot.")

    menu_items = st.session_state.bot.nlp.menu_data

    cols = st.columns(2)

    for i, (key, data) in enumerate(menu_items.items()):
        with cols[i % 2]:
            st.container()
            st.markdown(f"### {data['emoji']} {key.capitalize()}")
            st.markdown(f"{data['desc']}")
            st.metric(label="Harga", value=f"Rp{data['price']}")
            st.markdown("---")