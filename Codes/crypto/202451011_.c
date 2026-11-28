/*
Name: Akash Uchachariya
Roll No: 202451011
*/

#include <stdio.h>

int P10[10] = {4, 5, 2, 7, 3, 10, 1, 9, 8, 6};
int P8[8] = {6, 3, 7, 9, 8, 5, 10, 4};

int IP[8] = {2, 6, 3, 1, 4, 8, 5, 7};
int IP_INV[8] = {4, 1, 3, 5, 7, 2, 8, 6};

int E[8] = {4, 1, 2, 3, 2, 3, 4, 1};
int P4[4] = {2, 4, 3, 1};

int S0[4][4] = {
    {1, 0, 3, 2},
    {3, 2, 1, 0},
    {0, 2, 1, 3},
    {3, 1, 3, 2}
};

int S1[4][4] = {
    {0, 1, 2, 3},
    {2, 0, 1, 3},
    {3, 0, 1, 0},
    {2, 1, 0, 3}
};

/* Get a bit from the number */
int getBit(int num, int pos, int totalBits)
{
    return (num >> (totalBits - pos)) & 1;
}

/* Perform permutation */
int permutation(int input, int inputBits, int table[], int outputBits)
{
    int output = 0;
    int i;

    for (i = 0; i < outputBits; i++)
    {
        output = (output << 1) |
                 getBit(input, table[i], inputBits);
    }

    return output;
}

/* Perform the given Shift operation */
int shift(int input)
{
    int x[10];
    int output = 0;
    int i;

    for (i = 0; i < 10; i++)
        x[i] = getBit(input, i + 1, 10);

    output = (output << 1) | x[1];
    output = (output << 1) | x[2];
    output = (output << 1) | x[3];
    output = (output << 1) | x[4];
    output = (output << 1) | x[0];

    output = (output << 1) | x[6];
    output = (output << 1) | x[7];
    output = (output << 1) | x[8];
    output = (output << 1) | x[9];
    output = (output << 1) | x[5];

    return output;
}

/* Generate the three keys */
void generateKeys(int key, int *k1, int *k2, int *k3)
{
    int p10Key;
    int s1, s2, s3;

    p10Key = permutation(key, 10, P10, 10);

    s1 = shift(p10Key);
    s2 = shift(s1);
    s3 = shift(s2);

    *k1 = permutation(s1, 10, P8, 8);
    *k2 = permutation(s2, 10, P8, 8);
    *k3 = permutation(s3, 10, P8, 8);
}

/* Get value from S-box */
int sBox(int input, int box[4][4])
{
    int b1, b2, b3, b4;
    int row, col;

    b1 = (input >> 3) & 1;
    b2 = (input >> 2) & 1;
    b3 = (input >> 1) & 1;
    b4 = input & 1;

    row = (b1 << 1) | b4;
    col = (b2 << 1) | b3;

    return box[row][col];
}

/* Round function */
int F(int R, int key)
{
    int expanded;
    int xored;
    int left, right;
    int s0, s1;
    int sOutput;

    expanded = permutation(R, 4, E, 8);
    xored = expanded ^ key;

    left = (xored >> 4) & 0x0F;
    right = xored & 0x0F;

    s0 = sBox(left, S0);
    s1 = sBox(right, S1);

    sOutput = (s0 << 2) | s1;

    return permutation(sOutput, 4, P4, 4);
}

/* Perform one round */
int roundFunction(int block, int key)
{
    int L, R;
    int newL;

    L = (block >> 4) & 0x0F;
    R = block & 0x0F;

    newL = L ^ F(R, key);

    return (newL << 4) | R;
}

/* Swap left and right halves */
int swapHalves(int block)
{
    int L = (block >> 4) & 0x0F;
    int R = block & 0x0F;

    return (R << 4) | L;
}

/* Encrypt plaintext */
int encrypt(int plaintext, int k1, int k2, int k3)
{
    int block;

    block = permutation(plaintext, 8, IP, 8);

    block = roundFunction(block, k1);
    block = swapHalves(block);

    block = roundFunction(block, k2);
    block = swapHalves(block);

    block = roundFunction(block, k3);

    block = permutation(block, 8, IP_INV, 8);

    return block;
}

/* Decrypt ciphertext */
int decrypt(int ciphertext, int k1, int k2, int k3)
{
    int block;

    block = permutation(ciphertext, 8, IP, 8);

    block = roundFunction(block, k3);
    block = swapHalves(block);

    block = roundFunction(block, k2);
    block = swapHalves(block);

    block = roundFunction(block, k1);

    block = permutation(block, 8, IP_INV, 8);

    return block;
}

int main()
{
    int plaintext, key;
    int k1, k2, k3;
    int ciphertext, decrypted;

    scanf("%d", &plaintext);
    scanf("%d", &key);

    if (plaintext <= 0 || plaintext > 255)
        return 0;

    if (key <= 0 || key > 1023)
        return 0;

    generateKeys(key, &k1, &k2, &k3);

    ciphertext = encrypt(plaintext, k1, k2, k3);
    decrypted = decrypt(ciphertext, k1, k2, k3);

    printf("%d\n", ciphertext);
    printf("%d\n", decrypted);

    return 0;
}