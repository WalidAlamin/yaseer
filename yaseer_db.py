"""قواعد البيانات في يسير (SQLite)."""
import os
from yaseer_errors import خطأ

MAX_ROWS = 10_000
MEMORY = 'ذاكرة'

class Database:
    def __init__(self, path):
        import sqlite3
        self.sqlite = sqlite3
        self.con = sqlite3.connect(path, isolation_level=None)
        # منع فتح ملفات أخرى من داخل SQL
        blocked = {sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH, sqlite3.SQLITE_PRAGMA}
        self.con.set_authorizer(lambda action, *_: sqlite3.SQLITE_DENY if action in blocked else sqlite3.SQLITE_OK)
    def __str__(self): return '<قاعدة بيانات>'
    def run(self, sql, values=()):
        try:
            rows = self.con.execute(sql, list(values)).fetchmany(MAX_ROWS + 1)
        except (self.sqlite.Error, self.sqlite.Warning, OverflowError) as e:
            raise خطأ(f'خطأ في قاعدة البيانات: {e}')
        if len(rows) > MAX_ROWS: raise خطأ('النتائج أكثر من ١٠٠٠٠ صف')
        return [list(r) for r in rows]

def check(db):
    if not isinstance(db, Database): raise خطأ('أول قيمة يجب أن تكون قاعدة بيانات من «قاعدة»')
    return db

def q(name):   # اسم جدول أو عمود بين علامتي تنصيص بأمان
    return '"' + str(name).replace('"', '""') + '"'

def where(column, op, value):
    ops = {'==': '=', '!=': '<>', '<': '<', '>': '>', '<=': '<=', '>=': '>=', 'يشبه': 'LIKE'}
    if op not in ops: raise خطأ('المقارنة: == != < > <= >= يشبه')
    return f' WHERE {q(column)} {ops[op]} ?', [value]

def db_tools(allowed):
    ok = {os.path.realpath(p) for p in allowed}
    def open_db(path):
        if path == MEMORY: return Database(':memory:')
        real = os.path.realpath(path)
        if real not in ok: raise خطأ(f'لا يوجد إذن بفتح قاعدة «{path}»')
        return Database(real)
    def create(db, table, columns):
        check(db).run(f'CREATE TABLE IF NOT EXISTS {q(table)} ({", ".join(map(q, columns))})')
    def insert(db, table, row):
        check(db).run(f'INSERT INTO {q(table)} VALUES ({", ".join("?" * len(row))})', row)
    def select(db, table, column=None, op=None, value=None):
        cond, values = where(column, op, value) if column is not None else ('', [])
        return check(db).run(f'SELECT * FROM {q(table)}{cond}', values)
    def update(db, table, column, new, key, op, value):
        cond, values = where(key, op, value)
        check(db).run(f'UPDATE {q(table)} SET {q(column)} = ?{cond}', [new, *values])
    def delete(db, table, column, op, value):
        cond, values = where(column, op, value)
        check(db).run(f'DELETE FROM {q(table)}{cond}', values)
    lib = {'قاعدة': open_db, 'أنشئ_جدول': create, 'أدرج': insert, 'اختر': select,
           'حدّث': update, 'احذف': delete,
           'استعلم': lambda db, sql, values=(): check(db).run(sql, values)}
    return lib
