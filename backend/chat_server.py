import uuid
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rooms = {}   # room_id: set of client websockets


@app.get("/create_room")
def create_room():
    room_id = str(uuid.uuid4())
    rooms[room_id] = set()
    return {"room_id": room_id}


@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    await websocket.accept()
    rooms[room_id].add(websocket)

    try:
        while True:
            message = await websocket.receive_text()
            for client in rooms[room_id]:
                await client.send_text(message)

    except WebSocketDisconnect:
        rooms[room_id].remove(websocket)