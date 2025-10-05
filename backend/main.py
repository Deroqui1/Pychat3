import os
import json
from datetime import datetime
import socketio
import uvicorn
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis
from dotenv import load_dotenv
from pymongo import MongoClient


# Carregar variáveis do .env
load_dotenv()

# Variáveis de ambiente
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
PORT = int(os.getenv("PORT", 4000))

# Conexão com MongoDB
mongo = AsyncIOMotorClient(MONGO_URI)
db = mongo.get_default_database()
if db is None:
    db = mongo["chatdb"]

messages = db["messages"]

# Conexão com Redis
redis = aioredis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

# Inicializar FastAPI e Socket.IO
fastapi_app = FastAPI()
sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")
app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app)

# Rota básica
@fastapi_app.get("/")
async def root():
    return {"status": "ok"}

# Eventos do Socket.IO
@sio.event
async def connect(sid, environ, auth):
    print(f"Usuário conectado: {sid}")

@sio.event
async def join_room(sid, data):
    room = data["room"]
    user = data["user"]
    await sio.enter_room(sid, room)
    await redis.sadd(f"room:{room}:online", user)
    await sio.emit("user_joined", {"room": room, "user": user}, room=room)

@sio.event
async def send_message(sid, data):
    room = data["room"]
    msg = {
        "user": data["user"],
        "text": data["text"],
        "room": room,
        "createdAt": datetime.utcnow()
    }
    await messages.insert_one(msg)
    msg["createdAt"] = msg["createdAt"].isoformat()
    await sio.emit("new_message", msg, room=room)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=PORT)


app = FastAPI()
mongo = MongoClient("mongodb://localhost:27017/")["chatdb"]
messages_collection = mongo["messages"]

@app.get("/messages")
async def get_messages():
    return [msg["text"] for msg in messages_collection.find()]
