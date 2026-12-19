import asyncio

import aiohttp
import uvicorn
import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.environ["VITE_DISCORD_CLIENT_ID"]
CLIENT_SECRET = os.environ["DISCORD_CLIENT_SECRET"]

PORT = 3001

class ResponseBody(BaseModel):
    code: str

app = FastAPI()

@app.post("/api/token")
async def authenticate(body: ResponseBody):
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": body.code,
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"https://discord.com/api/oauth2/token",
            headers={
            "Content-Type": "application/x-www-form-urlencoded",
            },
            data=data
        ) as response:
            access_token = await response.json()

            if response.status != 200:
                raise HTTPException(
                    status_code=response.status,
                    detail=access_token
                )
            
    return JSONResponse(content=access_token)


async def main():
    config = uvicorn.Config(
        app=app,
        host="0.0.0.0",
        port=PORT,
        loop="asyncio"
    )
    server = uvicorn.Server(config)
    
    await server.serve()
    

asyncio.run(main())