import socket


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(("127.0.0.1", 8001))
        print("UDP-сервер слушает 127.0.0.1:8001", flush=True)
        while True:
            message, address = server.recvfrom(65535)
            print(f"{address[0]}:{address[1]} — {message.decode('utf-8', errors='replace')}", flush=True)
            server.sendto(b"Hello, client", address)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
