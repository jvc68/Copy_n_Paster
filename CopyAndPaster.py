from pynput import keyboard
from pynput.keyboard import Key, Controller
import time
from playsound3 import playsound
import threading
import customtkinter as ctk

# 1. Set appearance mode ("System", "Dark", or "Light")
ctk.set_appearance_mode("System")

# 2. Set default color theme ("blue", "green", or "dark-blue")
ctk.set_default_color_theme("blue")

"""
The following sections of code run the back end.
"""


global currentKey
global inputLength
inputLength = 0
currentKey = ["-1", "-1"]

waitingForInput = False
userInput = ""


def backend():

    KeyOut = Controller()

    with open("words.txt", "r", encoding="utf-8") as file:
        lines = file.readlines()

    global currentKey
    inputLength = 0
    currentKey = ["-1", "-1"]

    waitingForInput = False
    userInput = ""

    def on_press(key):
        global currentKey
        nonlocal waitingForInput, userInput, inputLength

        if waitingForInput:

            # Enter finishes input mode
            if key == Key.enter:
                waitingForInput = False
                return

            # Backspace removes the last character
            elif key == Key.backspace:
                userInput = userInput[:-1]
                if inputLength > 0:
                    inputLength -= 1
                return

            # Capture regular characters
            try:
                userInput += key.char
                inputLength += 1
            except AttributeError:
                pass

            return

        try:
            key_value = key.char
        except AttributeError:
            key_value = str(key)

        currentKey.pop(0)
        currentKey.append(key_value)

    listener = keyboard.Listener(on_press=on_press)
    listener.start()

    while currentKey != ["-2", "-2"]:
        time.sleep(0.2)

        # Trigger input mode
        if currentKey == ["Key.ctrl_l", "Key.ctrl_r"]:
            waitingForInput = True
            userInput = ""
            inputLength = 0
            playsound("lightOn.mp3", block=False)

            # Hold in input mode until enter is hit
            while waitingForInput:
                time.sleep(0.01)
            print("Received:", userInput)

            cleaned_input = str(userInput).strip("'\" ")

            try:
                rowNum = int(cleaned_input)
                if 1 <= rowNum <= len(lines):
                    cell_value = lines[rowNum - 1]

                    if cell_value is not None:
                        for x in range(int(inputLength) + 1):
                            KeyOut.tap(Key.backspace)
                        KeyOut.type(str(cell_value.rstrip("\r\n")))
                else:
                    for x in range(int(inputLength) + 1):
                        KeyOut.tap(Key.backspace)
                    print("Row number must be 1 or greater.")

            except ValueError:
                for x in range(int(inputLength) + 1):
                    KeyOut.tap(Key.backspace)
                print(f"Ignored non-numeric input: {cleaned_input}")

            playsound("lightOff.mp3", block=False)
            currentKey = ["-2", "1"]

    listener.stop()
    print("Program exited.")


class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Copy And Paster")
        self.geometry("400x250")

        self.label = ctk.CTkLabel(
            self, text="Not Watching keyboard...", font=("Arial", 18)
        )
        self.label.pack(pady=20)

        # self.entry = ctk.CTkEntry(self, placeholder_text="Type something...")
        # self.entry.pack(pady=10)

        self.watchButton = ctk.CTkButton(
            self, text="Start Watching", command=self.start_backend
        )
        self.watchButton.pack(pady=20)

        self.stopButton = ctk.CTkButton(
            self, text="Stop Watching", command=self.stop_backend
        )

        self.stopButton.pack(pady=20)
        self.stopButton.configure(state="disabled")

    def button_event(self):
        user_text = self.entry.get()
        self.label.configure(text=f"You typed: {user_text}")

    def start_backend(self):
        self.watchButton.configure(state="disabled")
        self.stopButton.configure(state="enabled")
        self.label.configure(text="Watching keyboard...")

        self.backend_thread = threading.Thread(target=backend, daemon=True)
        self.backend_thread.start()

    def stop_backend(self):
        self.watchButton.configure(state="enabled")
        self.stopButton.configure(state="disabled")
        self.label.configure(text="Not Watching keyboard...")
        global currentKey
        currentKey = ["-2", "-2"]


if __name__ == "__main__":
    app = App()
    app.mainloop()
