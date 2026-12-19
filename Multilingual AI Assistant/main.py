import speech_recognition as sr
import logging
import os
from gtts import gTTS
import google.generativeai as genai
import streamlit as st


# This is Logger for the application
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE_NAME = "application.log"
SPEECH_PATH = os.path.join(BASE_DIR, "speech.mp3")

os.makedirs(LOG_DIR, exist_ok=True)

log_path = os.path.join(LOG_DIR,LOG_FILE_NAME)

logging.basicConfig(
    filename=log_path,
    format = "[ %(asctime)s ] %(name)s - %(levelname)s - %(message)s",
    level= logging.INFO
)



def takeCommand():
    """This function takes command & recognize

    Returns:
        text as query
    """
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 1
        audio = r.listen(source)

    try:
        print("Recognizing...")
        query = r.recognize_google(audio,language="en-in")
        print(f"User said: {query}\n")
    except Exception as e:
        logging.info(e)
        print("Say that again please")
        return "None"
    return query



def text_to_speech(text):
    ttx = gTTS(text=text, lang="en")
    ttx.save(SPEECH_PATH)


def gemini_model(user_input, api_key=None):
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise ValueError(
            "Missing Gemini API key. Set GEMINI_API_KEY or GOOGLE_API_KEY in your environment, or enter it in the sidebar."
        )
    genai.configure(api_key=key)
    model = genai.GenerativeModel('gemini-3.5-flash-lite')
    response = model.generate_content(user_input)
    results = response.text
    return results



def main():
    st.set_page_config(page_title="Multilingual AI Assistant", initial_sidebar_state="expanded")
    st.title("Multilingual AI Assistant")

    env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
    api_key = st.sidebar.text_input(
        "Google Gemini API Key",
        value=env_key,
        type="password",
        help="Set GEMINI_API_KEY or GOOGLE_API_KEY in your environment, or enter your Gemini API key here."
    )

    if st.button("Ask me anything!"):
        with st.spinner("Listening..."):
            text = takeCommand()

        if text == "None":
            st.warning("Could not understand audio. Please try again.")
            return

        st.write(f"**You said:** {text}")

        try:
            with st.spinner("Generating response..."):
                response = gemini_model(text, api_key=api_key)
                text_to_speech(response)
        except Exception as e:
            logging.error("Failed to generate AI response or speech: %s", e)
            st.error(f"Error generating response: {e}")
            return

        # Display audio player and download link
        with open(SPEECH_PATH, 'rb') as audio_file:
            audio_bytes = audio_file.read()

        st.text_area(label="Response:", value=response, height=350)
        st.audio(audio_bytes, format='audio/mp3')
        st.download_button(label="Download Speech",
                            data=audio_bytes,
                            file_name="speech.mp3",
                            mime="audio/mp3")




if __name__ == "__main__":
    main()




