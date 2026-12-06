"""Durable policy registry with independent holdout evidence and CAS release."""
import sqlite3,secrets,time,json
from contextlib import contextmanager
from dataclasses import asdict
from .core import Policy,canonical,digest,markets,search,gate,evaluate
class Conflict(ValueError):pass
class Registry:
    def __init__(self,path):
        self.path=str(path)
        with self.tx() as db:
            for sql in (
              "CREATE TABLE IF NOT EXISTS policy(id TEXT PRIMARY KEY,body TEXT NOT NULL)",
              "CREATE TABLE IF NOT EXISTS active(k INTEGER PRIMARY KEY CHECK(k=1),id TEXT NOT NULL REFERENCES policy(id))",
              "CREATE TABLE IF NOT EXISTS study(id TEXT PRIMARY KEY,baseline TEXT NOT NULL REFERENCES policy(id),candidate TEXT NOT NULL REFERENCES policy(id),report TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('pending','rejected','promoted','rolled_back')),created INTEGER NOT NULL)",
              "CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY AUTOINCREMENT,action TEXT NOT NULL,ref TEXT NOT NULL,at INTEGER NOT NULL,prev TEXT NOT NULL,hash TEXT NOT NULL)"):
                db.execute(sql)
            p=Policy();self._save(db,p);db.execute("INSERT OR IGNORE INTO active VALUES(1,?)",(p.id,))
    @contextmanager
    def tx(self):
        db=sqlite3.connect(self.path,timeout=10,isolation_level=None);db.row_factory=sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON");db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA synchronous=FULL");db.execute("BEGIN IMMEDIATE")
            yield db;db.commit()
        except BaseException:db.rollback();raise
        finally:db.close()
    def _save(self,db,p):
        db.execute("INSERT OR IGNORE INTO policy VALUES (?,?)",(p.id,canonical(asdict(p))))
    def _active(self,db):
        row=db.execute("SELECT body FROM policy JOIN active USING(id)").fetchone()
        return Policy(**json.loads(row[0]))
    def active(self):
        with self.tx() as db:return self._active(db)
    def _audit(self,db,action,ref):
        last=db.execute("SELECT hash FROM audit ORDER BY seq DESC LIMIT 1").fetchone()
        prev=last[0] if last else "0"*64;at=time.time_ns()
        db.execute("INSERT INTO audit(action,ref,at,prev,hash) VALUES(?,?,?,?,?)",(action,ref,at,prev,digest([action,ref,at,prev])))
    def experiment(self,n=60,proposer=None):
        if type(n) is not int or not 24<=n<=500:raise ValueError("24..500 markets")
        baseline=self.active();train=secrets.randbits(64);hold=secrets.randbits(64)
        data=markets(train,n)
        candidate=proposer(baseline,evaluate(baseline,data)[0]) if proposer else search(data)
        if not isinstance(candidate,Policy):raise ValueError("invalid proposal")
        result=gate(baseline,candidate,markets(hold,n))
        result.update({"train_seed":train,"holdout_seed":hold,"baseline_policy":asdict(baseline),"candidate_policy":asdict(candidate),
                       "proposal":"model" if proposer else "catalog","n":n})
        eid=secrets.token_hex(16)
        with self.tx() as db:
            if self._active(db).id!=baseline.id:raise Conflict("baseline changed")
            count=db.execute("SELECT count(*) FROM study WHERE baseline=?",(baseline.id,)).fetchone()[0]
            if count>=3:raise Conflict("three study limit per baseline")
            self._save(db,candidate)
            db.execute("INSERT INTO study VALUES(?,?,?,?,?,?)",(eid,baseline.id,candidate.id,canonical(result),"pending" if result["passed"] else "rejected",time.time_ns()))
            self._audit(db,"evaluate",eid)
        return self.get(eid)
    def get(self,eid):
        with self.tx() as db:
            row=db.execute("SELECT * FROM study WHERE id=?",(eid,)).fetchone()
            if not row:raise KeyError(eid)
            obj=dict(row);obj["report"]=json.loads(obj["report"]);return obj
    def history(self):
        with self.tx() as db:return [dict(x) for x in db.execute("SELECT id,baseline,candidate,status,created FROM study ORDER BY created DESC LIMIT 100")]
    def promote(self,eid,expected):
        with self.tx() as db:
            row=db.execute("SELECT * FROM study WHERE id=?",(eid,)).fetchone()
            if not row:raise KeyError(eid)
            if row["status"]!="pending" or not json.loads(row["report"])["passed"]:raise Conflict("not eligible")
            if row["baseline"]!=expected or self._active(db).id!=expected:raise Conflict("stale baseline")
            db.execute("UPDATE active SET id=? WHERE k=1",(row["candidate"],))
            db.execute("UPDATE study SET status='promoted' WHERE id=?",(eid,));self._audit(db,"promote",eid)
        return self.get(eid)
    def rollback(self,eid):
        with self.tx() as db:
            row=db.execute("SELECT * FROM study WHERE id=?",(eid,)).fetchone()
            if not row:raise KeyError(eid)
            last=db.execute("SELECT action,ref FROM audit WHERE action IN ('promote','rollback') ORDER BY seq DESC LIMIT 1").fetchone()
            if row["status"]!="promoted" or self._active(db).id!=row["candidate"] or not last or tuple(last)!=("promote",eid):raise Conflict("not latest active promotion")
            db.execute("UPDATE active SET id=? WHERE k=1",(row["baseline"],))
            db.execute("UPDATE study SET status='rolled_back' WHERE id=?",(eid,));self._audit(db,"rollback",eid)
        return self.get(eid)
    def verify(self):
        with self.tx() as db:
            prev="0"*64
            for r in db.execute("SELECT * FROM audit ORDER BY seq"):
                if r["prev"]!=prev or r["hash"]!=digest([r["action"],r["ref"],r["at"],prev]):return False
                prev=r["hash"]
            return True
