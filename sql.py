import os
import turso_serverless

db: turso_serverless.Connection = None

async def connect_db() :
    try:
        global db
        db = turso_serverless.connect(
                url="libsql://mazmet-delighted-mobin.aws-ap-south-1.turso.io",
                auth_token="eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJhIjoicnciLCJpYXQiOjE3OTcwODY3ODAsImlkIjoiMDFhMjZhYTgtMTAwMS03ODA3LWEyNTgtMTJjNTUwYmVlN2UyIiwia2lkIjoiY0RVMTBZRzBhR3hJRnZTaGFWdUN4eDdTSXN6eE42QzJCODFDN1FlOUtnRSIsInJpZCI6IjExM2I0YzhkLTQwNDUtNDUxMC1hNDQyLTI4MzkzMDdjZDRhMCJ9.rLgeRXlILX_RXb71ja5WwW-6Aip_-Ib_ANO0WZO-Ti89aLywjK5_fiamt-U_dKZRVpvxGA8WX3xMGYOfEbTnDg"
            )
        return db
    except Exception as e:
        print(e)
        return e

async def input(params, value = None, db = db):
    try:
        if db == None:
            db = await connect_db()

        db.execute(params, value) if value != None else db.execute(params)
        db.commit()
    except Exception as e:
        print(e)
        return e

async def output(params, value = None, db = db):
    try:
        if db == None:
            db = await connect_db()

        res = db.execute(params, value).fetchall() if value != None else db.execute(params).fetchall()
        return res
    except Exception as e:
        print(e)
        return e