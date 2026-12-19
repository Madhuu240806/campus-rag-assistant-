"""1000 questions, 100 at a time, against the search engine (no AI calls)."""
import time
from concurrent.futures import ThreadPoolExecutor

from rag import CampusRAG

engine = CampusRAG(llm=lambda q, c: None)


def one(i):
    start = time.perf_counter()
    try:
        ok = engine.ask("What is the minimum attendance?", "student", f"load{i}")["status"] == "answered"
    except Exception as error:
        print(error)
        ok = False
    return ok, time.perf_counter() - start


begin = time.perf_counter()
with ThreadPoolExecutor(max_workers=100) as pool:
    results = list(pool.map(one, range(1000)))
times = sorted(t for _, t in results)
print(f"Successful: {sum(ok for ok, _ in results)}/1000")
print(f"Total time: {time.perf_counter() - begin:.1f} s")
print(f"95% of requests finished within {times[949]:.2f} s")
