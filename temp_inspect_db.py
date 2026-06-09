import sqlite3
import os
path = 'freellmapi/server/data/freeapi.db'
print('exists', os.path.exists(path))
if os.path.exists(path):
    con = sqlite3.connect(path)
    cur = con.cursor()
    print('tables:')
    for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table';"):
        print(row[0])
    for table in ['unified_api_key', 'settings']:
        try:
            print('---', table)
            for row in cur.execute(f"SELECT * FROM {table};"):
                print(row)
        except Exception as e:
            print('table_error', table, e)
    con.close()
