from fastapi import FastAPI, WebSocket

app = FastAPI()

html = """
<!DOCTYPE html>
<html>
    <head>
        <title>Chat</title>
    <head>
    <body>
        <h1> WebSocket Chat</h1>
        <form id="form">
            <input type="text" id="message" autocomplete="off" />
            <button>Send</button>
        </form>
        <ul id="messages">
        </ul>
        <script>
            const ws = new WebSocket("ws://localhost:8000/ws");
            const form = document.getElementById("form");
            const input = document.getElementById("message");
            const messages = document.getElementById("messages");

            ws.onmessage = function(event) {
                const li = document.createElement("li");
                li.textContent = event.data;
                messages.appendChild(li);
            };

            form.onsubmit = function(event) {
                event.preventDefault();
                ws.send(input.value);
                input.value = "";
            };
        </script>
    </body>
</html>

"""

