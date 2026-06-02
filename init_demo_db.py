import sqlite3


conn = sqlite3.connect("demo.db")
cur = conn.cursor()

cur.execute(
    """
    CREATE TABLE IF NOT EXISTS access_log (
        id INTEGER PRIMARY KEY,
        ip TEXT,
        path TEXT,
        status INT,
        ts TEXT
    )
    """
)

sample = [
    ("1.2.3.4", "/admin", 404, "2026-05-14 10:00"),
    ("1.2.3.4", "/login", 200, "2026-05-14 10:01"),
    ("5.6.7.8", "/admin", 404, "2026-05-14 10:05"),
    ("9.9.9.9", "/.env", 404, "2026-05-14 10:10"),
    ("9.9.9.9", "/wp-admin", 404, "2026-05-14 10:11"),
]

cur.executemany("INSERT INTO access_log(ip,path,status,ts) VALUES(?,?,?,?)", sample)
conn.commit()
conn.close()

print("demo.db created")
