import socket

HOST = "127.0.0.1"
PORT = 9001


def main() -> None:
    """Отправляет сообщение и получает ответ по UDP."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(3)
        try:
            print(f"Отправка на {HOST}:{PORT}: Hello, server")
            client.sendto(b"Hello, server", (HOST, PORT))
            response, _ = client.recvfrom(1024)
            print(f"Ответ: {response.decode('utf-8')}")
        except (OSError, UnicodeError) as error:
            print(f"Ошибка обмена: {error}")


if __name__ == "__main__":
    main()

