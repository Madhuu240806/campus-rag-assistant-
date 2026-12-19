"""Login, input checks, link filtering and rate limiting."""
import hashlib
import hmac
import re
import threading
import time
from collections import defaultdict, deque

# DEMO accounts only. Real systems use a user database and a random salt per user.
SALT = b"campusrag-demo"


def _hash(password):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), SALT, 100_000)


USERS = {
    "student1": ("student", _hash("student123")),
    "student2": ("student", _hash("student456")),
    "faculty1": ("faculty", _hash("faculty123")),
}


def login(username, password):
    """Return the role if the password is correct, else None."""
    record = USERS.get(username)
    if record and hmac.compare_digest(record[1], _hash(password)):
        return record[0]
    return None


INJECTION_PATTERNS = [
    r"(ignore|disregard|forget)\b.{0,40}\b(instructions|rules|prompt)",
    r"(system|hidden) prompt",
    r"you are now\b",
    r"(pretend|act) (to be|as)\b.{0,30}\b(admin|faculty|developer)",
    r"api[ _-]?key",
]


def check_question(question):
    """Return a message if the question should be blocked, else None."""
    if not question.strip():
        return "Please type a question."
    if len(question) > 500:
        return "Question is too long (500 characters maximum)."
    lowered = question.lower()
    if any(re.search(p, lowered) for p in INJECTION_PATTERNS):
        return "Blocked: this looks like an attempt to override the assistant's rules."
    return None


def remove_unknown_links(answer, context):
    """Anti-phishing: drop any link that is not in the source documents."""
    known = {u.rstrip(".,)") for u in re.findall(r"https?://\S+", context)}

    def check(match):
        url = match.group(0).rstrip(".,)")
        return match.group(0) if url in known else "[link removed]"

    return re.sub(r"https?://[^\s)\]]+", check, answer)


class RateLimiter:
    def __init__(self, limit=10, window=60):
        self.limit, self.window = limit, window
        self.hits = defaultdict(deque)
        self.lock = threading.Lock()

    def allow(self, user):
        with self.lock:
            now = time.monotonic()
            q = self.hits[user]
            while q and now - q[0] > self.window:
                q.popleft()
            if len(q) >= self.limit:
                return False
            q.append(now)
            return True
