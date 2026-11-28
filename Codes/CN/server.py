import socket
import threading

HOST = "0.0.0.0"
PORT = 5000


def handle_client(client_socket, client_address):
    print(f"[CONNECTED] Client {client_address} connected.")

    try:
        while True:
            data = client_socket.recv(1024)

            if not data:
                print(f"[DISCONNECTED] Client {client_address} disconnected.")
                break

            message = data.decode()

            print(f"[CLIENT {client_address}] {message}")

            if message.lower() == "exit":
                client_socket.send("ACK: Connection closing.".encode())
                break

            response = f"ACK: Server received -> {message}"
            client_socket.send(response.encode())

    except ConnectionResetError:
        print(f"[ERROR] Connection reset by {client_address}")

    except Exception as e:
        print(f"[ERROR] {e}")

    finally:
        client_socket.close()
        print(f"[CLOSED] Connection with {client_address} closed.")


def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server_socket.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server_socket.bind((HOST, PORT))
    server_socket.listen(5)

    print("=" * 50)
    print("SERVER STARTED")
    print(f"Listening on port {PORT}")
    print("Waiting for clients...")
    print("=" * 50)

    try:
        while True:
            client_socket, client_address = server_socket.accept()

            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address)
            )

            client_thread.start()

            print(
                f"[ACTIVE CLIENTS] "
                f"{threading.active_count() - 1}"
            )

    except KeyboardInterrupt:
        print("\n[SERVER] Shutting down...")

    finally:
        server_socket.close()


if __name__ == "__main__":
    start_server()