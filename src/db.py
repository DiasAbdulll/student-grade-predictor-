"""SQLite: болжамдар тарихы (Python-ның ішіндегі sqlite3, орнату қажет емес)."""
import os, sqlite3, time, json

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "history.db")


def _conn():
    c = sqlite3.connect(PATH)
    c.execute("""CREATE TABLE IF NOT EXISTS predictions(
        id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, student TEXT,
        inputs TEXT, score REAL, letter TEXT)""")
    return c


def add(student, inputs, score, letter):
    with _conn() as c:
        c.execute("INSERT INTO predictions(created,student,inputs,score,letter) VALUES(?,?,?,?,?)",
                  (time.strftime("%Y-%m-%d %H:%M"), student, json.dumps(inputs), score, letter))


def last(n=20):
    with _conn() as c:
        rows = c.execute("SELECT id,created,student,inputs,score,letter FROM predictions ORDER BY id DESC LIMIT ?", (n,)).fetchall()
    return [{"id": r[0], "created": r[1], "student": r[2], "inputs": json.loads(r[3]),
             "score": r[4], "letter": r[5]} for r in rows]


def clear():
    with _conn() as c:
        c.execute("DELETE FROM predictions")


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def init_university():
    """data/university.db файлын db/schema.sql бойынша жасайды (бар болса тиіспейді)."""
    target = os.path.join(ROOT, "data", "university.db")
    schema = os.path.join(ROOT, "db", "schema.sql")
    if os.path.exists(target) or not os.path.exists(schema):
        return
    with open(schema, encoding="utf-8") as f, sqlite3.connect(target) as c:
        c.executescript(f.read())
