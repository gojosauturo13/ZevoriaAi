
import streamlit as st
import ollama

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Zevoria AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="auto"
)

# ==========================================
# CONFIGURATION
# ==========================================

MODEL = "llama3.2:3b"

SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "You are Zevoria, a helpful and intelligent AI assistant. "
        "Answer clearly, naturally and accurately. "
        "Be friendly, conversational and useful. "
        "Explain complicated topics in simple language."
    )
}

# ==========================================
# RESPONSIVE DESIGN
# ==========================================

st.markdown("""
<style>

/* GLOBAL */

.stApp {
    background-color: #171717;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #202020;
}

[data-testid="stChatMessage"] {
    border-radius: 12px;
    overflow-wrap: anywhere;
}

[data-testid="stChatInput"] {
    width: 100%;
}

.block-container {
    max-width: 1200px;
}

/* MOBILE */

@media screen and (max-width: 600px) {

    .block-container {
        padding: 12px !important;
    }

    h1 {
        font-size: 24px !important;
    }

    [data-testid="stChatMessage"] {
        padding: 8px !important;
    }

    [data-testid="stSidebar"] {
        width: 85vw !important;
        min-width: 0 !important;
    }

    p, li {
        overflow-wrap: anywhere;
    }

    [data-testid="stChatInput"] {
        width: 100% !important;
    }
}

/* TABLET */

@media screen and (min-width: 601px)
and (max-width: 1024px) {

    .block-container {
        padding-left: 24px !important;
        padding-right: 24px !important;
    }

    h1 {
        font-size: 28px !important;
    }

    [data-testid="stChatMessage"] {
        padding: 12px !important;
    }
}

/* DESKTOP / LAPTOP */

@media screen and (min-width: 1025px) {

    .block-container {
        padding-left: 45px !important;
        padding-right: 45px !important;
    }

    h1 {
        font-size: 32px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# INITIALIZE CHATS
# ==========================================

if "chats" not in st.session_state:
    st.session_state.chats = {
        "New Chat": []
    }

if "current_chat" not in st.session_state:
    st.session_state.current_chat = "New Chat"

if "pending_delete" not in st.session_state:
    st.session_state.pending_delete = None


# ==========================================
# DELETE CONFIRMATION DIALOG
# ==========================================

@st.dialog("Delete this chat?")
def confirm_delete(chat_name):

    st.write(
        "Once this chat is deleted, it cannot be recovered."
    )

    st.write("Are you sure you want to continue?")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Cancel",
            use_container_width=True
        ):
            st.session_state.pending_delete = None
            st.rerun()

    with col2:
        if st.button(
            "Delete",
            type="primary",
            use_container_width=True
        ):

            if chat_name in st.session_state.chats:
                del st.session_state.chats[chat_name]

            if st.session_state.current_chat == chat_name:

                if st.session_state.chats:
                    st.session_state.current_chat = next(
                        iter(st.session_state.chats)
                    )

                else:
                    st.session_state.chats["New Chat"] = []
                    st.session_state.current_chat = "New Chat"

            st.session_state.pending_delete = None
            st.rerun()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🤖 Zevoria AI")

    # NEW CHAT

    if st.button(
        "＋ New Chat",
        use_container_width=True
    ):

        number = 1

        while f"Chat {number}" in st.session_state.chats:
            number += 1

        new_chat = f"Chat {number}"

        st.session_state.chats[new_chat] = []
        st.session_state.current_chat = new_chat

        st.rerun()

    st.divider()

    st.caption("YOUR CONVERSATIONS")

    # CHAT HISTORY

    for chat_name in list(st.session_state.chats.keys()):

        col1, col2 = st.columns([4, 1])

        with col1:

            if st.button(
                chat_name,
                key=f"open_{chat_name}",
                use_container_width=True
            ):

                st.session_state.current_chat = chat_name
                st.rerun()

        with col2:

            if st.button(
                "🗑️",
                key=f"delete_{chat_name}",
                help="Delete conversation",
                use_container_width=True
            ):

                st.session_state.pending_delete = chat_name
                st.rerun()

    st.divider()

    st.caption("Zevoria AI • Version 0.1")


# ==========================================
# SHOW DELETE DIALOG
# ==========================================

if st.session_state.pending_delete:

    chat_to_delete = st.session_state.pending_delete

    if chat_to_delete in st.session_state.chats:
        confirm_delete(chat_to_delete)

    else:
        st.session_state.pending_delete = None


# ==========================================
# MAIN CHAT
# ==========================================

st.title("Zevoria")

st.caption("Your intelligent AI companion")

messages = st.session_state.chats[
    st.session_state.current_chat
]


# ==========================================
# WELCOME SCREEN
# ==========================================

if not messages:

    st.markdown("### Welcome to Zevoria AI 👋")

    st.write("What can I help you with today?")


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for message in messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ==========================================
# CHAT INPUT
# ==========================================

prompt = st.chat_input(
    "Message Zevoria AI..."
)


# ==========================================
# STREAMING RESPONSE
# ==========================================

if prompt:

    # SAVE USER MESSAGE

    messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # ASSISTANT RESPONSE

    with st.chat_message("assistant"):

        answer_placeholder = st.empty()
        answer = ""

        try:

            stream = ollama.chat(
                model=MODEL,
                messages=[
                    SYSTEM_PROMPT,
                    *messages
                ],
                stream=True,
                keep_alive="10m",
                options={
                    "num_predict": 512,
                    "temperature": 0.7
                }
            )

            # STREAM TEXT

            for chunk in stream:

                text_chunk = chunk["message"]["content"]

                if text_chunk:

                    answer += text_chunk

                    answer_placeholder.markdown(
                        answer + "▌"
                    )

            # FINAL ANSWER

            answer_placeholder.markdown(answer)

            # SAVE RESPONSE

            messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as error:

            answer_placeholder.empty()

            st.error(
                "Zevoria couldn't connect to Ollama. "
                "Make sure Ollama is running and "
                "Llama 3.2 3B is installed."
            )

            st.caption(str(error))

            # REMOVE FAILED USER MESSAGE

            if messages and messages[-1]["role"] == "user":
                messages.pop()
