import socket

HOST = "127.0.0.1"
PORT = 9001


def main() -> None:
    """Принимает UDP-сообщения и отвечает клиентам."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((HOST, PORT))
        print(f"UDP-сервер: {HOST}:{PORT}. Остановка: Ctrl+C", flush=True)
        try:
            while True:
                data, address = server.recvfrom(1024)
                print(f"{address}: {data.decode('utf-8', errors='replace')}", flush=True)
                server.sendto(b"Hello, client", address)
        except KeyboardInterrupt:
            print("\nСервер остановлен")


if __name__ == "__main__":
    main()

