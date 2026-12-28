import socket
import threading


ADDRESS = ("127.0.0.1", 8004)
MAX_LINE_BYTES = 4096


def receive_messages(stream, disconnected):
    try:
        for line in stream:
            print(line.decode("utf-8").rstrip("\n"), flush=True)
    except (OSError, UnicodeError):
        pass
    finally:
        disconnected.set()


def main():
    name = input("Имя участника: ").strip()
    with socket.create_connection(ADDRESS) as connection, connection.makefile("rb") as stream:
        connection.sendall((name + "\n").encode("utf-8"))
        reply = stream.readline().decode("utf-8").strip()
        if reply != "OK":
            print(reply or "Сервер закрыл соединение.")
            return

        print("Вы в чате. Для выхода введите /quit.", flush=True)
        disconnected = threading.Event()
        receiver = threading.Thread(target=receive_messages, args=(stream, disconnected))
        receiver.start()
        try:
            while not disconnected.is_set():
                message = input()
                if disconnected.is_set():
                    break
                data = (message + "\n").encode("utf-8")
                if len(data) > MAX_LINE_BYTES:
                    print(f"Сообщение должно занимать до {MAX_LINE_BYTES - 1} байт в UTF-8.")
                    continue
                connection.sendall(data)
                if message.strip() == "/quit":
                    break
        finally:
            connection.shutdown(socket.SHUT_WR)
            receiver.join()
        print("Вы вышли из чата.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        pass
    except OSError as error:
        print(f"Ошибка соединения: {error}")
