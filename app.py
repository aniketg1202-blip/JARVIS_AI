import streamlit as st
from streamlit_mic_recorder import speech_to_text
from ai import ask_ai
import html
import json


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="JARVIS",
    page_icon="◉",
    layout="centered",
    initial_sidebar_state="collapsed",
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "mic_key" not in st.session_state:
    st.session_state.mic_key = 0

if "listening" not in st.session_state:
    st.session_state.listening = False

if "last_answer" not in st.session_state:
    st.session_state.last_answer = None


# ============================================================
# CSS
# ============================================================

st.markdown(
    """
<style>

/* =========================================================
   STREAMLIT CLEANUP
========================================================= */

#MainMenu {
    visibility: hidden;
}

header {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

.stApp {
    background:
        radial-gradient(
            circle at 50% 42%,
            #063c50 0%,
            #021a25 28%,
            #010b11 60%,
            #000306 100%
        );

    min-height: 100vh;
}

.block-container {
    max-width: 760px;
    padding-top: 15px;
    padding-bottom: 40px;
}


/* =========================================================
   TOP BAR
========================================================= */

.topbar {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;

    color: #63e9ff;

    font-size: 9px;
    letter-spacing: 3px;

    margin-bottom: 20px;
}

.online {
    display: flex;
    align-items: center;
    gap: 7px;
}

.dot {
    width: 7px;
    height: 7px;

    border-radius: 50%;

    background: #55f6ff;

    box-shadow:
        0 0 8px #55f6ff,
        0 0 20px #00bfff;

    animation: onlinePulse 2s infinite;
}

@keyframes onlinePulse {
    0%, 100% {
        opacity: 1;
    }

    50% {
        opacity: .35;
    }
}


/* =========================================================
   LOGO
========================================================= */

.logo {
    text-align: center;

    color: #eaffff;

    font-size: 52px;
    font-weight: 300;

    letter-spacing: 14px;

    margin-top: 5px;

    text-shadow:
        0 0 10px #65edff,
        0 0 30px #009dff,
        0 0 60px rgba(0,180,255,.45);
}

.subtitle {
    text-align: center;

    color: #4edff8;

    font-size: 8px;

    letter-spacing: 6px;

    margin-top: 6px;
}


/* =========================================================
   REACTOR
========================================================= */

.reactor-space {
    height: 360px;

    display: flex;
    align-items: center;
    justify-content: center;
}

.reactor {
    position: relative;

    width: 190px;
    height: 190px;

    border-radius: 50%;

    display: flex;
    align-items: center;
    justify-content: center;

    border: 1px solid rgba(70,225,255,.8);

    box-shadow:
        0 0 15px rgba(0,210,255,.8),
        0 0 45px rgba(0,170,255,.45),
        inset 0 0 30px rgba(0,200,255,.25);

    animation: reactorPulse 3s ease-in-out infinite;
}

.reactor::before {
    content: "";

    position: absolute;

    width: 145px;
    height: 145px;

    border-radius: 50%;

    border: 2px solid rgba(70,220,255,.65);

    border-top-color: transparent;
    border-bottom-color: transparent;

    animation: rotate 6s linear infinite;
}

.reactor::after {
    content: "";

    position: absolute;

    width: 225px;
    height: 225px;

    border-radius: 50%;

    border: 1px dashed rgba(55,195,230,.35);

    border-left-color: transparent;
    border-right-color: transparent;

    animation: rotateReverse 10s linear infinite;
}

.core {
    width: 48px;
    height: 48px;

    border-radius: 50%;

    background: #f5ffff;

    box-shadow:
        0 0 12px #ffffff,
        0 0 28px #6cefff,
        0 0 55px #00c8ff,
        0 0 90px rgba(0,180,255,.8);

    animation: corePulse 2s ease-in-out infinite;

    z-index: 5;
}


/* =========================================================
   ANIMATIONS
========================================================= */

@keyframes reactorPulse {
    0%, 100% {
        transform: scale(1);
    }

    50% {
        transform: scale(1.035);
    }
}

@keyframes corePulse {
    0%, 100% {
        transform: scale(.88);
    }

    50% {
        transform: scale(1.12);
    }
}

@keyframes rotate {
    from {
        transform: rotate(0deg);
    }

    to {
        transform: rotate(360deg);
    }
}

@keyframes rotateReverse {
    from {
        transform: rotate(360deg);
    }

    to {
        transform: rotate(0deg);
    }
}


/* =========================================================
   STATUS
========================================================= */

.status {
    text-align: center;

    color: #67eaff;

    font-size: 9px;

    letter-spacing: 5px;

    margin-top: -10px;
    margin-bottom: 22px;

    text-shadow:
        0 0 10px rgba(0,220,255,.8);
}


/* =========================================================
   ASK BUTTON
========================================================= */

div.stButton > button {
    width: 100%;

    height: 56px;

    border-radius: 30px;

    border: 1px solid rgba(70,225,255,.7);

    background:
        linear-gradient(
            90deg,
            rgba(0,100,135,.18),
            rgba(0,220,255,.10),
            rgba(0,100,135,.18)
        );

    color: #dffcff;

    font-size: 10px;

    font-weight: 600;

    letter-spacing: 4px;

    box-shadow:
        0 0 15px rgba(0,210,255,.15);

    transition: all .25s ease;
}

div.stButton > button:hover {
    border-color: #8af4ff;

    box-shadow:
        0 0 25px rgba(0,220,255,.5),
        inset 0 0 20px rgba(0,220,255,.08);

    color: white;
}


/* =========================================================
   MICROPHONE COMPONENT
========================================================= */

div[data-testid="stAudioInput"] {
    margin-top: 15px;
}


/* =========================================================
   CHAT
========================================================= */

.message {
    margin-top: 15px;

    padding: 15px 18px;

    border-left: 2px solid #27dfff;

    background: rgba(0,40,55,.35);

    border-radius: 3px;

    box-shadow:
        inset 0 0 20px rgba(0,200,255,.03);
}

.message-label {
    color: #48def5;

    font-size: 8px;

    letter-spacing: 4px;

    margin-bottom: 7px;
}

.message-text {
    color: #e2fbff;

    font-size: 14px;

    line-height: 1.55;
}


/* =========================================================
   VOICE BUTTON CONTAINER
========================================================= */

.voice-title {
    text-align: center;

    color: #3edff9;

    font-size: 8px;

    letter-spacing: 3px;

    margin-top: 10px;
}


/* =========================================================
   FOOTER
========================================================= */

.footer {
    text-align: center;

    color: #155468;

    font-size: 8px;

    letter-spacing: 4px;

    margin-top: 30px;
}


/* =========================================================
   MOBILE
========================================================= */

@media (max-width: 600px) {

    .logo {
        font-size: 38px;
        letter-spacing: 9px;
    }

    .subtitle {
        font-size: 7px;
        letter-spacing: 4px;
    }

    .reactor-space {
        height: 300px;
    }

    .reactor {
        width: 160px;
        height: 160px;
    }

    .reactor::after {
        width: 195px;
        height: 195px;
    }
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# BROWSER JARVIS VOICE
# ============================================================

def jarvis_voice(text):

    js_text = json.dumps(str(text))

    st.components.v1.html(
        f"""
        <!DOCTYPE html>

        <html>

        <head>

            <style>

                body {{
                    margin: 0;
                    background: transparent;
                    font-family: Arial, sans-serif;
                }}

                .voice-box {{
                    width: 100%;
                    display: flex;
                    justify-content: center;
                    margin-top: 10px;
                }}

                button {{
                    width: 100%;
                    height: 44px;

                    border-radius: 24px;

                    border: 1px solid #35dfff;

                    background:
                        linear-gradient(
                            90deg,
                            rgba(0,80,105,.25),
                            rgba(0,190,230,.12),
                            rgba(0,80,105,.25)
                        );

                    color: #dffcff;

                    font-size: 10px;
                    font-weight: 600;

                    letter-spacing: 3px;

                    cursor: pointer;

                    transition: .25s;
                }}

                button:hover {{
                    border-color: #9af7ff;

                    box-shadow:
                        0 0 20px rgba(0,220,255,.5);

                    background:
                        rgba(0,130,165,.3);
                }}

                button:active {{
                    transform: scale(.98);
                }}

            </style>

        </head>

        <body>

            <div class="voice-box">

                <button id="jarvisSpeak">
                    ◈ SPEAK JARVIS
                </button>

            </div>


            <script>

                const text = {js_text};


                function speakJarvis() {{

                    if (!("speechSynthesis" in window)) {{

                        alert(
                            "Browser speech synthesis is not supported."
                        );

                        return;
                    }}


                    window.speechSynthesis.cancel();


                    const utterance =
                        new SpeechSynthesisUtterance(text);


                    /*
                       JARVIS VOICE SETTINGS
                    */

                    utterance.rate = 0.88;

                    utterance.pitch = 0.78;

                    utterance.volume = 1.0;


                    /*
                       Find English voice
                    */

                    const voices =
                        window.speechSynthesis.getVoices();


                    let selectedVoice =
                        voices.find(
                            voice =>
                                voice.lang === "en-US"
                        );


                    if (!selectedVoice) {{

                        selectedVoice =
                            voices.find(
                                voice =>
                                    voice.lang
                                        .toLowerCase()
                                        .startsWith("en")
                            );
                    }}


                    if (selectedVoice) {{

                        utterance.voice =
                            selectedVoice;
                    }}


                    /*
                       SPEAK
                    */

                    window.speechSynthesis.speak(
                        utterance
                    );

                }}


                document
                    .getElementById("jarvisSpeak")
                    .addEventListener(
                        "click",
                        speakJarvis
                    );


                /*
                   Load voices for Chrome / Edge
                */

                window.speechSynthesis
                    .getVoices();

            </script>

        </body>

        </html>
        """,
        height=65,
    )


# ============================================================
# TOP BAR
# ============================================================

st.html(
    """
    <div class="topbar">

        <div class="online">

            <span class="dot"></span>

            SYSTEM ONLINE

        </div>

        <div>
            MK-I / VOICE AI
        </div>

    </div>
    """
)


# ============================================================
# LOGO
# ============================================================

st.html(
    """
    <div class="logo">
        JARVIS
    </div>

    <div class="subtitle">
        PERSONAL ARTIFICIAL INTELLIGENCE
    </div>
    """
)


# ============================================================
# REACTOR
# ============================================================

st.html(
    """
    <div class="reactor-space">

        <div class="reactor">

            <div class="core"></div>

        </div>

    </div>
    """
)


# ============================================================
# STATUS
# ============================================================

if st.session_state.listening:

    status_text = "◉ LISTENING"

else:

    status_text = "◉ SYSTEM READY"


st.html(
    f"""
    <div class="status">
        {status_text}
    </div>
    """
)


# ============================================================
# ASK JARVIS
# ============================================================

ask = st.button(
    "◉  ASK JARVIS",
    use_container_width=True,
)


# ============================================================
# START LISTENING
# ============================================================

if ask:

    st.session_state.listening = True

    st.rerun()


# ============================================================
# MICROPHONE
# ============================================================

if st.session_state.listening:

    text = speech_to_text(
        language="en",
        start_prompt="🎤 START SPEAKING",
        stop_prompt="■ STOP & SEND",
        just_once=True,
        use_container_width=True,
        key=f"jarvis_mic_{st.session_state.mic_key}",
    )


    # ========================================================
    # SPEECH RECEIVED
    # ========================================================

    if text:

        st.session_state.listening = False

        st.session_state.mic_key += 1


        # ----------------------------------------------------
        # USER MESSAGE
        # ----------------------------------------------------

        st.session_state.messages.append(
            {
                "role": "user",
                "text": text,
            }
        )


        # ----------------------------------------------------
        # ASK GROQ
        # ----------------------------------------------------

        with st.spinner("JARVIS IS THINKING..."):

            try:

                answer = ask_ai(text)

            except Exception as e:

                print("AI ERROR:", e)

                answer = (
                    "Sorry sir, I encountered an error "
                    "while processing your request."
                )


        # ----------------------------------------------------
        # JARVIS MESSAGE
        # ----------------------------------------------------

        st.session_state.messages.append(
            {
                "role": "jarvis",
                "text": answer,
            }
        )


        # ----------------------------------------------------
        # SAVE LAST ANSWER
        # ----------------------------------------------------

        st.session_state.last_answer = answer


        # ----------------------------------------------------
        # REFRESH
        # ----------------------------------------------------

        st.rerun()


# ============================================================
# CONVERSATION
# ============================================================

for message in st.session_state.messages:

    text = html.escape(
        str(message["text"])
    )


    # ========================================================
    # USER
    # ========================================================

    if message["role"] == "user":

        st.html(
            f"""
            <div class="message">

                <div class="message-label">
                    YOU
                </div>

                <div class="message-text">
                    {text}
                </div>

            </div>
            """
        )


    # ========================================================
    # JARVIS
    # ========================================================

    else:

        st.html(
            f"""
            <div class="message">

                <div class="message-label">
                    ◈ JARVIS
                </div>

                <div class="message-text">
                    {text}
                </div>

            </div>
            """
        )


        # ----------------------------------------------------
        # VOICE BUTTON
        # ----------------------------------------------------

        jarvis_voice(
            message["text"]
        )


# ============================================================
# FOOTER
# ============================================================

st.html(
    """
    <div class="footer">
        ◈ JARVIS AI CORE ◈
    </div>
    """
)