"""Before/after test: does keyword search find the right passage when the question
uses different words than the document? Run: python evaluate_retrieval.py
Needs GEMINI_API_KEY (embeddings). Edit TESTS to match your own PDFs."""
from rag import CampusRAG

# (question in different words, role, text the correct passage must contain)
TESTS = [
    ("How many days can I keep a book from the library?", "student", "14 days"),
    ("At what time do I need to be back in the dorm?", "student", "9 PM"),
    ("What percentage of classes must I attend to be allowed to sit exams?", "student", "75 percent"),
    ("Until what hour is the reading room open in the evening?", "student", "8 PM"),
    ("How many books am I allowed to take home at once?", "student", "3 books"),
    ("By when do examiners hand in the test papers?", "faculty", "10 days"),
    ("How often do teachers meet to review progress?", "faculty", "first Friday"),
]
NOT_IN_DOCS = ["What is the capital of France?", "What is the hostel fee?", "Who is the principal?"]

engine = CampusRAG(llm=lambda q, c: None)
if engine.indexes["student"][3] is None:
    raise SystemExit("Embeddings are not available. Check GEMINI_API_KEY in .env and try again.")

print(f"{'Method':<12} {'Top-1 correct':<15} Top-3 correct")
summary = {}
for mode in ("tfidf", "embedding", "hybrid"):
    top1 = top3 = 0
    for question, role, needle in TESTS:
        hits = engine.retrieve(question, role, top_k=3, mode=mode)
        found = [needle.lower() in c["text"].lower() for c, _ in hits]
        top1 += bool(found and found[0])
        top3 += any(found)
    summary[mode] = (top1, top3)
    print(f"{mode:<12} {top1}/{len(TESTS):<13} {top3}/{len(TESTS)}")

print("\nSimilarity of questions that are NOT in the documents (calibration):")
for question in NOT_IN_DOCS:
    kw, sem = engine.similarity_scores(question, "student")
    print(f"  keyword {kw:.2f}  meaning {sem:.2f}  {question}")
print("\nSimilarity of questions that ARE in the documents:")
for question, role, _ in TESTS[:3]:
    kw, sem = engine.similarity_scores(question, role)
    print(f"  keyword {kw:.2f}  meaning {sem:.2f}  {question}")
print(f"\nCurrent thresholds: keyword >= 0.12, meaning >= {__import__('rag').EMB_MIN}")