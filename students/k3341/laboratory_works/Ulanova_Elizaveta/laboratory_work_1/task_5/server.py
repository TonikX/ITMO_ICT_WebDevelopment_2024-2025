import html
import socket
from urllib.parse import parse_qs

HOST = "127.0.0.1"
PORT = 9005
MAX_REQUEST = 65536
grades: dict[str, list[int]] = {}


def read_request(connection: socket.socket) -> tuple[str, str, bytes]:
    """Читает заголовки и тело HTTP-запроса по Content-Length."""
    data = b""
    while b"\r\n\r\n" not in data and len(data) < MAX_REQUEST:
        chunk = connection.recv(4096)
        if not chunk:
            raise ValueError("Неполный запрос")
        data += chunk
    header, separator, body = data.partition(b"\r\n\r\n")
    if not separator:
        raise ValueError("Слишком большой заголовок")
    lines = header.decode("iso-8859-1").split("\r\n")
    method, path, _ = lines[0].split()
    headers = dict(line.split(":", 1) for line in lines[1:] if ":" in line)
    length = int(
        next(
            (value.strip() for key, value in headers.items()
             if key.lower() == "content-length"),
            "0",
        )
    )
    if length < 0 or length > MAX_REQUEST:
        raise ValueError("Некорректная длина запроса")
    while len(body) < length:
        chunk = connection.recv(min(4096, length - len(body)))
        if not chunk:
            raise ValueError("Неполное тело запроса")
        body += chunk
    return method, path, body[:length]


def render_page(message: str = "") -> str:
    """Формирует страницу журнала и форму добавления оценки."""
    rows = "".join(
        f"<tr><td>{html.escape(subject)}</td><td>{', '.join(map(str, marks))}</td></tr>"
        for subject, marks in grades.items()
    )
    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8">
<title>Журнал оценок</title></head><body><h1>Журнал оценок</h1>
<p>{html.escape(message)}</p><form method="post" action="/">
<label>Предмет: <input name="subject" required></label>
<label>Оценка: <input name="grade" type="number" min="1" max="5" required></label>
<button type="submit">Добавить</button></form>
<table><tr><th>Предмет</th><th>Оценки</th></tr>{rows}</table></body></html>"""


def make_response(method: str, path: str, body: bytes) -> bytes:
    """Обрабатывает GET и POST и формирует HTTP-ответ."""
    status = "200 OK"
    message = ""
    if path != "/":
        status, message = "404 Not Found", "Страница не найдена"
    elif method == "POST":
        try:
            fields = parse_qs(body.decode("utf-8"), keep_blank_values=True)
            subject = fields.get("subject", [""])[0].strip()
            grade = int(fields.get("grade", [""])[0])
            if not subject or not 1 <= grade <= 5:
                raise ValueError
            grades.setdefault(subject, []).append(grade)
            message = "Оценка добавлена"
        except (ValueError, UnicodeError):
            status, message = "400 Bad Request", "Укажите предмет и оценку от 1 до 5"
    elif method != "GET":
        status, message = "405 Method Not Allowed", "Метод не поддерживается"
    content = render_page(message).encode("utf-8")
    headers = (
        f"HTTP/1.1 {status}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(content)}\r\n"
        "Connection: close\r\n\r\n"
    )
    return headers.encode("ascii") + content


def main() -> None:
    """Запускает сервер журнала оценок."""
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
                        method, path, body = read_request(connection)
                        connection.sendall(make_response(method, path, body))
                    except (ValueError, OSError) as error:
                        print(f"Ошибка запроса: {error}", flush=True)
                        try:
                            connection.sendall(make_response("POST", "/", b""))
                        except OSError:
                            pass
        except KeyboardInterrupt:
            print("\nСервер остановлен")


if __name__ == "__main__":
    main()
