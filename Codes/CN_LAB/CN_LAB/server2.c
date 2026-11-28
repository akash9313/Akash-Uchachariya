// server.c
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
    char buffer[1024];

    // Initialize Winsock
    if (WSAStartup(MAKEWORD(2, 2), &wsa) != 0)
    {
        printf("WSAStartup failed\n");
        return 1;
    }

    // Create socket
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

    // Server address
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = INADDR_ANY;
    address.sin_port = htons(PORT);

    // Bind
    if (bind(
            server_fd,
            (struct sockaddr *)&address,
            sizeof(address)) == SOCKET_ERROR)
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
    memset(buffer, 0, sizeof(buffer));

    recv(new_socket, buffer, sizeof(buffer) - 1, 0);

    printf("Client says: %s\n", buffer);

    // If client sends GET
    if (strcmp(buffer, "GET") == 0)
    {
        FILE *file = fopen("messages.txt", "r");

        if (file == NULL)
        {
            char *msg = "No messages stored.";
            send(new_socket, msg, strlen(msg), 0);
        }
        else
        {
            char all_messages[4096] = {0};
            char line[1024];

            while (fgets(line, sizeof(line), file))
            {
                strcat(all_messages, line);
            }

            fclose(file);

            send(
                new_socket,
                all_messages,
                strlen(all_messages),
                0
            );
        }
    }
    else
    {
        // Store message in file
        FILE *file = fopen("messages.txt", "a");

        if (file != NULL)
        {
            fprintf(file, "%s\n", buffer);
            fclose(file);

            char *response = "Message stored successfully!";
            send(new_socket, response, strlen(response), 0);

            printf("Message stored.\n");
        }
        else
        {
            char *response = "Error storing message.";
            send(new_socket, response, strlen(response), 0);
        }
    }

    // Close
    closesocket(new_socket);
    closesocket(server_fd);

    WSACleanup();

    return 0;
}