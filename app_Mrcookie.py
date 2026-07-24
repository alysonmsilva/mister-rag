import uuid
from datetime import datetime

import streamlit as st

from main_cookiemanHR import responder
from config import ASSISTANT_NAME

# =========================
# CONFIGURAÇÃO DA PÁGINA
# =========================

st.set_page_config(
    page_title=f"{ASSISTANT_NAME} - Mr Cookies",
    page_icon="🍪",
    layout="centered",
)

# =========================
# CSS CUSTOMIZADO
# =========================

st.markdown("""
<style>
:root {
    --bg-app: #FBF6EF;
    --bg-sidebar: #2A2019;
    --accent: #D89B4A;
    --accent-dark: #C4842E;
    --text-dark: #2B2B2B;
    --text-muted: #8A8580;
    --card-white: #FFFFFF;
    --bubble-user: #F3E8D8;
}

.stApp {
    background-color: var(--bg-app);
}

/* ---------- SIDEBAR ---------- */
section[data-testid="stSidebar"] {
    background-color: var(--bg-sidebar);
}

section[data-testid="stSidebar"] * {
    color: #F5EFE6 !important;
}

section[data-testid="stSidebar"] .stButton button {
    background-color: rgba(255,255,255,0.08);
    color: #F5EFE6 !important;
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 10px;
    padding: 0.6rem 1rem;
    font-weight: 500;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background-color: rgba(255,255,255,0.16);
    border-color: rgba(255,255,255,0.3);
}

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 4px;
}

.sidebar-brand .emoji {
    background: rgba(255,255,255,0.08);
    width: 38px;
    height: 38px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
}

.sidebar-brand span {
    font-size: 20px;
    font-weight: 800;
}

.sidebar-divider {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.15);
    margin: 18px 0;
}

.sidebar-desc {
    font-size: 13.5px;
    line-height: 1.6;
    color: #C9C2B8 !important;
}

.sidebar-footer {
    position: fixed;
    bottom: 24px;
    font-size: 12px;
    color: #948E84 !important;
    line-height: 1.6;
}

/* ---------- HEADER ---------- */
.hello-text {
    color: var(--text-muted);
    font-size: 16px;
    margin-bottom: 2px;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    color: var(--text-dark);
    margin: 0 0 4px 0;
}

.main-title .destaque {
    color: var(--accent);
}

.main-subtitle {
    color: var(--text-muted);
    font-size: 15px;
    margin-bottom: 28px;
}

/* ---------- CHAT BUBBLES ---------- */
.chat-row {
    display: flex;
    margin-bottom: 16px;
}

.chat-row.user {
    justify-content: flex-end;
}

.bubble {
    max-width: 78%;
    border-radius: 16px;
    padding: 14px 18px;
    box-shadow: 0 1px 4px rgba(0,0,0,.06);
}

.bubble.user {
    background: var(--bubble-user);
    display: flex;
    align-items: center;
    gap: 12px;
}

.bubble.assistant {
    background: var(--card-white);
    width: 100%;
    max-width: 100%;
}

.avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    flex-shrink: 0;
}

.avatar.user {
    background: #E4C99A;
    color: #6B4A1E;
}

.avatar.assistant {
    background: #2A2019;
}

.bubble-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 8px;
}

.bubble-name {
    font-weight: 700;
    color: var(--text-dark);
    font-size: 14.5px;
}

.bubble-time {
    color: var(--text-muted);
    font-size: 12px;
    margin-left: auto;
}

.bubble-text {
    color: var(--text-dark);
    font-size: 15px;
    line-height: 1.65;
}

.bubble-text-user {
    color: var(--text-dark);
    font-size: 15px;
}

/* ---------- INPUT ---------- */
div[data-testid="stChatInput"] {
    background: var(--card-white);
    border-radius: 16px;
    border: 1px solid #EEE6D8;
}

div[data-testid="stChatInput"] textarea {
    color: var(--text-dark) !important;
    caret-color: var(--text-dark) !important;
    background-color: var(--card-white) !important;
    -webkit-text-fill-color: var(--text-dark) !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: var(--text-muted) !important;
    opacity: 1;
}

/* hide default chat message styling since we render our own */
div[data-testid="stChatMessage"] {
    background: transparent;
    box-shadow: none;
    padding: 0;
}

.disclaimer {
    color: var(--text-muted);
    font-size: 12.5px;
    text-align: center;
    margin-top: 10px;
}
</style>
""", unsafe_allow_html=True)

# =========================
# SESSION STATE
# =========================

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

# =========================
# SIDEBAR
# =========================

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="emoji">🍪</div>
            <span>Mr Cookies</span>
        </div>
        <hr class="sidebar-divider">
        <p class="sidebar-desc">
            O <b>Mister</b> consulta automaticamente
            a base de conhecimento construída
            a partir dos arquivos Markdown
            do Obsidian.
        </p>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

    if st.button("🗑️  Limpar conversa", use_container_width=True):
        st.session_state.mensagens = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()

    st.markdown(
        """
        <div class="sidebar-footer">
            🍪 Feito com 🍪 por Mr Cookies<br>
            Sua central de conhecimento inteligente
        </div>
        """,
        unsafe_allow_html=True,
    )

# =========================
# HEADER
# =========================

st.markdown('<div class="hello-text">Olá! 👋</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="main-title">Central <span class="destaque">Inteligente</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="main-subtitle">Pergunte algo sobre a base de conhecimento do {ASSISTANT_NAME}.</div>',
    unsafe_allow_html=True,
)


def render_mensagem(role: str, conteudo: str, horario: str):
    if role == "user":
        st.markdown(
            f"""
            <div class="chat-row user">
                <div class="bubble user">
                    <div class="avatar user">👤</div>
                    <div class="bubble-text-user">{conteudo}</div>
                    <div class="bubble-time">{horario}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="chat-row assistant">
                <div class="bubble assistant">
                    <div class="bubble-header">
                        <div class="avatar assistant">🍪</div>
                        <div class="bubble-name">{ASSISTANT_NAME}</div>
                        <div class="bubble-time">{horario}</div>
                    </div>
                    <div class="bubble-text">{conteudo}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================
# HISTÓRICO
# =========================

for mensagem in st.session_state.mensagens:
    render_mensagem(mensagem["role"], mensagem["content"], mensagem["horario"])

# =========================
# CHAT
# =========================

pergunta = st.chat_input("Pergunte algo sobre a base de conhecimento...")

if pergunta:
    horario_pergunta = datetime.now().strftime("%H:%M")

    st.session_state.mensagens.append(
        {"role": "user", "content": pergunta, "horario": horario_pergunta}
    )
    render_mensagem("user", pergunta, horario_pergunta)

    with st.spinner("Consultando a base de conhecimento..."):
        try:
            resposta = responder(pergunta, session_id=st.session_state.session_id)
        except Exception as erro:
            resposta = f"❌ Ocorreu um erro:\n\n```{erro}```"

    horario_resposta = datetime.now().strftime("%H:%M")
    st.session_state.mensagens.append(
        {"role": "assistant", "content": resposta, "horario": horario_resposta}
    )
    render_mensagem("assistant", resposta, horario_resposta)

st.markdown(
    '<div class="disclaimer">🛡️ As respostas são geradas automaticamente com base nos documentos '
    "disponíveis e podem conter imprecisões.</div>",
    unsafe_allow_html=True,
)