#!/usr/bin/env python3
"""Cross-run memory proof, two separate processes.

Run 1 saves a fact. Run 2 is a brand new process that knows nothing
except the Memoria API key, and recalls the fact.

    export MEMORIA_API_KEY=mem_your_own_key
    python3 demo_cross_run.py save
    python3 demo_cross_run.py recall
"""
import json
import sys

from memoria_crewai import MemoriaClient

NOTE = "CrewAI Memoria starter cross-run test: the launch code word is kestrel."


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("save", "recall"):
        sys.exit("usage: demo_cross_run.py save|recall")
    try:
        client = MemoriaClient()
    except RuntimeError as exc:
        sys.exit(str(exc))
    if sys.argv[1] == "save":
        result = client.save(NOTE, "Framework starter integration test run 1",
                             "crewai/cross-run-test")
        print(json.dumps({
            "memory_id": result.get("memory_id"),
            "verification": result.get("verification"),
            "receipt_status": (result.get("receipt") or {}).get("status"),
        }, indent=2))
        if not result.get("receipt"):
            sys.exit("save succeeded but Memoria returned no receipt")
        with open("receipt.json", "w") as fh:
            json.dump(result["receipt"], fh, indent=2)
        print("receipt.json written")
    elif sys.argv[1] == "recall":
        result = client.find("launch code word", limit=3)
        print(json.dumps(result, indent=2)[:2000])
        assert "kestrel" in json.dumps(result), "recall failed"
        print("PASS: a fresh process recalled the saved fact")


if __name__ == "__main__":
    main()
