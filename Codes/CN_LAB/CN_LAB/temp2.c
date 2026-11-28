#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <winsock2.h>

#pragma comment(lib, "ws2_32.lib")

#define PORT 12345

int main()
{
    WSADATA wsa;
    SOCKET server_fd, new_socket;
    struct sockaddr_in address;
    int addrlen = sizeof(address);
    int opt = 1;
    char buffer[1024] = {0};

    char *hello = "Hello Client, message received!";

    // Initialize Winsock
    if (WSAStartup(MAKEWORD(2, 2), &wsa) != 0)
    {
        printf("WSAStartup failed\n");
        return 1;
    }

    // Create socket, IPv4, TCP
    server_fd = socket(AF_INET, SOCK_STREAM, 0);

    if (server_fd == INVALID_SOCKET)
    {
        printf("Socket failed\n");
        WSACleanup();
        return 1;
    }

    // Allow reuse of address
    setsockopt(
        server_fd,
        SOL_SOCKET,
        SO_REUSEADDR,
        (char *)&opt,
        sizeof(opt)
    );

    // Server address, use IPv4
    address.sin_family = AF_INET;

    // Listen for connections coming from any IPv4 network
    address.sin_addr.s_addr = INADDR_ANY;

    // Server should listen at this port
    address.sin_port = htons(PORT);

    // Bind
    if (bind(server_fd, (struct sockaddr *)&address, sizeof(address)) == SOCKET_ERROR)
    {
        printf("Bind failed\n");
        closesocket(server_fd);
        WSACleanup();
        return 1;
    }

    // Listen
    if (listen(server_fd, 3) == SOCKET_ERROR)
    {
        printf("Listen failed\n");
        closesocket(server_fd);
        WSACleanup();
        return 1;
    }

    printf("Server listening on port %d...\n", PORT);

    // Accept client
    new_socket = accept(
        server_fd,
        (struct sockaddr *)&address,
        &addrlen
    );

    if (new_socket == INVALID_SOCKET)
    {
        printf("Accept failed\n");
        closesocket(server_fd);
        WSACleanup();
        return 1;
    }

    printf("Client connected!\n");

    // Receive message
    recv(new_socket, buffer, sizeof(buffer) - 1, 0);

    printf("Client says: %s\n", buffer);

    // Send response
    send(new_socket, hello, strlen(hello), 0);

    printf("Response sent to client.\n");

    // Close sockets
    closesocket(new_socket);
    closesocket(server_fd);
    WSACleanup();

    return 0;
}