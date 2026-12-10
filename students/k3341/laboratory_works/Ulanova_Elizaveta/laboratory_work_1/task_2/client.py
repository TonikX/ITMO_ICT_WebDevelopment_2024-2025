import socket

HOST = "127.0.0.1"
PORT = 9002


def main() -> None:
    """Отправляет катеты серверу и выводит результат."""
    try:
        a = input("Первый катет: ")
        b = input("Второй катет: ")
        request = f"{a} {b}"
        with socket.create_connection((HOST, PORT), timeout=5) as client:
            client.sendall(request.encode("utf-8"))
            client.shutdown(socket.SHUT_WR)
            with client.makefile("r", encoding="utf-8") as response_file:
                response = response_file.read()
        print(f"Запрос: {request}\nОтвет: {response}")
    except (OSError, UnicodeError, EOFError) as error:
        print(f"Ошибка: {error}")


if __name__ == "__main__":
    main()

