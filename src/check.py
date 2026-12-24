from pathlib import Path
import sqlite3
from team import valid, totals

root = Path(__file__).resolve().parent
def sql(name):
    return (root / name).read_text(encoding="utf-8")

pool = set("ABCDEF")
def lineup(ids):
    return [(v, k) for k, v in enumerate(ids, 1)]

assert valid(lineup("ABCDE"), pool)
assert not valid(lineup("ABCD"), pool)
assert not valid(lineup("ABCDA"), pool)
assert not valid(lineup("ABCDG"), pool)
assert not valid(lineup("ABCD") + [("E", 4)], pool)
db = sqlite3.connect(":memory:")
db.executescript(sql("schema.sql"))
with db:
    db.executemany("INSERT INTO player VALUES (?, ?)", [(p,p) for p in pool])
    db.execute("INSERT INTO series VALUES(1, 'Demo', '2026-12-01 18:00')")
    db.executemany("INSERT INTO admitted VALUES(1, ?)", [(p,) for p in pool])

def save(n, ids, won):
    slots = lineup(ids)
    if not valid(slots, pool):
        raise ValueError("Invalid lineup")
    with db:
        db.execute("INSERT INTO game VALUES (1, ?, ?)", (n, won))
        db.executemany("INSERT INTO appearance VALUES (1, ?, ?, ?)",
                       [(n,p,r) for p,r in slots])

save(1, "ABCDE", 1)
save(2, "ABCFE", 0)
save(3, "ABCFE", None)
result = totals(db.execute(sql("results.sql")))
assert result == dict(A=(2,1), B=(2,1), C=(2,1), D=(1,1), E=(2,1), F=(1,0))
for pid, role in [("A", 5), ("E", 4), ("G", 5), ("E", 6)]:
    try:
        with db:
            db.execute("INSERT INTO game VALUES (1, 4, 1)")
            db.executemany("INSERT INTO appearance VALUES (1, 4, ?, ?)",
                           lineup("ABCD") + [(pid,role)])
    except sqlite3.IntegrityError:
        assert not db.execute("SELECT * FROM game WHERE num=4").fetchall()
    else:
        raise AssertionError("Invalid row accepted")
db.close()
for p in sorted(result):
    print(p, *result[p])
