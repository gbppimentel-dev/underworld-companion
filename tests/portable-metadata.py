"""Run the bundled read-only Cocoon queries against an unrelated library layout."""
from pathlib import Path
import re,sqlite3
s=(Path(__file__).resolve().parents[1]/'src/dev/gbppimentel/hades/PlaytimeReader.java').read_text()
queries=re.findall(r'db\.rawQuery\("([^"]+)"',s);assert len(queries)==2
db=sqlite3.connect(':memory:')
db.executescript('CREATE TABLE games(id INTEGER,displayName TEXT,playTimeMinutes INTEGER);CREATE TABLE pending_game_sessions(gameId INTEGER,startTimeMs INTEGER,pauseStartedAtMs INTEGER,excludedDurationMs INTEGER,finalizedAtMs INTEGER,state TEXT,createdAtMs INTEGER);')
db.executemany('INSERT INTO games VALUES(?,?,?)',[(27,'Another Game',900),(318,'hAdEs',42)])
db.executemany('INSERT INTO pending_game_sessions VALUES(?,?,?,?,?,?,?)',[(27,1,None,0,None,'ACTIVE',1),(318,100,None,5,None,'ACTIVE',100),(318,200,250,0,300,'FINALIZED',200)])
assert db.execute(queries[0]).fetchall()==[(318,42)]
assert db.execute(queries[1],('318',)).fetchall()==[(100,None,5)]
db.execute('INSERT INTO games VALUES(999,"Hades",10)');assert len(db.execute(queries[0]).fetchall())==2
assert 'c.moveToNext())gameId=-1' in s and 'OPEN_READONLY' in s
print('PASS: actual Cocoon queries use a discovered game ID, handle case, select the matching live session and decline ambiguous Hades entries')
