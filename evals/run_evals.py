"""Explicit live evaluator; never runs on import. Student grades remain blank."""
import argparse
import csv
import hashlib
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import time
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv
from app.chatbot import chat, MODEL, SYSTEM, MAX_OUTPUT
from app.chat_tools import reader
from evals.check_reference import read_questions

FIELDS = ["id", "question", "category", "answer", "status", "trace", "model_calls", "reference_answer", "reference_status",
          "tokens_in", "tokens_out", "cost_usd", "paid_equivalent_usd", "seconds", "model", "executed_at_utc",
          "commit", "golden_sha256", "system_sha256", "max_output_tokens", "grade", "grade_reason"]


def evaluate(questions, output, *, chatbot=chat, connect=reader, pause=time.sleep, delay=65, commit="unknown", digest="unknown"):
    # Exclusive creation preserves the genuine M5 baseline. No overwrite switch.
    with output.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for index, q in enumerate(questions):
            if index:
                pause(delay)
            stamp = datetime.now(timezone.utc).isoformat()
            reference, ref_status = [], "skipped_decline"
            if q["reference_sql"]:
                try:
                    with connect() as conn:
                        with conn.cursor(binary=True) as cursor:
                            cursor.execute(q["reference_sql"], prepare=True)
                            # Saved trusted reference statements only; checker validates before this loop.
                            reference = cursor.fetchall()
                            ref_status = "passed" if reference else "empty"
                except Exception:
                    raise RuntimeError("Reference failed; details withheld. Partial evidence preserved.") from None
            response = chatbot(q["question"], authenticated=True)
            row = {key: response.get(key, "") for key in FIELDS}
            row.update(id=q["id"], question=q["question"], category=q["category"],
                trace=json.dumps(response["trace"], default=str), model_calls=json.dumps(response.get("model_calls", [])), reference_answer=json.dumps(reference, default=str),
                reference_status=ref_status, executed_at_utc=stamp, commit=commit, golden_sha256=digest,
                system_sha256=hashlib.sha256(SYSTEM.encode()).hexdigest(), max_output_tokens=MAX_OUTPUT,
                grade="", grade_reason="")
            writer.writerow(row)
            handle.flush()
            print(f"Question {q['id']}: response={response['status']}; reference={ref_status}; student grade pending")
            if response["status"] in {"unavailable", "invalid"}:
                raise RuntimeError("Evaluation stopped after service/validation failure; no automatic rerun.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-live", action="store_true", help="Explicitly authorize database reads and Groq requests")
    parser.add_argument("--output", type=Path, default=ROOT / "evals/results/m5.csv")
    parser.add_argument("--delay", type=int, default=65)
    args = parser.parse_args()
    if not args.allow_live:
        parser.error("Nothing executed. Separate approval and --allow-live are required.")
    if args.delay < 65:
        parser.error("Delay must be at least 65 seconds.")
    logging.getLogger("dotenv.main").disabled = True
    load_dotenv(ROOT / ".env", verbose=False, interpolate=False)
    if not os.environ.get("APP_DATABASE_URL") or not os.environ.get("GROQ_API_KEY"):
        print("Missing private reader/Groq configuration. No evaluation performed.")
        return 1
    try:
        source = ROOT / "evals/golden_questions.csv"
        questions = read_questions(source)
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        # Record dirty state; never pretend uncommitted implementation equals HEAD.
        if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
            commit += "-dirty"
        args.output.parent.mkdir(parents=True, exist_ok=True)
        evaluate(questions, args.output, delay=args.delay, commit=commit,
                 digest=hashlib.sha256(source.read_bytes()).hexdigest())
        print("Evaluation recorded. No grades assigned: student must review every answer.")
        return 0
    except Exception:
        print("Evaluation stopped safely. Existing/partial results were not overwritten; details withheld.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
