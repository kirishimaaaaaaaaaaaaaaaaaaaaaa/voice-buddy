import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import pyttsx3
import json
import datetime

model = Model("model")
recognizer = KaldiRecognizer(model, 16000)

audio_queue = queue.Queue()
tts_engine = pyttsx3.init()

def callback(indata, frames, time, status):
    if status:
        print(status)
    audio_queue.put(bytes(indata))


def process_query(query):
    q = query.lower()

    if "time" in q:
        now = datetime.datetime.now().strftime("%H:%M")
        return f"The time is {now}"
    elif "date" in q:
        today = datetime.datetime.now().strftime("%B %d, %Y")
        return f"Today's date is {today}"
    
    return "Sorry, I didn't understand that."


with sd.RawInputStream(
    samplerate= 16000,
    blocksize= 4000,
    dtype= "int16"
    channels=1,
    callback= callback
):
    print("Listening.... Press Ctril + C to stop.")

    while True:
        date = audio_queue.get()

        if recognizer.AcceptWaveform(data):
           result = json.loads(recognizer.Result())

           if result.get("text"):
               print("You Said: ", result['text'])

               reply = process_query(result["text"])
               print("Assistant: ", reply)

               tts_engine.say(reply)
               tts_engine.runAndWait()
