"""Локальный журнал тренировок одной команды."""
import sqlite3
from datetime import datetime
from pathlib import Path
from team import valid, totals

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT.parent / "team.sqlite3"


def connect(path):
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys = ON")
    if not db.execute("SELECT 1 FROM sqlite_master WHERE name='player'").fetchone():
        db.executescript("BEGIN;\n" + (ROOT / "schema.sql").read_text("utf-8") + "\nCOMMIT;")
    db.execute("CREATE TABLE IF NOT EXISTS archived(pid TEXT PRIMARY KEY REFERENCES player(id))")
    return db


def archive(db, pid, remove):
    with db:
        db.execute("INSERT OR IGNORE INTO archived VALUES(?)" if remove
                   else "DELETE FROM archived WHERE pid=?", (pid,))


def active(db):
    return dict(db.execute("SELECT id,nickname FROM player WHERE id NOT IN (SELECT pid FROM archived) ORDER BY rowid"))


def roster(db):
    return dict(db.execute("SELECT id,nickname FROM player ORDER BY rowid"))


def add(db, name):
    name = name.strip()
    if not 1 <= len(name) <= 24 or not name.isprintable():
        raise ValueError("Введите ник длиной от 1 до 24 символов.")
    if name.casefold() in {n.casefold() for n in roster(db).values()}:
        raise ValueError("Такой ник уже есть.")
    with db:
        db.execute("INSERT INTO player VALUES (?,?)", (str(len(roster(db))+1), name))


def schedule(db, opponent, date, ids):
    date = datetime.strptime(date, "%d.%m.%Y %H:%M").isoformat(" ", "minutes")
    if not opponent.strip() or len(opponent) > 40 or not opponent.isprintable():
        raise ValueError("Введите название соперника до 40 символов.")
    if len(set(ids)) < 5 or len(ids) != len(set(ids)) or not set(ids) <= active(db).keys():
        raise ValueError("Нужно минимум пять разных игроков из списка.")
    with db:
        sid = db.execute("INSERT INTO series(opponent, starts_at) VALUES (?,?)",
                         (opponent.strip(), date)).lastrowid
        db.executemany("INSERT INTO admitted VALUES (?,?)", [(sid, i) for i in ids])
    return sid


def pool(db, sid):
    return {r[0] for r in db.execute("SELECT pid FROM admitted WHERE sid=?", (sid,))}


def record(db, sid, ids, won):
    slots = [(p, i) for i, p in enumerate(ids, 1)]
    if not valid(slots, pool(db, sid) & active(db).keys()):
        raise ValueError("Нужны пять разных игроков из заявки.")
    if won not in (0, 1):
        raise ValueError("Результат должен быть 1 или 0.")
    with db:
        num = db.execute("SELECT coalesce(max(num),0)+1 FROM game WHERE sid=?", (sid,)).fetchone()[0]
        db.execute("INSERT INTO game VALUES (?,?,?)", (sid, num, won))
        db.executemany("INSERT INTO appearance VALUES (?,?,?,?)",
                       [(sid, num, p, role) for p, role in slots])
    return num


def demo(db):
    for name in ("Искра", "North", "Клён", "Echo", "Wave", "Frost"):
        add(db, name)
    sid = schedule(db, "Орбита", "01.12.2026 18:00", list(roster(db)))
    record(db, sid, list("12345"), 1)
    record(db, sid, list("12365"), 0)


def stats(db):
    counts = totals(db.execute((ROOT / "results.sql").read_text("utf-8")))
    games, wins = db.execute("SELECT count(won),coalesce(sum(won),0) FROM game").fetchone()
    print(f"\nКоманда   Карт {games}   Побед {wins}   Поражений {games-wins}")
    print(f"{'№':<5}{'Игрок':<26}  Карты  Победы  Доля побед")
    for pid, name in roster(db).items():
        n, w = counts.get(pid, (0, 0))
        rate = f"{100*w/n:.1f}%" if n else "нет данных"
        print(f"{pid:<5}{name:<26}{n:>7}{w:>8}  {rate}")


def calendar(db, details=False):
    names = roster(db)
    events = db.execute("SELECT id,opponent,starts_at FROM series ORDER BY starts_at,id").fetchall()
    if not events:
        print("Встреч пока нет. Создайте встречу в пункте 3.")
    for sid, rival, date in events:
        games = db.execute("SELECT num,won FROM game WHERE sid=? AND won IS NOT NULL ORDER BY num",
                           (sid,)).fetchall()
        w = sum(result for _, result in games)
        print(f"\n№{sid}   {date}   {rival}   {w}:{len(games)-w}")
        if details:
            for num, won in games:
                players = db.execute("SELECT pid FROM appearance WHERE sid=? AND num=? ORDER BY role",
                                     (sid, num))
                print(f"  Карта {num} · {'Победа' if won else 'Поражение'} · " +
                      " / ".join(names[p] for p, in players))
    return bool(events)


def ask(label):
    value = input(label + " > ").strip()
    if value == "-":
        raise ValueError("Действие отменено.")
    return value


def menu(db):
    while True:
        print("\nУПРАВЛЕНИЕ КИБЕРСПОРТИВНОЙ КОМАНДОЙ")
        print("1  Игроки и статистика     2  Добавить игрока")
        print("3  Назначить встречу       4  Записать карту")
        print("5  Календарь и история     0  Выход")
        try:
            choice = input("Выбор > ").strip()
            if choice == "0":
                return
            if choice == "1":
                stats(db)
            elif choice == "2":
                add(db, ask("Ник игрока"))
                print("Игрок добавлен.")
            elif choice == "3":
                stats(db)
                if len(active(db)) < 5:
                    print("Сначала добавьте не менее пяти игроков.")
                    continue
                rival = ask("Соперник")
                date = ask("Дата и время (ДД.ММ.ГГГГ ЧЧ:ММ)")
                try:
                    datetime.strptime(date, "%d.%m.%Y %H:%M")
                except ValueError:
                    raise ValueError("Проверьте дату и время. Пример 01.12.2026 18:00.")
                ids = ask("Номера участников и запасных через пробел (Enter — все)").split()
                print("Создана встреча №", schedule(db, rival, date, ids or list(active(db))))
            elif choice == "4":
                if not calendar(db):
                    continue
                sid = ask("Номер встречи")
                allowed = pool(db, sid) & active(db).keys()
                if not allowed:
                    raise ValueError("Встреча не найдена.")
                print("   ".join(f"{i} {n}" for i,n in roster(db).items() if i in allowed))
                ids = ask("Пять номеров по позициям 1–5 через пробел").split()
                if not valid([(p,i) for i,p in enumerate(ids,1)], allowed):
                    raise ValueError("Нужны пять разных игроков из заявки.")
                result = ask("1 — победа, 0 — поражение")
                if result not in ("0","1"):
                    raise ValueError("Введите 1 или 0.")
                print("Записана карта №", record(db, sid, ids, int(result)))
            elif choice == "5":
                calendar(db, True)
            else:
                print("Выберите пункт от 0 до 5.")
        except (ValueError, sqlite3.Error) as error:
            print(error)


if __name__ == "__main__":
    print("Для отмены действия введите один знак минуса.")
    try:
        mode = input("1  Моя команда (сохранение)    2  Демо без сохранения    0  Выход\nРежим > ").strip()
        if mode in ("1", "2"):
            db = connect(":memory:" if mode == "2" else DATABASE)
            try:
                if mode == "2":
                    demo(db)
                    calendar(db, True)
                    stats(db)
                menu(db)
            finally:
                db.close()
    except (KeyboardInterrupt, EOFError):
        print()
    except sqlite3.Error as error:
        print("Ошибка базы данных:", error)
