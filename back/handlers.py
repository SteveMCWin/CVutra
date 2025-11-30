from fastapi import FastAPI, Response, status, HTTPException, Header
import datetime as dt


app = FastAPI()


@app.get("/")
async def home():
    return {"message": "Haiii"}
