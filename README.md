# Campus Navigation and Shortest Path Finder

BCA Data Structures mini project. Models a fictional campus as a
weighted graph and finds the shortest walking route between two points
using Dijkstra's algorithm.

## Running it

Needs Python 3 (Tkinter comes with it by default on most installs).

```
python main.py
```

First run creates `campus.db` automatically with a sample layout (Main
Gate, Library, Canteen, Computer Lab, Admin Block, Auditorium, Sports
Ground, Parking).

## Files

- `main.py` - starts the app
- `database.py` - SQLite setup + read/write functions
- `graph.py` - Graph class (adjacency list), built from the DB
- `dijkstra.py` - Dijkstra's algorithm, uses heapq as the priority queue
- `ai_assistant.py` - parses a plain-English question into source/destination
- `gui.py` - the Tkinter window (map, dropdowns, results, history)

## Changing the map

Edit the `locs` and `paths` lists in `add_default_data()` inside
`database.py`, delete `campus.db`, and run again. Or just open
`campus.db` in any SQLite browser and edit the rows directly.

## Data structures used

- Adjacency list (`graph.py`) - represents the campus graph
- Min-heap / priority queue (`dijkstra.py`, `heapq`) - picks the next
  closest location while running Dijkstra
- List - dropdown values, DB rows, the path itself
- Stack (`gui.py`, `Stack` class) - lets the Back button step through
  routes viewed in the current session, LIFO order

## AI Campus Assistant

Type something like *"What's the shortest way from the library to the
computer lab?"* into the box at the bottom. It only figures out which
two locations you mean - the path is still calculated by `dijkstra.py`,
not by AI. Works fully offline by default. If you want to try a real AI
API instead, `call_api()` in `ai_assistant.py` is used automatically
when an `ANTHROPIC_API_KEY` environment variable is set.
