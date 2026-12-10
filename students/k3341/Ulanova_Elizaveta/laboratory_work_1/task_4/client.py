import socket
import threading

HOST = "127.0.0.1"
PORT = 9004


def receive_messages(client: socket.socket) -> None:
    """Выводит сообщения, поступающие от сервера."""
    try:
        with client.makefile("r", encoding="utf-8") as messages:
            for message in messages:
                print(f"\n{message.strip()}", flush=True)
        print("\nСоединение с сервером закрыто. Нажмите Enter для выхода.")
    except (OSError, UnicodeError):
        print("\nСоединение с сервером потеряно. Нажмите Enter для выхода.")


def main() -> None:
    """Подключает участника и отправляет введённые сообщения."""
    try:
        name = input("Ваше имя: ").strip()
        if not name:
            print("Имя не должно быть пустым")
            return
        with socket.create_connection((HOST, PORT)) as client:
            client.sendall((name + "\n").encode("utf-8"))
            threading.Thread(
                target=receive_messages,
                args=(client,),
                daemon=True,
            ).start()
            print(f"Подключено к {HOST}:{PORT}. Для выхода введите /quit")
            while True:
                message = input()
                client.sendall((message + "\n").encode("utf-8"))
                if message.strip() == "/quit":
                    break
            client.shutdown(socket.SHUT_RDWR)
    except (OSError, EOFError, KeyboardInterrupt) as error:
        print(f"\nЧат завершён: {error}")


if __name__ == "__main__":
    main()
