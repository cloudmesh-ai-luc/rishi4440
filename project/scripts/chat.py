"""Ask the Log Investigator from a terminal."""
import argparse
import json
import os
import sys
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

STATUS_MESSAGES = {
    "insufficient_evidence": "No matching log evidence was found.",
    "ai_unavailable": "Ollama is unavailable. Logs continue to be collected.",
}


def terminal_text(value):
    return "".join(
        char if char in "\n\t" or not unicodedata.category(char).startswith("C") else "?"
        for char in str(value)
    )


def ask(base_url, question):
    if len(question) > 2000:
        print("Questions must be 2,000 characters or fewer.", file=sys.stderr)
        return 2
    request = Request(
        f"{base_url.rstrip('/')}/question",
        data=json.dumps({"question": question}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        try:
            response = urlopen(request, timeout=120)
        except HTTPError as error:
            if error.code != 503:
                error.close()
                raise
            response = error
        with response:
            result = json.load(response)
    except (ValueError, TimeoutError, URLError) as error:
        print(f"Request failed: {terminal_text(error)}", file=sys.stderr)
        return 1

    status = result["status"]
    print(terminal_text(result["answer"] or STATUS_MESSAGES.get(status, status)))
    if result["evidence"]:
        print("\nEvidence")
        for entry in result["evidence"]:
            print(terminal_text(
                f"  [{entry['entry']}] {entry['service']} · {entry['timestamp'] or 'Time unavailable'}"
            ))
            for line in terminal_text(entry["excerpt"]).splitlines():
                print(f"      {line}")
    return 1 if status == "ai_unavailable" else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", help="Ask once and exit")
    parser.add_argument("--url", default=os.getenv("INVESTIGATOR_URL", "http://127.0.0.1:8800"))
    args = parser.parse_args()

    if args.question is not None:
        question = args.question.strip()
        if not question:
            parser.error("question cannot be blank")
        return ask(args.url, question)

    print("Log Investigator\nAsk a question about your logs. Type /quit to exit.\n")
    while True:
        try:
            question = input("You > ").strip()
            if question.lower() in {"/quit", "/exit"}:
                return 0
            if question:
                print("\nInvestigator")
                ask(args.url, question)
                print()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0


if __name__ == "__main__":
    sys.exit(main())
