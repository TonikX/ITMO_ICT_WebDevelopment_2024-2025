import socket
import threading


ADDRESS = ("127.0.0.1", 8004)
MAX_LINE_BYTES = 4096

# Имя связано с сокетом и блокировкой записи в него.
users = {}
users_lock = threading.Lock()


def read_line(stream):
    line = stream.readline(MAX_LINE_BYTES + 1)
    if not line:
        return None
    if len(line) > MAX_LINE_BYTES or not line.endswith(b"\n"):
        raise ValueError("Слишком длинная или незавершённая строка.")
    return line[:-1].decode("utf-8").rstrip("\r")


def broadcast(sender, message):
    data = f"{sender}: {message}\n".encode("utf-8")
    with users_lock:
        recipients = [peer for name, peer in users.items() if name != sender]

    for connection, write_lock in recipients:
        try:
            with write_lock:
                connection.sendall(data)
        except OSError:
            # Поток отключившегося участника освободит его запись.
            continue


def handle_client(connection):
    registered_name = None
    with connection, connection.makefile("rb") as stream:
        try:
            name = (read_line(stream) or "").strip()
            if not (1 <= len(name) <= 32 and name.isprintable()):
                connection.sendall("Ошибка: введите имя длиной от 1 до 32 символов.\n".encode())
                return

            write_lock = threading.Lock()
            with write_lock:
                with users_lock:
                    available = all(other.casefold() != name.casefold() for other in users)
                    if available:
                        users[name] = (connection, write_lock)
                        registered_name = name
                if not available:
                    connection.sendall("Ошибка: имя уже занято.\n".encode())
                    return
                connection.sendall(b"OK\n")

            while True:
                message = read_line(stream)
                if message is None or message.strip() == "/quit":
                    break
                if message.strip() and message.isprintable():
                    broadcast(name, message)
        except (OSError, ValueError):
            pass
        finally:
            if registered_name is not None:
                with users_lock:
                    del users[registered_name]


def main():
    with socket.create_server(ADDRESS) as server:
        print(f"Чат запущен на {ADDRESS[0]}:{ADDRESS[1]}", flush=True)
        while True:
            connection, _ = server.accept()
            threading.Thread(target=handle_client, args=(connection,), daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
