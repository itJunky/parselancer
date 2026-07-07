from db import *
from sqlalchemy.sql import text
from sqlalchemy.orm import sessionmaker
Session = sessionmaker(bind=engine)
session = Session()

def job_exist(job_link):
    # Оптимизировано: поиск по WHERE вместо загрузки всей БД
    try:
        stmt = text("SELECT 1 FROM job WHERE url LIKE :link LIMIT 1")
        cur = session.execute(stmt, {"link": "%" + job_link + "%"})
        result = cur.fetchone()
        return result is not None
    except Exception as e:
        if not QUIET if 'QUIET' in dir() else True:
            print(f'[common] job_exist error: {e}')
        return False
