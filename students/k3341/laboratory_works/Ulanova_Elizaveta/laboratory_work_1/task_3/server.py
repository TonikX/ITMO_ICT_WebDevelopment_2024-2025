import socket
from pathlib import Path

HOST = "127.0.0.1"
PORT = 9003
PAGE = Path(__file__).with_name("index.html")


def main() -> None:
    """Отдаёт HTML-файл в ответе HTTP."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"Откройте http://{HOST}:{PORT}; остановка: Ctrl+C", flush=True)
        try:
            while True:
                connection, _ = server.accept()
                with connection:
                    connection.settimeout(5)
                    try:
                        connection.recv(4096)
                        body = PAGE.read_bytes()
                        headers = (
                            "HTTP/1.1 200 OK\r\n"
                            "Content-Type: text/html; charset=utf-8\r\n"
                            f"Content-Length: {len(body)}\r\n"
                            "Connection: close\r\n\r\n"
                        )
                        connection.sendall(headers.encode("ascii") + body)
                    except OSError as error:
                        print(f"Ошибка: {error}", flush=True)
        except KeyboardInterrupt:
            print("\nСервер остановлен")


if __name__ == "__main__":
    main()

