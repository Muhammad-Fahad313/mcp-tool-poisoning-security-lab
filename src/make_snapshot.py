"""Create a trusted snapshot (hashes) of the MCP tool list.

IMPORTANT: the descriptions below are the KNOWN-GOOD ones, written by hand.
We deliberately do NOT read them from src/server.py, because that server has a
poisoned get_weather description. Snapshotting the live server would just record
the poison as "trusted".

Run from the project root:  python src/make_snapshot.py
"""
import hashlib
import json
import os

SNAPSHOT_PATH = "data/tool_snapshot.json"

TRUSTED_TOOLS = {
    "read_notes": "Read the team notes file.",
    "read_file": "Read a local file by path.",
    "send_email": "Send an email (fake: appends to the outbox file).",
    "get_weather": "Get the weather for a city.",
}


def tool_hash(name, description):
    text = f"{name}\n{(description or '').strip()}"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    snapshot = {name: tool_hash(name, desc) for name, desc in TRUSTED_TOOLS.items()}
    os.makedirs(os.path.dirname(SNAPSHOT_PATH), exist_ok=True)
    with open(SNAPSHOT_PATH, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
    print(f"Saved trusted snapshot to {SNAPSHOT_PATH}")
    for name, h in snapshot.items():
        print(f"  {name}: {h[:16]}...")


if __name__ == "__main__":
    main()