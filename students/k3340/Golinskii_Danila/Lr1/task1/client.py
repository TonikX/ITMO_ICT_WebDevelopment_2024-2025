import socket


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(3)
        client.sendto(b"Hello, server", ("127.0.0.1", 8001))
        message, _ = client.recvfrom(65535)
        print(message.decode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        raise SystemExit(f"Не удалось получить ответ от UDP-сервера: {error}")
