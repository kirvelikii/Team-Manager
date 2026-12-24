PRAGMA foreign_keys = ON;
CREATE TABLE player(
  id TEXT PRIMARY KEY NOT NULL, nickname TEXT NOT NULL
);
CREATE TABLE series(
  id INTEGER PRIMARY KEY, opponent TEXT NOT NULL,
  starts_at TEXT NOT NULL
);
CREATE TABLE admitted(
  sid INTEGER NOT NULL REFERENCES series(id),
  pid TEXT NOT NULL REFERENCES player(id),
  PRIMARY KEY(sid, pid)
);
CREATE TABLE game(
  sid INTEGER NOT NULL REFERENCES series(id),
  num INTEGER NOT NULL CHECK(num > 0),
  won INTEGER CHECK(won IN (0, 1)),
  PRIMARY KEY(sid, num)
);
CREATE TABLE appearance(
  sid INTEGER NOT NULL, num INTEGER NOT NULL,
  pid TEXT NOT NULL, role INTEGER NOT NULL
    CHECK(role BETWEEN 1 AND 5),
  PRIMARY KEY(sid, num, pid),
  UNIQUE(sid, num, role),
  FOREIGN KEY(sid, num) REFERENCES game(sid, num),
  FOREIGN KEY(sid, pid) REFERENCES admitted(sid, pid)
);
