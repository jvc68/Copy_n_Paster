# Copy_n_Paster
Python Script that lets you hold a list of words you want to copy and paste so that you don't have to spam ctrl-c all over your document. Made in Python

To run the program run the CopyAndPaster.exe inside thedist folder. Ctrl l then ctrl r enters copy and paste mode, then enter
the code that corresponds with what you want to paste, and hit enter. Audio plays to ensure you're in copy and paste mode and when you send a code.

# Planned Implementations
- [x] Creating the text file from the GUI
- [ ] Opening the text file from the GUI
- [ ] Editing the text file from the GUI (add, insert, delete)
	- [x] add
	- [ ] insert
	- [ ] delete
- [ ] Multi-line copy pastes, as it currently can only paste things that are all in the same row


# Note
This product is NOT yet released. Please know this is in its very early stages.

# For Development
To turn the python file into the .exe, run:
pyinstaller --onefile --noconsole CopyAndPaster.py
In VS Code terminal.
