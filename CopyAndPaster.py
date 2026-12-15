from pynput import keyboard
from pynput.keyboard import Key, Controller
import time
from playsound3 import playsound

KeyOut = Controller()

with open("words.txt", "r", encoding="utf-8") as file:
    lines = file.readlines()


global currentKey
global inputLength
inputLength = 0
currentKey = ["-1", "-1"]

waitingForInput = False
userInput = ""


def on_press(key):
    global currentKey, waitingForInput, userInput, inputLength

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
            if rowNum >= 1 and rowNum < len(lines):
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
