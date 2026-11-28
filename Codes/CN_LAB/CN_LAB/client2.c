// client.c

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <winsock2.h>

#pragma comment(lib, "ws2_32.lib")

#define PORT 12345

int main()
{
    WSADATA wsa;
    SOCKET sock;
    struct sockaddr_in serv_addr;
    char buffer[4096] = {0};
    char message[1024];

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

    // Server IP
    serv_addr.sin_addr.s_addr = inet_addr("127.0.0.1");

    // Connect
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

    // Ask user
    printf("\nEnter message to store\n");
    printf("Or type GET to retrieve messages:\n");

    fgets(message, sizeof(message), stdin);
    message[strcspn(message, "\n")] = '\0';

    // Send
    send(sock, message, strlen(message), 0);

    // Receive response
    recv(sock, buffer, sizeof(buffer) - 1, 0);

    printf("\nServer response:\n%s\n", buffer);

    // Close
    closesocket(sock);
    WSACleanup();

    return 0;
}