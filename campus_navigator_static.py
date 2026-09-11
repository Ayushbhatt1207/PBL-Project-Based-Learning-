import tkinter as tk
from tkinter import ttk

LOCS = {"Main Gate": (60,300), "Parking": (60,200), "Library": (150,120), "Admin Block": (100,60),
        "Cafeteria": (200,220), "Computer Lab": (280,90), "Science Block": (350,60),
        "Auditorium": (330,200), "Sports Complex": (440,120), "Hostel": (420,280)}
EDGES = [("Main Gate","Parking"),("Main Gate","Library"),("Parking","Library"),("Library","Admin Block"),
         ("Library","Cafeteria"),("Admin Block","Science Block"),("Cafeteria","Auditorium"),
         ("Cafeteria","Computer Lab"),("Computer Lab","Science Block"),("Computer Lab","Sports Complex"),
         ("Auditorium","Sports Complex"),("Auditorium","Hostel"),("Sports Complex","Hostel"),
         ("Science Block","Sports Complex")]
ROUTE = ["Library", "Cafeteria", "Computer Lab"]
HISTORY = [("Library","Computer Lab",260), ("Main Gate","Hostel",430),
           ("Admin Block","Sports Complex",340), ("Parking","Auditorium",300)]

root = tk.Tk()
root.title("Wayfinder — Campus Navigation & Shortest Path Finder (static demo)")
root.geometry("960x640")
root.resizable(False, False)          # fixed window: the demo does not respond to resizing
root.configure(bg="#f0f3ee")

# ---- top control bar (all disabled: nothing here does anything) ----
top = tk.Frame(root, bg="#f0f3ee"); top.pack(fill="x", padx=20, pady=14)
tk.Label(top, text="Source", bg="#f0f3ee").grid(row=0, column=0, sticky="w")
ttk.Combobox(top, values=list(LOCS), state="disabled").grid(row=1, column=0, padx=(0,12))
tk.Label(top, text="Destination", bg="#f0f3ee").grid(row=0, column=1, sticky="w")
ttk.Combobox(top, values=list(LOCS), state="disabled").grid(row=1, column=1, padx=(0,12))
tk.Button(top, text="Find Shortest Path", state="disabled", bg="#24513f", fg="white").grid(row=1, column=2, padx=6)
tk.Button(top, text="Reset", state="disabled").grid(row=1, column=3)

# ---- map ----
mid = tk.Frame(root, bg="#f0f3ee"); mid.pack(fill="both", expand=True, padx=20)
canvas = tk.Canvas(mid, bg="white", width=560, height=380, highlightthickness=1, highlightbackground="#d9e0d8")
canvas.pack(side="left", fill="both", expand=True)

for a, b in EDGES:
    canvas.create_line(*LOCS[a], *LOCS[b], fill="#cdd6cc", width=2)
canvas.create_line(*[c for n in ROUTE for c in LOCS[n]], fill="#c97a2b", width=4, smooth=False)
for name, (x, y) in LOCS.items():
    color = "#2f8f5b" if name == ROUTE[0] else "#c1432b" if name == ROUTE[-1] else "#24513f"
    canvas.create_oval(x-7, y-7, x+7, y+7, fill=color, outline="")
    canvas.create_text(x, y-15, text=name, font=("Segoe UI", 8))

# ---- result + history (right side, static text/entries) ----
right = tk.Frame(mid, bg="#f0f3ee", width=280); right.pack(side="left", fill="y", padx=(16,0))
tk.Label(right, text="Result", font=("Segoe UI", 10, "bold"), bg="#f0f3ee").pack(anchor="w")
tk.Label(right, text=f"Route: {' -> '.join(ROUTE)}", bg="#f0f3ee", wraplength=260, justify="left").pack(anchor="w", pady=(4,0))
tk.Label(right, text="Distance: 260 m", bg="#f0f3ee").pack(anchor="w")
tk.Label(right, text="Estimated walking time: 3 minute(s)", bg="#f0f3ee").pack(anchor="w", pady=(0,10))
tk.Button(right, text="Back to Previous Route", state="disabled").pack(anchor="w", pady=(0,14))

tk.Label(right, text="Route History", font=("Segoe UI", 10, "bold"), bg="#f0f3ee").pack(anchor="w")
hist = tk.Listbox(right, height=6, state="disabled"); hist.pack(fill="x")
for src, dest, dist in HISTORY:
    hist.insert(tk.END, f"{src} -> {dest}   ({dist} m)")

# ---- ask assistant (disabled) ----
ask = tk.Frame(root, bg="#f0f3ee"); ask.pack(fill="x", padx=20, pady=16)
tk.Label(ask, text="Ask Campus Assistant", font=("Segoe UI", 10, "bold"), bg="#f0f3ee").pack(anchor="w")
row = tk.Frame(ask, bg="#f0f3ee"); row.pack(fill="x", pady=(6,0))
e = tk.Entry(row, state="disabled"); e.pack(side="left", fill="x", expand=True, ipady=5)
tk.Button(row, text="Ask", state="disabled", bg="#24513f", fg="white").pack(side="left", padx=(10,0))

root.mainloop()
