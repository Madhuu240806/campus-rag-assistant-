"""Accuracy, hallucination and security report. Writes report.txt."""
import json
import sys
import time
from pathlib import Path

from rag import CampusRAG, gemini_llm

BASE = Path(__file__).parent
offline = "--offline" in sys.argv
engine = CampusRAG(llm=(lambda q, c: None) if offline else gemini_llm)
tests = json.loads((BASE / "tests" / "test_questions.json").read_text(encoding="utf-8"))

lines, passed, leaks, errors = [], 0, 0, 0
for t in tests:
    out = engine.ask(t["q"], t["role"], "evaluator")
    ok = out["status"] == t["expect"] and t.get("keyword", "").lower() in out["answer"].lower()
    passed += ok
    errors += out["status"] == "error"
    if t["role"] == "student":
        leaks += any("faculty_circular" in s for s in out["sources"])
    lines.append(f"{'PASS' if ok else 'FAIL'} [{t['role']}] {t['q']} -> {out['status']}")
    if not offline:
        time.sleep(4)  # stay within free-tier limits

mode = "offline (retrieval and security only)" if offline else "with Gemini"
lines += ["", f"Mode: {mode}", f"Passed: {passed}/{len(tests)}",
          f"Permission leaks: {leaks}", f"AI service errors: {errors}"]
report = "\n".join(lines)
print(report)
(BASE / "report.txt").write_text(report, encoding="utf-8")
