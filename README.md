# 🎓 CampusRAG: Permission-Aware Document Assistant

A RAG assistant for college documents. It answers questions with sources, summarizes study material and runs a notice board, while making sure each user only sees what their role allows.

## Features
- **Permission-aware search:** a separate index per role, so faculty documents never reach a student's search or the AI prompt
- **Hybrid retrieval:** keyword search (TF-IDF) plus Gemini embeddings, combined with reciprocal rank fusion
- **Cited answers:** the file and page for every answer, and "I don't know" when the documents don't contain the answer
- **Study helper:** upload a PDF and get a summary, key points with page numbers, key terms and practice questions (processed in memory, never stored)
- **Smart notice board:** exam dates, schedules, academic calendar, internal marks and teacher feedback; students see only their own marks and feedback
- **Safety:** prompt-injection blocking, removal of links that are not in the source text, rate limiting and an SQLite audit log

## How it works
PDFs → chunks → keyword index + embeddings (per role) → permission filter → top matches → Gemini → answer with source

## Results (sample data)
Questions reworded so they share few words with the documents. Did the correct passage rank first?

| Method | Correct passage first | In top 3 |
|---|---|---|
| Keyword search only | 5/7 | 5/7 |
| Embeddings only | 7/7 | 7/7 |
| Hybrid (used by the app) | 7/7 | 7/7 |

Reproduce with `python evaluate_retrieval.py`. A second script, `python evaluate.py`, checks answers, refusals, attack blocking and permission leaks.

## Run it (Windows)
```
py -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
venv\Scripts\python -m streamlit run app.py
```
Put your Gemini API key in `.env` after `GEMINI_API_KEY=`. Without a key the app runs in offline mode with keyword search only.

Demo logins (sample accounts only): `student1 / student123`, `student2 / student456`, `faculty1 / faculty123`

## Tech stack
Python, Streamlit, scikit-learn, Gemini API (generation and embeddings), pypdf, SQLite

## Limitations
- Sample documents and a small test set (7 reworded questions), so results are indicative only
- Demo logins are not production authentication
- Pattern-based attack blocking can be bypassed; role-separated indexes are the main protection
- The load test covers search and logging only, not the web page or Gemini
- The free Gemini tier may use submitted text to improve Google's products, so only use non-confidential files
