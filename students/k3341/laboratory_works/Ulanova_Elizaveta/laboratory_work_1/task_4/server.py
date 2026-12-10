import socket
import threading

HOST = "127.0.0.1"
PORT = 9004
clients: dict[socket.socket, str] = {}
clients_lock = threading.Lock()


def broadcast(message: str, sender: socket.socket) -> None:
    """Рассылает сообщение всем участникам, кроме отправителя."""
    with clients_lock:
        recipients = list(clients)
    for client in recipients:
        if client != sender:
            try:
                client.sendall((message + "\n").encode("utf-8"))
            except OSError:
                pass


def handle_client(connection: socket.socket, address: tuple[str, int]) -> None:
    """Получает имя и сообщения одного участника."""
    name = ""
    try:
        with connection, connection.makefile("r", encoding="utf-8") as messages:
            name = messages.readline(256).strip()
            if not name:
                return
            with clients_lock:
                clients[connection] = name
            print(f"Подключился {name}: {address}", flush=True)
            broadcast(f"{name} вошёл в чат", connection)
            for line in messages:
                message = line.strip()
                if message == "/quit":
                    break
                if message:
                    broadcast(f"{name}: {message}", connection)
    except (OSError, UnicodeError) as error:
        print(f"Ошибка клиента {address}: {error}", flush=True)
    finally:
        with clients_lock:
            clients.pop(connection, None)
        if name:
            broadcast(f"{name} вышел из чата", connection)


def main() -> None:
    """Принимает клиентов и запускает поток для каждого."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"Чат: {HOST}:{PORT}. Остановка: Ctrl+C", flush=True)
        try:
            while True:
                connection, address = server.accept()
                threading.Thread(
                    target=handle_client,
                    args=(connection, address),
                    daemon=True,
                ).start()
        except KeyboardInterrupt:
            print("\nСервер остановлен")


if __name__ == "__main__":
    main()
