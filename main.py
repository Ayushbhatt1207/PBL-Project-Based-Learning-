# main.py
# Run this to start the app: python main.py

import tkinter as tk
import database
from gui import App


def main():
    try:
        database.setup_db()
    except Exception as e:
        print("Could not set up the database:", e)
        return

    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
