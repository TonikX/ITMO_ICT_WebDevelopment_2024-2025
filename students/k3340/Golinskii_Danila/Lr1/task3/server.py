import socket
from pathlib import Path


ADDRESS = ("127.0.0.1", 8003)
PAGE = Path(__file__).with_name("index.html")


def handle(client):
    with client.makefile("rb") as request:
        first_line = request.readline(8193)
        if not first_line:
            return
        parts = first_line.split()
        remaining = 16384 - len(first_line)
        while remaining > 0:
            line = request.readline(remaining + 1)
            remaining -= len(line)
            if line in (b"", b"\r\n"):
                break

    content_type = "text/plain; charset=utf-8"
    extra_headers = ""
    if remaining <= 0 or len(parts) != 3:
        status, body = "400 Bad Request", b"Bad request"
    elif parts[0] != b"GET":
        status, body = "405 Method Not Allowed", b"Use GET"
        extra_headers = "Allow: GET\r\n"
    elif parts[1].split(b"?", 1)[0] not in (b"/", b"/index.html"):
        status, body = "404 Not Found", b"Page not found"
    else:
        try:
            body = PAGE.read_bytes()
            status, content_type = "200 OK", "text/html; charset=utf-8"
        except OSError:
            status, body = "500 Internal Server Error", b"Cannot read index.html"

    headers = (
        f"HTTP/1.1 {status}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(body)}\r\n"
        f"{extra_headers}Connection: close\r\n\r\n"
    )
    client.sendall(headers.encode("ascii") + body)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind(ADDRESS)
        server.listen()
        print(f"Страница доступна на http://{ADDRESS[0]}:{ADDRESS[1]}", flush=True)
        while True:
            client, _ = server.accept()
            with client:
                client.settimeout(5)
                try:
                    handle(client)
                except OSError:
                    continue


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
