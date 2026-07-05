# Collaborative Text Editor

Real-time collaborative text editing using WebSocket (Socket.IO).

## Architecture

- **Socket.IO** via `python-socketio` running as an ASGI app layered on FastAPI.
- Each room has in-memory state: current text + connected client set.
- `join` event enters a room and sends current state.
- `text_change` event broadcasts the new text to all other clients in the room.
- Rooms are garbage-collected when the last client disconnects.

## API

### WebSocket

| Event | Direction | Payload | Description |
|-------|-----------|---------|-------------|
| `join` | client→server | `{room: "my-room"}` | Join or create a room |
| `text_change` | client→server | `{text: "..."}` | Broadcast new text |
| `text_update` | server→client | `{text: "..."}` | Receive current text |

### HTTP

`GET /health` — server status + active room count.

## Run

```bash
cd backend
pip install -r requirements.txt
uvicorn main:socket_app --reload --port 8002
```

Note: run `main:socket_app` (the ASGI socket app wrapping FastAPI), not `main:app`.
