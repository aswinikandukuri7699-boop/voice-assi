import sounddevice as sd
import queue
import json
import datetime
import webbrowser
import pyttsx3
from vosk import Model, KaldiRecognizer

# -------------------- TEXT TO SPEECH --------------------

engine = pyttsx3.init()
engine.setProperty('rate', 165)

voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)

def speak(text):
    global stream

    try:
        stream.stop()   # Stop mic before speaking
    except:
        pass

    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

    try:
        stream.start()  # Restart mic after speaking
    except:
        pass

# -------------------- LOAD VOSK MODEL --------------------

model = Model("vosk-model-small-en-us-0.15")
recognizer = KaldiRecognizer(model, 16000)

q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(bytes(indata))

# -------------------- START MICROPHONE --------------------

stream = sd.RawInputStream(
    samplerate=16000,
    blocksize=8000,
    dtype='int16',
    channels=1,
    callback=callback
)

stream.start()

# Greeting
speak("Hello Aswini, your voice assistant is ready.")
print("Listening continuously...")

# -------------------- MAIN LOOP --------------------

while True:
    data = q.get()

    if recognizer.AcceptWaveform(data):
        result = json.loads(recognizer.Result())
        command = result.get("text", "").strip()

        if command:
            print("You said:", command)

            if "hello" in command:
                speak("Hello! How are you?")

            elif "time" in command:
                now = datetime.datetime.now().strftime("%H:%M")
                speak(f"The time is {now}")

            elif "date" in command:
                today = datetime.datetime.now().strftime("%B %d, %Y")
                speak(f"Today is {today}")

            elif "open google" in command:
                speak("Opening Google")
                webbrowser.open("https://www.google.com")

            elif "youtube" in command or "you tube" in command:
                speak("Opening YouTube")
                webbrowser.open("https://www.youtube.com")

            elif "search" in command:
                query = command.replace("search", "").strip()
                speak(f"Searching for {query}")
                webbrowser.open(f"https://www.google.com/search?q={query}")

            elif "exit" in command or "stop" in command:
                speak("Goodbye! Have a nice day.")
                break

            else:
                speak("Sorry, I did not understand that.")

    else:
        partial = json.loads(recognizer.PartialResult())
        # Uncomment below if you want live partial text
        # print("Listening:", partial.get("partial", ""))

# Cleanup
stream.stop()
stream.close()
