import json
import socket
from html import escape
from http import HTTPStatus
from pathlib import Path
from string import Template
from urllib.parse import parse_qs


ADDRESS = ("127.0.0.1", 8005)
STORE = Path(__file__).with_name("grades.json")
TEMPLATE = Path(__file__).with_name("journal.html")


class RequestError(ValueError):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def read_request(stream):
    first_line = stream.readline(4097)
    if not first_line:
        return None
    parts = first_line.split()
    if len(first_line) > 4096 or len(parts) != 3 or parts[2] not in (b"HTTP/1.0", b"HTTP/1.1"):
        raise RequestError(400, "Некорректная строка запроса.")

    headers = {}
    remaining = 16384
    while True:
        line = stream.readline(remaining + 1)
        remaining -= len(line)
        if remaining < 0:
            raise RequestError(431, "Слишком длинные заголовки запроса.")
        if line == b"\r\n":
            break
        name, delimiter, value = line.partition(b":")
        if not delimiter:
            raise RequestError(400, "Некорректный заголовок запроса.")
        name = name.lower()
        if name == b"content-length" and name in headers:
            raise RequestError(400, "Повторяется заголовок Content-Length.")
        headers[name] = value.strip()
    return parts[0], parts[1].split(b"?", 1)[0], headers


def read_grade(stream, headers):
    if b"transfer-encoding" in headers:
        raise RequestError(501, "Поддерживается передача формы с заголовком Content-Length.")
    if headers.get(b"content-type", b"").split(b";", 1)[0].strip().lower() != b"application/x-www-form-urlencoded":
        raise RequestError(415, "Ожидаются данные HTML-формы.")
    length = headers.get(b"content-length")
    if length is None:
        raise RequestError(411, "Укажите длину тела запроса.")
    if not length.isdigit():
        raise RequestError(400, "Некорректная длина запроса.")
    if len(length) > 5 or int(length) > 8192:
        raise RequestError(413, "Слишком большая форма.")
    body = stream.read(int(length))
    if len(body) != int(length):
        raise RequestError(400, "Тело запроса получено не полностью.")

    try:
        fields = parse_qs(body.decode("utf-8"), keep_blank_values=True,
                          strict_parsing=True, errors="strict", max_num_fields=8)
    except ValueError as exc:
        raise RequestError(400, "Некорректные данные формы.") from exc
    subjects, grades = fields.get("subject", []), fields.get("grade", [])
    if len(subjects) != 1 or len(grades) != 1:
        raise RequestError(400, "Укажите одну дисциплину и одну оценку.")
    subject = " ".join(subjects[0].split())
    if not subject or len(subject) > 100 or not subject.isprintable():
        raise RequestError(400, "Введите название дисциплины длиной до 100 символов.")
    if grades[0] not in ("2", "3", "4", "5"):
        raise RequestError(400, "Выберите целую оценку от 2 до 5.")
    return subject, int(grades[0])


def load_grades():
    try:
        return json.loads(STORE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def save_grade(subject, grade):
    journal = load_grades()
    key = next((name for name in journal if name.casefold() == subject.casefold()), subject)
    journal.setdefault(key, []).append(grade)
    temporary = STORE.with_suffix(".tmp")
    temporary.write_text(json.dumps(journal, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(STORE)


def render_page(error=""):
    journal = load_grades()
    if journal:
        rows = "".join(
            f'<tr><th scope="row">{escape(subject)}</th><td>{", ".join(map(str, grades))}</td></tr>'
            for subject, grades in sorted(journal.items(), key=lambda item: item[0].casefold())
        )
        content = (
            '<table><thead><tr><th scope="col">Дисциплина</th><th scope="col">Оценки</th>'
            f'</tr></thead><tbody>{rows}</tbody></table>'
        )
    else:
        content = "<p>В журнале пока нет оценок.</p>"
    notice = f'<p class="error" role="alert">{escape(error)}</p>' if error else ""
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(notice=notice, journal=content)


def send_response(client, status, text, extra_headers=""):
    body = text.encode("utf-8")
    headers = (
        f"HTTP/1.1 {status} {HTTPStatus(status).phrase}\r\n"
        f"Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        f"{extra_headers}Connection: close\r\n\r\n"
    )
    client.sendall(headers.encode("ascii") + body)


def handle(client):
    with client.makefile("rb") as stream:
        try:
            request = read_request(stream)
            if request is None:
                return
            method, path, headers = request
            if path != b"/":
                raise RequestError(404, "Страница не найдена.")
            if method == b"GET":
                send_response(client, 200, render_page())
            elif method == b"POST":
                subject, grade = read_grade(stream, headers)
                save_grade(subject, grade)
                print(f"Оценка сохранена: {subject} — {grade}", flush=True)
                send_response(client, 303, "", "Location: /\r\n")
            else:
                raise RequestError(405, "Журнал поддерживает методы GET и POST.")
        except RequestError as error:
            extra = "Allow: GET, POST\r\n" if error.status == 405 else ""
            send_response(client, error.status, render_page(str(error)), extra)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind(ADDRESS)
        server.listen()
        server.settimeout(0.3)
        STORE.unlink(missing_ok=True)
        print(f"Журнал доступен на http://{ADDRESS[0]}:{ADDRESS[1]}", flush=True)
        while True:
            try:
                client, _ = server.accept()
            except TimeoutError:
                continue
            with client:
                client.settimeout(5)
                try:
                    handle(client)
                except (TimeoutError, ConnectionError):
                    continue
                except (OSError, ValueError) as error:
                    print(f"Ошибка журнала: {error}", flush=True)
                    try:
                        send_response(client, 500, "Ошибка чтения или записи журнала.")
                    except OSError:
                        pass


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
