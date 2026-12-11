# gui.py
# All the Tkinter stuff lives here. This file just shows things and
# reacts to button clicks - graph.py / dijkstra.py / ai_assistant.py do
# the actual work.
#
# Layout: controls on top, map on the left with Result + Route History
# on the right, and the Ask Campus Assistant box along the bottom.
# The map redraws itself scaled to fit the canvas.

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import database
import graph as graph_module
import dijkstra
import ai_assistant

WALK_SPEED = 80  # avg walking speed in m/min, used for the time estimate

PAD_X = 55  # space kept free left/right of the map (room for the names)
PAD_Y = 35  # space kept free above/below the map

BG = "#f0f3ee"
GREEN = "#24513f"
EDGE_CLR = "#cdd6cc"
PATH_CLR = "#c97a2b"
SRC_CLR = "#2f8f5b"
DEST_CLR = "#c1432b"
NODE_CLR = "#24513f"


class Stack:
    # plain list-based stack for the Back button - last route in, first one out
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if not self.items:
            return None
        return self.items.pop()


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Wayfinder \u2014 Campus Navigation & Shortest Path Finder")
        self.root.geometry("960x640")
        self.root.minsize(760, 540)
        self.root.resizable(True, True)  # minimize / maximize / resize all work
        self.root.configure(bg=BG)

        self.graph = graph_module.build_graph()
        self.coords = {name: (x, y) for name, x, y in database.get_locations()}
        self.names = sorted(self.coords.keys())

        self.stack = Stack()

        # keeps track of what's currently drawn so a resize
        # can redraw the same route at the new scale
        self.cur_path = None
        self.cur_src = None
        self.cur_dest = None

        self._build()
        self._refresh_history()

    def _build(self):
        root = self.root

        # source / destination / find / reset row
        top = tk.Frame(root, bg=BG)
        top.pack(fill="x", padx=20, pady=14)

        tk.Label(top, text="Source", bg=BG).grid(row=0, column=0, sticky="w")
        self.src_var = tk.StringVar()
        ttk.Combobox(top, textvariable=self.src_var, values=self.names,
                     state="readonly").grid(row=1, column=0, padx=(0, 12))

        tk.Label(top, text="Destination", bg=BG).grid(row=0, column=1, sticky="w")
        self.dest_var = tk.StringVar()
        ttk.Combobox(top, textvariable=self.dest_var, values=self.names,
                     state="readonly").grid(row=1, column=1, padx=(0, 12))

        tk.Button(top, text="Find Shortest Path", command=self._on_find,
                  bg=GREEN, fg="white").grid(row=1, column=2, padx=6)
        tk.Button(top, text="Reset", command=self._on_reset).grid(row=1, column=3)

        # map on the left, result + history on the right
        mid = tk.Frame(root, bg=BG)
        mid.pack(fill="both", expand=True, padx=20)

        self.canvas = tk.Canvas(mid, bg="white", width=560, height=380,
                                highlightthickness=1, highlightbackground="#d9e0d8")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self._draw_map(
            self.cur_path, self.cur_src, self.cur_dest))

        right = tk.Frame(mid, bg=BG, width=280)
        right.pack(side="left", fill="y", padx=(16, 0))

        tk.Label(right, text="Result", font=("Segoe UI", 10, "bold"), bg=BG).pack(anchor="w")
        self.route_lbl = tk.Label(right, text="Route: -", bg=BG, wraplength=260, justify="left")
        self.route_lbl.pack(anchor="w", pady=(4, 0))
        self.dist_lbl = tk.Label(right, text="Distance: -", bg=BG)
        self.dist_lbl.pack(anchor="w")
        self.time_lbl = tk.Label(right, text="Estimated walking time: -", bg=BG)
        self.time_lbl.pack(anchor="w", pady=(0, 10))
        tk.Button(right, text="Back to Previous Route",
                  command=self._on_back).pack(anchor="w", pady=(0, 14))

        tk.Label(right, text="Route History", font=("Segoe UI", 10, "bold"), bg=BG).pack(anchor="w")
        self.history_box = tk.Listbox(right, height=6)
        self.history_box.pack(fill="x")

        # ask campus assistant, bottom of the window
        ask = tk.Frame(root, bg=BG)
        ask.pack(fill="x", padx=20, pady=16)
        tk.Label(ask, text="Ask Campus Assistant", font=("Segoe UI", 10, "bold"), bg=BG).pack(anchor="w")

        row = tk.Frame(ask, bg=BG)
        row.pack(fill="x", pady=(6, 0))

        self.ask_entry = tk.Entry(row)
        self.ask_entry.insert(0, "e.g. What's the shortest way from the library to the computer lab?")
        self.ask_entry.pack(side="left", fill="x", expand=True, ipady=5)

        tk.Button(row, text="Ask", command=self._on_ask, bg=GREEN,
                  fg="white").pack(side="left", padx=(10, 0))

    def _draw_map(self, path=None, src=None, dest=None):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            return  # window still opening, canvas has no real size yet

        # fit the real extent of the map (smallest box around all the
        # locations) into the canvas, centred, with a margin for the names
        xs = [x for x, y in self.coords.values()]
        ys = [y for x, y in self.coords.values()]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        span_x = max(max_x - min_x, 1)
        span_y = max(max_y - min_y, 1)

        scale = min((w - 2 * PAD_X) / span_x, (h - 2 * PAD_Y) / span_y)
        scale = max(scale, 0.1)
        off_x = (w - span_x * scale) / 2 - min_x * scale
        off_y = (h - span_y * scale) / 2 - min_y * scale

        def to_xy(x, y):
            return off_x + x * scale, off_y + y * scale

        self.canvas.delete("all")

        for a, b, dist in database.get_paths():
            if a in self.coords and b in self.coords:
                x1, y1 = to_xy(*self.coords[a])
                x2, y2 = to_xy(*self.coords[b])
                self.canvas.create_line(x1, y1, x2, y2, fill=EDGE_CLR, width=2)

        if path:
            for i in range(len(path) - 1):
                x1, y1 = to_xy(*self.coords[path[i]])
                x2, y2 = to_xy(*self.coords[path[i + 1]])
                self.canvas.create_line(x1, y1, x2, y2, fill=PATH_CLR, width=4)

        for name, (x, y) in self.coords.items():
            cx, cy = to_xy(x, y)
            color = NODE_CLR
            if name == src:
                color = SRC_CLR
            elif name == dest:
                color = DEST_CLR

            r = min(max(5, 7 * scale), 12)  # keep dots a sensible size
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color, outline="")
            self.canvas.create_text(cx, cy - r - 8, text=name, font=("Segoe UI", 8))

        self.cur_path = path
        self.cur_src = src
        self.cur_dest = dest

    def _on_find(self):
        self._search(self.src_var.get(), self.dest_var.get())

    def _search(self, src, dest):
        if not src or not dest:
            messagebox.showwarning("Missing selection", "Please select both a source and a destination.")
            return

        if src == dest:
            messagebox.showinfo("Same location", "Source and destination are the same place.")
            return

        if src not in self.coords or dest not in self.coords:
            messagebox.showerror("Unknown location", "One of the selected locations is not on the campus map.")
            return

        dist, path = dijkstra.shortest_path(self.graph, src, dest)
        if path is None:
            messagebox.showerror("No path found", f"There is no path between {src} and {dest}.")
            return

        route_txt = " -> ".join(path)
        mins = max(1, round(dist / WALK_SPEED))

        self.route_lbl.config(text=f"Route: {route_txt}")
        self.dist_lbl.config(text=f"Distance: {dist} m")
        self.time_lbl.config(text=f"Estimated walking time: {mins} minute(s)")

        self._draw_map(path=path, src=src, dest=dest)
        self.stack.push({"src": src, "dest": dest, "dist": dist, "path": path})

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            database.add_history(src, dest, dist, route_txt, now)
        except Exception:
            messagebox.showwarning("Database issue", "Could not save this search to route history.")

        self._refresh_history()

    def _on_reset(self):
        self.src_var.set("")
        self.dest_var.set("")
        self.route_lbl.config(text="Route: -")
        self.dist_lbl.config(text="Distance: -")
        self.time_lbl.config(text="Estimated walking time: -")
        self._draw_map()

    def _on_back(self):
        self.stack.pop()  # this is the route on screen right now, throw it away
        prev = self.stack.pop()

        if prev is None:
            messagebox.showinfo("No previous route", "There is no earlier route to go back to.")
            self._on_reset()
            return

        self.stack.push(prev)  # put it back, we only wanted to look at it

        route_txt = " -> ".join(prev["path"])
        mins = max(1, round(prev["dist"] / WALK_SPEED))

        self.route_lbl.config(text=f"Route: {route_txt}")
        self.dist_lbl.config(text=f"Distance: {prev['dist']} m")
        self.time_lbl.config(text=f"Estimated walking time: {mins} minute(s)")
        self._draw_map(path=prev["path"], src=prev["src"], dest=prev["dest"])

    def _on_ask(self):
        text = self.ask_entry.get().strip()
        if not text or text.startswith("e.g."):
            messagebox.showwarning("Empty question", "Please type a question for the Campus Assistant.")
            return

        src, dest = ai_assistant.ask_campus_assistant(text, self.names)
        if not src or not dest:
            messagebox.showerror("Could not understand",
                                  "Sorry, I could not find two known campus locations in your question.")
            return

        self.src_var.set(src)
        self.dest_var.set(dest)
        self._search(src, dest)

    def _refresh_history(self):
        self.history_box.delete(0, tk.END)
        try:
            rows = database.get_history(limit=10)
        except Exception:
            self.history_box.insert(tk.END, "Could not load history.")
            return

        if not rows:
            self.history_box.insert(tk.END, "No searches yet.")
            return

        for src, dest, dist, route, time in rows:
            self.history_box.insert(tk.END, f"{src} -> {dest}   ({dist} m)")
