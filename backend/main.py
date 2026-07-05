from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import socketio

app = FastAPI(title="collab-text-editor")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")
socket_app = socketio.ASGIApp(sio, app)

rooms: dict[str, dict] = {}

@sio.event
async def join(sid, data):
    room = data.get("room", "default")
    sio.enter_room(sid, room)
    if room not in rooms:
        rooms[room] = {"text": "", "clients": set()}
    rooms[room]["clients"].add(sid)
    await sio.emit("text_update", {"text": rooms[room]["text"]}, to=sid)

@sio.event
async def text_change(sid, data):
    room = None
    for r, state in rooms.items():
        if sid in state["clients"]:
            room = r
            break
    if room is None:
        return
    rooms[room]["text"] = data.get("text", "")
    await sio.emit("text_update", {"text": rooms[room]["text"]}, room=room, skip_sid=sid)

@sio.event
async def disconnect(sid):
    for room, state in rooms.items():
        state["clients"].discard(sid)
        if not state["clients"]:
            del rooms[room]
        break

@sio.event
async def connect(sid, environ):
    pass


@app.get("/health")
async def health():
    return {"status": "ok", "project": "collab-text-editor", "rooms": len(rooms)}
