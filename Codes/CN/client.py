import socket

SERVER_IP = "127.0.0.1"
SERVER_PORT = 5000


def start_client():
    client_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    try:
        client_socket.connect(
            (SERVER_IP, SERVER_PORT)
        )

        print("Connected to server.")
        print("Type messages to send.")
        print("Type 'exit' to close the connection.")

        while True:
            message = input("Client: ")

            client_socket.send(message.encode())

            response = client_socket.recv(1024).decode()

            print("Server:", response)

            if message.lower() == "exit":
                break

    except ConnectionRefusedError:
        print("ERROR: Server is not running.")

    except ConnectionResetError:
        print("ERROR: Server closed the connection.")

    except Exception as e:
        print("ERROR:", e)

    finally:
        client_socket.close()
        print("Client connection closed.")


if __name__ == "__main__":
    start_client()