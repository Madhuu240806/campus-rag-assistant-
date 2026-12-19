# 🎓 CampusRAG: Permission-Aware Document Assistant

A RAG chatbot for college documents. Students and faculty only get answers from files they may read.

## Features
- Login with student and faculty roles (demo accounts)
- Separate search index per role
- Answers with file and page sources; refuses when nothing matches
- Basic prompt-injection blocking and removal of unknown links
- Rate limiting and SQLite audit log
- Evaluation and load-test scripts

## Run (Windows, VS Code terminal, inside this folder)
    py -m venv venv
    venv\Scripts\python -m pip install -r requirements.txt
    copy .env.example .env
    venv\Scripts\python -m streamlit run app.py

If `py` is not recognised, use `python`. Put your Gemini key in `.env`. Without a key the app runs in offline mode and shows the best matching passage.

Demo logins: `student1 / student123`, `faculty1 / faculty123`

## Test
    venv\Scripts\python evaluate.py --offline
    venv\Scripts\python evaluate.py
    venv\Scripts\python load_test.py

## How it works
PDFs → chunks → TF-IDF index per role → top matches → Gemini → answer with sources

## Limitations
- The sample documents are made up
- Demo logins are not production authentication
- Pattern-based attack blocking can be bypassed; role-separated indexes are the main protection
- TF-IDF matches words, not meaning
- The load test covers search and logging only, not the web page or Gemini
- With the free Gemini tier, do not upload private documents
