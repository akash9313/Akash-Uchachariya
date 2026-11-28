#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <winsock2.h>
#include <ws2tcpip.h>

#pragma comment(lib, "ws2_32.lib")

#define PORT 12345

int main()
{
    WSADATA wsa;
    SOCKET sock;
    struct sockaddr_in serv_addr;
    char buffer[1024] = {0};

    char *hello = "Hello Server, this is Client.";

    // Start Winsock
    if (WSAStartup(MAKEWORD(2, 2), &wsa) != 0)
    {
        printf("WSAStartup failed\n");
        return 1;
    }

    // Create socket
    sock = socket(AF_INET, SOCK_STREAM, 0);

    if (sock == INVALID_SOCKET)
    {
        printf("Socket creation error\n");
        WSACleanup();
        return 1;
    }

    // Server address
    serv_addr.sin_family = AF_INET;
    serv_addr.sin_port = htons(PORT);

    // For testing both programs on the same computer
    serv_addr.sin_addr.s_addr = inet_addr("127.0.0.1");
    // Connect to server
    if (connect(
            sock,
            (struct sockaddr *)&serv_addr,
            sizeof(serv_addr)) == SOCKET_ERROR)
    {
        printf("Connection failed\n");
        closesocket(sock);
        WSACleanup();
        return 1;
    }

    printf("Connected to server!\n");

    // Send message
    send(sock, hello, strlen(hello), 0);

    printf("Message sent to server.\n");

    // Receive response
    recv(sock, buffer, sizeof(buffer) - 1, 0);

    printf("Server says: %s\n", buffer);

    // Close socket
    closesocket(sock);
    WSACleanup();

    return 0;
}