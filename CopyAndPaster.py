from pynput import keyboard
from pynput.keyboard import Key, Controller
import time
from playsound3 import playsound
import threading
import customtkinter as ctk
import os
import platform
import subprocess


def open_file(file_path):
    system = platform.system()
    if system == "Windows":
        os.startfile(file_path)
    elif system == "Darwin":  # macOS
        subprocess.run(["open", file_path])
    else:  # Linux
        subprocess.run(["xdg-open", file_path])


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
            inputLength = 0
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

global tabview
tabview = None


class App(ctk.CTk):

    def __init__(self):
        global tabview
        super().__init__()
        self.error = None

        self.title("Copy And Paster")
        self.geometry("300x400")

        tabview = ctk.CTkTabview(master=self, command=self.on_tab_change)
        tabview.pack(padx=20, pady=20, fill="both", expand=True)

        home = tabview.add("Home")
        edit = tabview.add("Edit")

        tabview.set("Home")

        # Home Page
        self.label = ctk.CTkLabel(
            master=home,
            text="Not Watching keyboard...",
            font=("Arial", 18),
        )
        self.label.pack(pady=20)

        self.wordEntry = ctk.CTkEntry(home, placeholder_text="Type something...")
        self.wordEntry.pack(pady=10)

        notice = "Add word at code " + str(fileLength + 1)

        self.sendWordButton = ctk.CTkButton(
            home,
            text=notice,
            command=self.sendWord,
        )
        self.sendWordButton.pack(pady=(2, 35))

        self.watchButton = ctk.CTkButton(
            home,
            text="Start Watching",
            command=self.start_backend,
        )
        self.watchButton.pack(pady=10)

        self.stopButton = ctk.CTkButton(
            home, text="Stop Watching", command=self.stop_backend
        )

        self.stopButton.pack(pady=10)
        self.stopButton.configure(state="disabled")

        # Edit Page
        # Col 1
        edit.grid_columnconfigure(50, weight=1)
        self.edit = ctk.CTkLabel(
            edit,
            text="Word To Edit",
            font=("Arial", 14),
        )
        self.edit.grid(row=0, column=0, padx=5)

        self.wordEdit = ctk.CTkEntry(edit, placeholder_text="Type something...")
        self.wordEdit.grid(row=1, column=0, padx=5, pady=12)

        notice = "Add word at code " + str(fileLength + 1)

        self.add = ctk.CTkButton(
            edit,
            text=notice,
            command=self.todo,
        )
        self.add.grid(row=2, column=0, padx=5, pady=12)

        self.cardDiv = ctk.CTkFrame(
            edit,
            corner_radius=12,
            border_width=1,
            fg_color="#2b2b2b",
            border_color="#444444",
        )
        self.cardDiv.grid_propagate(False)

        self.insert = ctk.CTkButton(
            self.cardDiv, text="Insert at", command=self.todo, width=10
        )
        self.insert.pack(side="left", fill="both", expand=True)

        self.insertPos = ctk.CTkEntry(self.cardDiv, placeholder_text="code", width=50)
        self.insertPos.pack(side="left")

        self.cardDiv.grid(row=3, column=0, sticky="ew", padx=5, pady=12)

        self.delete = ctk.CTkButton(edit, text="Delete This Word", command=self.todo)

        self.delete.grid(row=4, column=0, padx=5, pady=12)

        self.openFile = ctk.CTkButton(edit, text="Open words.txt", command=self.todo)

        self.openFile.grid(row=5, column=0, padx=5, pady=12)

        # Col 2
        self.statusMessage = ctk.CTkLabel(edit, text="Waiting for changes...")
        self.statusMessage.grid(row=0, column=1, padx=50)

    def sendWord(self):
        response = writeToFile(self.wordEntry.get())
        if not response:
            if self.error is not None and self.error.winfo_exists():
                self.error.configure(text="Error: Text cannot be empty")
            else:
                self.error = ctk.CTkLabel(
                    self,
                    text="Error: Text cannot be empty",
                    font=("Arial", 12),
                    text_color="red",
                )
                self.error.pack(after=self.wordEntry)
        else:
            if self.error is not None and self.error.winfo_exists():
                self.error.destroy()
                self.error = None
            else:
                self.error = None

        self.wordEntry.delete(0, ctk.END)
        notice = "Add word at code " + str(fileLength + 1)
        self.sendWordButton.configure(text=notice)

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

    def on_tab_change(self):
        current_tab = tabview.get()
        if current_tab == "Home":
            self.geometry("300x400")
        elif current_tab == "Edit":
            self.geometry("420x400")

    def todo(self):
        print("Not done yet")


if __name__ == "__main__":
    app = App()
    app.mainloop()
