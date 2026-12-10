import math
import socket

HOST = "127.0.0.1"
PORT = 9002


def calculate(request: str) -> str:
    """Вычисляет гипотенузу по двум положительным катетам."""
    try:
        a, b = map(float, request.split())
        if not math.isfinite(a) or not math.isfinite(b) or a <= 0 or b <= 0:
            raise ValueError
        result = math.hypot(a, b)
        if not math.isfinite(result):
            raise ValueError
        return f"Гипотенуза: {result:.6g}"
    except ValueError:
        return "Ошибка: введите два конечных положительных числа"


def main() -> None:
    """Обслуживает запросы на вычисление по TCP."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"TCP-сервер: {HOST}:{PORT}. Остановка: Ctrl+C", flush=True)
        try:
            while True:
                connection, address = server.accept()
                with connection:
                    connection.settimeout(5)
                    try:
                        with connection.makefile("r", encoding="utf-8") as request_file:
                            request = request_file.read(1025)
                        if len(request) > 1024:
                            raise ValueError("Слишком длинный запрос")
                        response = calculate(request)
                        connection.sendall(response.encode("utf-8"))
                        print(f"{address}: {request} -> {response}", flush=True)
                    except (OSError, UnicodeError, ValueError) as error:
                        print(f"Ошибка клиента: {error}", flush=True)
        except KeyboardInterrupt:
            print("\nСервер остановлен")


if __name__ == "__main__":
    main()

