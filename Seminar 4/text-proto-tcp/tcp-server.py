import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return f"OK. Record: '{key} - {value}' added." #I modified the console output a little bit.

    def get(self, key):
        with self.lock:
            if key in self.data:
                return f"DATA {self.data[key]}" #Added DATA prefix.
            return "ERROR invalid key" #Modified the error message.

    def remove(self, key):
        with self.lock:
            if key in self.data:
                del self.data[key]
                return f"OK. Value deleted."
            return "ERROR invalid key"
    
    def list_all(self):
        with self.lock:
            if not self.data:
                return "DATA | There is no data yet." #Returns nothing if 'data' is empty.
            
            #We build the key-value list.
            items = []
            for key, value in self.data.items():
                items.append(f"{key} = {value}")
            
            return "DATA | " + ", ".join(items)
    
    def count(self):
        with self.lock:
            return f"DATA | Number of entries: {len(self.data)}"
    
    def clear(self):
        with self.lock:
            self.data.clear()
            return "All data has been removed."

    def update(self, key, value):
        with self.lock:
            #If the key exists in the dictionary we update its value
            if key in self.data:
                self.data[key] = value
                return "Data updated." 
            return "ERROR invalid key"
    
    def pop(self, key):
        with self.lock:
            if key in self.data:
                valoare = self.data[key]
                del self.data[key]
                return f"DATA | Popped: {valoare}"
            return "ERROR invalid key"

state = State()

def process_command(command):
    parts = command.split()

    #These commands do not require parameters
    if len(parts) < 1:
        return "Invalid command format"

    cmd = parts[0]

    if cmd == "list":
        return state.list_all()
    elif cmd == "count":
        return state.count()
    elif cmd == "clear":
        return state.clear()
    elif cmd == "quit":
        return "QUIT_SIGNAL"

    #These commands require parameters
    if len(parts) < 2:
        return "Invalid command format"
    
    key = parts[1]
    
    if cmd == "add" and len(parts) > 2:
        return state.add(key, ' '.join(parts[2:]))
    elif cmd == "get" and len(parts) == 2:
        return state.get(key)
    elif cmd == "remove" and len(parts) == 2:
        return state.remove(key)
    elif cmd == "update" and len(parts) > 2:
        return state.update(key, ' '.join(parts[2:]))
    elif cmd == "pop" and len(parts) == 2:
        return state.pop(key)
    
    return "Invalid command"

def handle_client(client_socket):
    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                command = data.decode('utf-8').strip()
                response = process_command(command)

                if response == "QUIT_SIGNAL":
                    break
                
                response_data = f"{len(response)} {response}".encode('utf-8')
                client_socket.sendall(response_data)

            except Exception as e:
                client_socket.sendall(f"Error: {str(e)}".encode('utf-8'))
                break

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            print(f"[SERVER] Connection from {addr}")
            threading.Thread(target=handle_client, args=(client_socket,)).start()

if __name__ == "__main__":
    start_server()
