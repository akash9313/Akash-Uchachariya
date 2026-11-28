//Name: Akash Uchachariya
//Roll No. 202451011


#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>

#define TOTAL_PAIRS 8000
#define BLOCK_SIZE 16

int S[16] = {
    0xE, 0x4, 0xD, 0x1,
    0x2, 0xF, 0xB, 0x8,
    0x3, 0xA, 0x6, 0xC,
    0x5, 0x9, 0x0, 0x7
};

int inverseS[16];

int P[16] = {
    1, 5, 9, 13,
    2, 6, 10, 14,
    3, 7, 11, 15,
    4, 8, 12, 16
};

int getBit(uint16_t value, int position)
{
    return (value >> (16 - position)) & 1;
}

uint16_t setBit(uint16_t value, int position, int bit)
{
    int shift = 16 - position;

    if (bit)
        value |= (uint16_t)(1u << shift);
    else
        value &= (uint16_t)~(1u << shift);

    return value;
}

void makeInverseSBox(void)
{
    int i;

    for (i = 0; i < 16; i++)
        inverseS[S[i]] = i;
}

uint16_t substitute(uint16_t value)
{
    uint16_t result = 0;
    int i;

    for (i = 0; i < 4; i++) {
        int shift = 12 - 4 * i;
        int nibble = (value >> shift) & 0xF;

        result |= (uint16_t)(S[nibble] << shift);
    }

    return result;
}

uint16_t inverseSubstitute(uint16_t value)
{
    uint16_t result = 0;
    int i;

    for (i = 0; i < 4; i++) {
        int shift = 12 - 4 * i;
        int nibble = (value >> shift) & 0xF;

        result |= (uint16_t)(inverseS[nibble] << shift);
    }

    return result;
}

uint16_t permute(uint16_t value)
{
    uint16_t result = 0;
    int i;

    for (i = 0; i < BLOCK_SIZE; i++) {
        int bit = getBit(value, i + 1);
        result = setBit(result, P[i], bit);
    }

    return result;
}

void makeRoundKeys(uint32_t masterKey, uint16_t roundKey[5])
{
    roundKey[0] = (masterKey >> 16) & 0xFFFF;
    roundKey[1] = (masterKey >> 12) & 0xFFFF;
    roundKey[2] = (masterKey >> 8) & 0xFFFF;
    roundKey[3] = (masterKey >> 4) & 0xFFFF;
    roundKey[4] = masterKey & 0xFFFF;
}

uint16_t encrypt(uint16_t plaintext, uint16_t roundKey[5])
{
    uint16_t state = plaintext ^ roundKey[0];
    int round;

    for (round = 0; round < 3; round++) {
        state = substitute(state);
        state = permute(state);
        state ^= roundKey[round + 1];
    }

    state = substitute(state);
    state ^= roundKey[4];

    return state;
}

uint32_t randomKey(void)
{
    uint32_t high = (uint32_t)(rand() & 0xFFFF);
    uint32_t low = (uint32_t)(rand() & 0xFFFF);

    return (high << 16) | low;
}

uint16_t randomPlaintext(void)
{
    uint16_t high = (uint16_t)(rand() & 0xFF);
    uint16_t low = (uint16_t)(rand() & 0xFF);

    return (uint16_t)((high << 8) | low);
}

int testCandidate(uint16_t plaintext, uint16_t ciphertext,
                  int L1, int L2)
{
    int plainParity;
    int upperNibble;
    int lowerNibble;
    uint16_t partial;
    uint16_t beforeLastSBox;
    int result;

    upperNibble = (ciphertext >> 8) & 0xF;
    lowerNibble = ciphertext & 0xF;

    upperNibble ^= L1;
    lowerNibble ^= L2;

    upperNibble = inverseS[upperNibble];
    lowerNibble = inverseS[lowerNibble];

    partial = (uint16_t)((upperNibble << 8) | lowerNibble);
    beforeLastSBox = partial;

    plainParity = getBit(plaintext, 5)
                ^ getBit(plaintext, 7)
                ^ getBit(plaintext, 8)
                ^ getBit(beforeLastSBox, 6)
                ^ getBit(beforeLastSBox, 8)
                ^ getBit(beforeLastSBox, 14)
                ^ getBit(beforeLastSBox, 16);

    result = plainParity;

    return result;
}

int main(void)
{
    uint16_t roundKey[5];
    uint16_t plaintext[TOTAL_PAIRS];
    uint16_t ciphertext[TOTAL_PAIRS];

    int count[16][16] = {0};
    int score[16][16] = {0};

    uint32_t masterKey;
    int i, L1, L2;
    int bestL1 = 0, bestL2 = 0;
    int maximum = -1;

    srand((unsigned int)time(NULL));
    makeInverseSBox();

    masterKey = randomKey();
    makeRoundKeys(masterKey, roundKey);

    printf("SPN Linear Cryptanalysis\n");
    printf("------------------------\n");
    printf("Number of pairs: %d\n\n", TOTAL_PAIRS);

    for (i = 0; i < TOTAL_PAIRS; i++) {
        plaintext[i] = randomPlaintext();
        ciphertext[i] = encrypt(plaintext[i], roundKey);
    }

    printf("Plaintext-ciphertext pairs generated successfully.\n");
    printf("Testing all 256 candidate subkeys...\n\n");

    for (L1 = 0; L1 < 16; L1++) {
        for (L2 = 0; L2 < 16; L2++) {

            for (i = 0; i < TOTAL_PAIRS; i++) {
                int parity = testCandidate(
                    plaintext[i], ciphertext[i], L1, L2
                );

                if (parity == 0)
                    count[L1][L2]++;
            }

            score[L1][L2] = abs(
                count[L1][L2] - TOTAL_PAIRS / 2
            );
        }
    }

    for (L1 = 0; L1 < 16; L1++) {
        for (L2 = 0; L2 < 16; L2++) {
            if (score[L1][L2] > maximum) {
                maximum = score[L1][L2];
                bestL1 = L1;
                bestL2 = L2;
            }
        }
    }

    printf("Candidate Subkey Counts\n");
    printf("-----------------------\n");
    printf(" L1  L2     Count     Deviation\n");

    for (L1 = 0; L1 < 16; L1++) {
        for (L2 = 0; L2 < 16; L2++) {
            printf(" %X   %X     %5d       %5d\n",
                   L1, L2, count[L1][L2], score[L1][L2]);
        }
    }

    printf("\nMost likely candidate subkey:\n");
    printf("L1 = %X, L2 = %X\n", bestL1, bestL2);

    printf("Candidate 8-bit value = %02X\n",
           (bestL1 << 4) | bestL2);

    printf("\nActual selected last-round key bits:\n");
    printf("K5 nibble 2 = %X\n",
           (roundKey[4] >> 8) & 0xF);
    printf("K5 nibble 4 = %X\n",
           roundKey[4] & 0xF);

    printf("Actual 8-bit value = %02X\n",
           (((roundKey[4] >> 8) & 0xF) << 4)
            | (roundKey[4] & 0xF));

    return 0;
}