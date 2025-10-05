import tkinter as tk
from tkinter import simpledialog, scrolledtext
import socketio
import requests

SERVER_URL = "http://127.0.0.1:4000"

sio = socketio.Client()

root = tk.Tk()
root.title("PyChat GUI")

# Nome do usuário
username = simpledialog.askstring("Nome de usuário", "Digite seu nome:")

# Área de chat
chat_area = scrolledtext.ScrolledText(root, state='disabled', width=50, height=20)
chat_area.pack(padx=10, pady=10)

# Campo de mensagem
msg_entry = tk.Entry(root, width=40)
msg_entry.pack(side=tk.LEFT, padx=10, pady=10)
msg_entry.focus()

def send_message():
    msg = msg_entry.get().strip()
    if msg == "":
        return
    data = f"{username}: {msg}"
    sio.emit("message", data)
    msg_entry.delete(0, tk.END)

send_button = tk.Button(root, text="Enviar", command=send_message)
send_button.pack(side=tk.LEFT, padx=5, pady=10)

# Eventos Socket.IO
@sio.event
def connect():
    chat_area.config(state='normal')
    chat_area.insert(tk.END, "Conectado ao servidor.\n")
    chat_area.config(state='disabled')
    # busca histórico
    try:
        r = requests.get(f"{SERVER_URL}/messages")
        if r.status_code == 200:
            for msg in r.json():
                chat_area.config(state='normal')
                chat_area.insert(tk.END, f"{msg}\n")
                chat_area.config(state='disabled')
    except Exception as e:
        chat_area.config(state='normal')
        chat_area.insert(tk.END, f"Erro ao carregar histórico: {e}\n")
        chat_area.config(state='disabled')

@sio.event
def disconnect():
    chat_area.config(state='normal')
    chat_area.insert(tk.END, "Desconectado do servidor.\n")
    chat_area.config(state='disabled')

@sio.on("message")
def on_message(data):
    chat_area.config(state='normal')
    chat_area.insert(tk.END, f"{data}\n")
    chat_area.config(state='disabled')
    chat_area.yview(tk.END)

# Conecta ao servidor
sio.connect(SERVER_URL)

# Roda GUI
root.mainloop()
