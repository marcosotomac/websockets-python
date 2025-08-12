from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from fastapi.responses import HTMLResponse

app = FastAPI()

html = """
<!DOCTYPE html>
<html lang=\"en\">
<head>
    <meta charset=\"UTF-8\">
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">
    <title>WebSocket Chat</title>
    <link href=\"https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap\" rel=\"stylesheet\">
    <style>
        :root {
            --primary: #6366f1;
            --primary-dark: #4f46e5;
            --bg: #f6f7fb;
            --card-bg: #fff;
            --border: #e5e7eb;
            --msg-bg: #f3f4f6;
            --msg-user-bg: #6366f1;
            --msg-user-color: #fff;
            --msg-other-bg: #e0e7ff;
            --msg-other-color: #3730a3;
        }
        html, body {
            height: 100%;
            margin: 0;
            padding: 0;
            background: var(--bg);
            font-family: 'Inter', Arial, sans-serif;
        }
        body {
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .chat-container {
            background: var(--card-bg);
            border-radius: 18px;
            box-shadow: 0 4px 32px rgba(0,0,0,0.07);
            padding: 32px 20px 20px 20px;
            width: 100%;
            max-width: 400px;
            display: flex;
            flex-direction: column;
            gap: 18px;
            transition: box-shadow 0.2s;
        }
        .chat-container:hover {
            box-shadow: 0 8px 40px rgba(99,102,241,0.10);
        }
        h1 {
            margin: 0 0 2px 0;
            font-size: 1.5rem;
            color: var(--primary);
            text-align: center;
            font-weight: 600;
            letter-spacing: -1px;
        }
        h2 {
            margin: 0 0 10px 0;
            font-size: 1rem;
            color: #555;
            text-align: center;
            font-weight: 400;
        }
        form {
            display: flex;
            gap: 8px;
            margin-bottom: 0;
        }
        input[type=\"text\"] {
            flex: 1;
            padding: 10px 14px;
            border: 1.5px solid var(--border);
            border-radius: 8px;
            font-size: 1rem;
            outline: none;
            background: var(--msg-bg);
            transition: border 0.2s, background 0.2s;
        }
        input[type=\"text\"]:focus {
            border: 1.5px solid var(--primary);
            background: #fff;
        }
        button {
            background: var(--primary);
            color: #fff;
            border: none;
            border-radius: 8px;
            padding: 10px 18px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s, box-shadow 0.2s;
            box-shadow: 0 2px 8px rgba(99,102,241,0.08);
        }
        button:hover, button:focus {
            background: var(--primary-dark);
        }
        #messages {
            list-style: none;
            padding: 0 0 0 0;
            margin: 0;
            min-height: 180px;
            max-height: 260px;
            overflow-y: auto;
            border: 1.2px solid var(--border);
            border-radius: 8px;
            background: var(--msg-bg);
            display: flex;
            flex-direction: column;
            gap: 4px;
            scroll-behavior: smooth;
            transition: border 0.2s;
        }
        #messages li {
            padding: 8px 14px;
            margin: 0 8px;
            border-radius: 7px;
            font-size: 1rem;
            word-break: break-word;
            opacity: 0;
            animation: fadeIn 0.4s forwards;
        }
        #messages li.user {
            background: var(--msg-user-bg);
            color: var(--msg-user-color);
            align-self: flex-end;
        }
        #messages li.other {
            background: var(--msg-other-bg);
            color: var(--msg-other-color);
            align-self: flex-start;
        }
        @keyframes fadeIn {
            to { opacity: 1; }
        }
        @media (max-width: 600px) {
            .chat-container {
                padding: 12px 2vw 10px 2vw;
                max-width: 99vw;
            }
            h1 {
                font-size: 1.1rem;
            }
        }
    </style>
</head>
<body>
    <div class=\"chat-container\">
        <h1>WebSocket Chat</h1>
        <h2>Your ID: <span id=\"ws-id\"></span></h2>
        <ul id='messages'></ul>
        <form action=\"\" onsubmit=\"sendMessage(event)\">
            <input type=\"text\" id=\"messageText\" autocomplete=\"off\" placeholder=\"Type your message...\"/>
            <button>Send</button>
        </form>
    </div>
    <script>
        const client_id = Date.now();
        document.querySelector("#ws-id").textContent = client_id;
        const ws = new WebSocket(`ws://localhost:8000/ws/${client_id}`);
        const messages = document.getElementById('messages');
        function addMessage(text, isUser) {
            const li = document.createElement('li');
            li.textContent = text;
            li.className = isUser ? 'user' : 'other';
            messages.appendChild(li);
            messages.scrollTop = messages.scrollHeight;
        }
        ws.onmessage = function(event) {
            addMessage(event.data, false);
        };
        function sendMessage(event) {
            const input = document.getElementById("messageText");
            if(input.value.trim() !== "") {
                ws.send(input.value);
                addMessage(input.value, true);
            }
            input.value = '';
            event.preventDefault();
        }
        document.querySelector('form').addEventListener('submit', sendMessage);
    </script>
</body>
</html>
"""


class ConnectionManager:
    def __init__(self):
        # Store active WebSocket connections
        self.active_connections: list[WebSocket] = []

    # accept a new WebSocket connection and append to active connections
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    # remove a WebSocket connection from active connections
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    # send a message to a specific WebSocket connection
    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)


manager = ConnectionManager()


@app.get("/")
async def get():
    return HTMLResponse(html)


@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: int):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.send_personal_message(f"You wrote: {data}", websocket)
            await manager.broadcast(f"Client {client_id} says: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(f"Client {client_id} has left the chat")
