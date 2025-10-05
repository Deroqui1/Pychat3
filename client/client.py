import socketio

sio = socketio.Client()

@sio.event
def connect():
    print("Conectado ao servidor.")

@sio.event
def disconnect():
    print("Desconectado do servidor.")

@sio.on("message")
def on_message(data):
    print(data)

# nome do usuário
username = input("Seu nome: ")
sio.connect("http://127.0.0.1:4000")

try:
    while True:
        msg = input("> ").strip()
        if msg:
            sio.emit("message", f"{username}: {msg}")
except KeyboardInterrupt:
    sio.disconnect()
