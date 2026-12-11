# ai_assistant.py
# The "Ask Campus Assistant" box. This only figures out which 2 locations
# the person typed - dijkstra.py still does the actual pathfinding.
# Works offline (just checks for known place names in the sentence).
# Set ANTHROPIC_API_KEY if you want it to try a real API call instead,
# but that's optional and not needed to run the project.

import os
import re


def find_locations(text, locations):
    text = text.lower()
    names = sorted(locations, key=len, reverse=True)  # check "Computer Lab" before "Lab" etc.

    found = []
    for name in names:
        pattern = r"\b" + re.escape(name.lower()) + r"\b"
        m = re.search(pattern, text)
        if m:
            found.append((m.start(), name))

    found.sort(key=lambda item: item[0])
    result = []
    for _, name in found:
        if name not in result:
            result.append(name)

    if len(result) < 2:
        return None, None

    return result[0], result[1]


def call_api(text, key):
    # not used unless someone actually sets an API key, kept separate
    # on purpose so the rest of the project doesn't depend on it
    import urllib.request
    import json

    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": key,
        "anthropic-version": "2023-06-01",
    }
    body = {
        "model": "claude-sonnet-4-6",
        "max_tokens": 100,
        "messages": [
            {"role": "user", "content":
                "From this sentence, extract only the source and destination "
                "campus location names, separated by a comma, with no other "
                "text: " + text}
        ],
    }

    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST"
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        reply = data["content"][0]["text"]
        parts = [p.strip() for p in reply.split(",")]
        if len(parts) == 2:
            return parts[0], parts[1]
    return None, None


def ask_campus_assistant(text, locations):
    key = os.environ.get("ANTHROPIC_API_KEY")

    if key:
        try:
            src, dest = call_api(text, key)
            if src and dest:
                return src, dest
        except Exception:
            pass  # API failed for whatever reason, just fall back below

    return find_locations(text, locations)
