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
The following sections of code build the back end.
"""


global currentKey
global inputLength
global fileLength
fileLength = 0

with open("words.txt", "a", encoding="utf-8") as file:
    print("File protected")


with open("words.txt", "r", encoding="utf-8") as file:
    lines = file.readlines()
    fileLength = len(lines)

inputLength = 0
currentKey = ["-1", "-1"]

waitingForInput = False
userInput = ""


def backend():

    KeyOut = Controller()
    global fileLength

    with open("words.txt", "r", encoding="utf-8") as file:
        lines = file.readlines()
        fileLength = len(lines)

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


def writeToFile(word):
    global fileLength
    if word != "":
        with open("words.txt", "a", encoding="utf-8") as file:
            word += "\n"
            file.write(word)
        with open("words.txt", "r", encoding="utf-8") as file:
            lines = file.readlines()
            fileLength = len(lines)
        return True
    else:
        return False


"""
This is the GUI portion of the code
"""


class App(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.error = None

        self.title("Copy And Paster")
        self.geometry("300x350")

        self.label = ctk.CTkLabel(
            self, text="Not Watching keyboard...", font=("Arial", 18)
        )
        self.label.pack(pady=20)

        self.wordEntry = ctk.CTkEntry(self, placeholder_text="Type something...")
        self.wordEntry.pack(pady=10)

        self.sendWordButton = ctk.CTkButton(
            self, text="Send Text to Copy File", command=self.sendWord
        )
        self.sendWordButton.pack(pady=2)

        notice = "This word will be added under code " + str(fileLength + 1)
        self.notice = ctk.CTkLabel(self, text=notice, font=("Arial", 12))
        self.notice.pack(pady=20)

        self.watchButton = ctk.CTkButton(
            self, text="Start Watching", command=self.start_backend
        )
        self.watchButton.pack(pady=10)

        self.stopButton = ctk.CTkButton(
            self, text="Stop Watching", command=self.stop_backend
        )

        self.stopButton.pack(pady=10)
        self.stopButton.configure(state="disabled")

    def sendWord(self):
        response = writeToFile(self.wordEntry.get())
        if not response:
            if self.error is not None and self.error.winfo_exists():
                self.error.configure(text="Error: Text cannot be empty")
            else:
                print("HUH?")
                self.error = ctk.CTkLabel(
                    self,
                    text="Error: Text cannot be empty",
                    font=("Arial", 12),
                    text_color="red",
                )
                self.error.pack(pady=5)
                self.error.place(x=80, y=185)
        else:
            if self.error is not None and self.error.winfo_exists():
                self.error.destroy()
                self.error = None
            else:
                self.error = None

        self.wordEntry.delete(0, ctk.END)
        notice = "This word will be added under code " + str(fileLength + 1)
        self.notice.configure(text=notice)

    def start_backend(self):
        self.watchButton.configure(state="disabled")
        self.sendWordButton.configure(state="disabled")
        self.stopButton.configure(state="enabled")
        self.label.configure(text="Watching keyboard...")

        self.backend_thread = threading.Thread(target=backend, daemon=True)
        self.backend_thread.start()

    def stop_backend(self):
        self.watchButton.configure(state="enabled")
        self.stopButton.configure(state="disabled")
        self.sendWordButton.configure(state="enabled")
        self.label.configure(text="Not Watching keyboard...")
        global currentKey
        currentKey = ["-2", "-2"]


if __name__ == "__main__":
    app = App()
    app.mainloop()
