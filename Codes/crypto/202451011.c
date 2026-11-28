// Name: Akash
// Roll Number: 202451011
// CS-369 Lab Assignment III

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

#define P 1021
#define A 449
#define B 233

typedef unsigned char byte;

/* SHA-512 round constants and compression function. */
static const uint64_t sha_constants[80] = {
    0x428a2f98d728ae22ULL,0x7137449123ef65cdULL,0xb5c0fbcfec4d3b2fULL,0xe9b5dba58189dbbcULL,
    0x3956c25bf348b538ULL,0x59f111f1b605d019ULL,0x923f82a4af194f9bULL,0xab1c5ed5da6d8118ULL,
    0xd807aa98a3030242ULL,0x12835b0145706fbeULL,0x243185be4ee4b28cULL,0x550c7dc3d5ffb4e2ULL,
    0x72be5d74f27b896fULL,0x80deb1fe3b1696b1ULL,0x9bdc06a725c71235ULL,0xc19bf174cf692694ULL,
    0xe49b69c19ef14ad2ULL,0xefbe4786384f25e3ULL,0x0fc19dc68b8cd5b5ULL,0x240ca1cc77ac9c65ULL,
    0x2de92c6f592b0275ULL,0x4a7484aa6ea6e483ULL,0x5cb0a9dcbd41fbd4ULL,0x76f988da831153b5ULL,
    0x983e5152ee66dfabULL,0xa831c66d2db43210ULL,0xb00327c898fb213fULL,0xbf597fc7beef0ee4ULL,
    0xc6e00bf33da88fc2ULL,0xd5a79147930aa725ULL,0x06ca6351e003826fULL,0x142929670a0e6e70ULL,
    0x27b70a8546d22ffcULL,0x2e1b21385c26c926ULL,0x4d2c6dfc5ac42aedULL,0x53380d139d95b3dfULL,
    0x650a73548baf63deULL,0x766a0abb3c77b2a8ULL,0x81c2c92e47edaee6ULL,0x92722c851482353bULL,
    0xa2bfe8a14cf10364ULL,0xa81a664bbc423001ULL,0xc24b8b70d0f89791ULL,0xc76c51a30654be30ULL,
    0xd192e819d6ef5218ULL,0xd69906245565a910ULL,0xf40e35855771202aULL,0x106aa07032bbd1b8ULL,
    0x19a4c116b8d2d0c8ULL,0x1e376c085141ab53ULL,0x2748774cdf8eeb99ULL,0x34b0bcb5e19b48a8ULL,
    0x391c0cb3c5c95a63ULL,0x4ed8aa4ae3418acbULL,0x5b9cca4f7763e373ULL,0x682e6ff3d6b2b8a3ULL,
    0x748f82ee5defb2fcULL,0x78a5636f43172f60ULL,0x84c87814a1f0ab72ULL,0x8cc702081a6439ecULL,
    0x90befffa23631e28ULL,0xa4506cebde82bde9ULL,0xbef9a3f7b2c67915ULL,0xc67178f2e372532bULL,
    0xca273eceea26619cULL,0xd186b8c721c0c207ULL,0xeada7dd6cde0eb1eULL,0xf57d4f7fee6ed178ULL,
    0x06f067aa72176fbaULL,0x0a637dc5a2c898a6ULL,0x113f9804bef90daeULL,0x1b710b35131c471bULL,
    0x28db77f523047d84ULL,0x32caab7b40c72493ULL,0x3c9ebe0a15c9bebcULL,0x431d67c49c100d4cULL,
    0x4cc5d4becb3e42b6ULL,0x597f299cfc657e2aULL,0x5fcb6fab3ad6faecULL,0x6c44198c4a475817ULL
};

uint64_t rotate_right(uint64_t value, int bits) {
    return (value >> bits) | (value << (64 - bits));
}

void sha512_block(uint64_t hash[8], const byte block[128]) {
    uint64_t words[80];
    for (int i = 0; i < 16; i++) {
        words[i] = 0;
        for (int j = 0; j < 8; j++)
            words[i] = (words[i] << 8) | block[i * 8 + j];
    }
    for (int i = 16; i < 80; i++) {
        uint64_t s0 = rotate_right(words[i - 15], 1) ^
                      rotate_right(words[i - 15], 8) ^ (words[i - 15] >> 7);
        uint64_t s1 = rotate_right(words[i - 2], 19) ^
                      rotate_right(words[i - 2], 61) ^ (words[i - 2] >> 6);
        words[i] = words[i - 16] + s0 + words[i - 7] + s1;
    }

    uint64_t a = hash[0], b = hash[1], c = hash[2], d = hash[3];
    uint64_t e = hash[4], f = hash[5], g = hash[6], h = hash[7];
    for (int i = 0; i < 80; i++) {
        uint64_t s1 = rotate_right(e, 14) ^ rotate_right(e, 18) ^ rotate_right(e, 41);
        uint64_t choice = (e & f) ^ (~e & g);
        uint64_t temp1 = h + s1 + choice + sha_constants[i] + words[i];
        uint64_t s0 = rotate_right(a, 28) ^ rotate_right(a, 34) ^ rotate_right(a, 39);
        uint64_t majority = (a & b) ^ (a & c) ^ (b & c);
        uint64_t temp2 = s0 + majority;
        h = g; g = f; f = e; e = d + temp1;
        d = c; c = b; b = a; a = temp1 + temp2;
    }
    hash[0] += a; hash[1] += b; hash[2] += c; hash[3] += d;
    hash[4] += e; hash[5] += f; hash[6] += g; hash[7] += h;
}

/* Standalone SHA-512 for the short messages used in this assignment. */
void SHA512(const byte *data, size_t length, byte digest[64]) {
    uint64_t hash[8] = {
        0x6a09e667f3bcc908ULL,0xbb67ae8584caa73bULL,
        0x3c6ef372fe94f82bULL,0xa54ff53a5f1d36f1ULL,
        0x510e527fade682d1ULL,0x9b05688c2b3e6c1fULL,
        0x1f83d9abfb41bd6bULL,0x5be0cd19137e2179ULL
    };
    size_t complete = length / 128;
    size_t remaining = length % 128;
    for (size_t i = 0; i < complete; i++)
        sha512_block(hash, data + 128 * i);

    byte padded[256] = {0};
    memcpy(padded, data + complete * 128, remaining);
    padded[remaining] = 0x80;
    size_t blocks = remaining >= 112 ? 2 : 1;
    uint64_t bit_length = (uint64_t)length * 8;
    for (int i = 0; i < 8; i++)
        padded[blocks * 128 - 1 - i] = (byte)(bit_length >> (8 * i));
    for (size_t i = 0; i < blocks; i++)
        sha512_block(hash, padded + i * 128);

    for (int i = 0; i < 8; i++)
        for (int j = 0; j < 8; j++)
            digest[i * 8 + j] = (byte)(hash[i] >> (56 - 8 * j));
}

typedef struct {
    int x, y;
    int infinity;
} Point;

static const byte aes_sbox[256] = {
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16
};

static byte sub[256], inverse_sub[256];
static const byte mix[4][4] = {
    {0x01,0x02,0x03,0x05}, {0x05,0x01,0x02,0x03},
    {0x03,0x05,0x01,0x02}, {0x02,0x03,0x05,0x01}
};
/* Corrected inverse matrix supplied in the updated PDF (hexadecimal). */
static const byte inverse_mix[4][4] = {
    {0xff,0xa6,0x1b,0xe5}, {0xe5,0xff,0xa6,0x1b},
    {0x1b,0xe5,0xff,0xa6}, {0xa6,0x1b,0xe5,0xff}
};

int mod(int n) {
    n %= P;
    return n < 0 ? n + P : n;
}

/* Fermat's theorem gives an inverse since P is prime. */
int power_mod(int base, int exponent) {
    int result = 1;
    base = mod(base);
    while (exponent > 0) {
        if (exponent & 1) result = mod(result * base);
        base = mod(base * base);
        exponent >>= 1;
    }
    return result;
}

Point point_add(Point p, Point q) {
    Point zero = {0, 1, 1};
    if (p.infinity) return q;
    if (q.infinity) return p;
    if (p.x == q.x && mod(p.y + q.y) == 0) return zero;

    int numerator, denominator;
    if (p.x == q.x && p.y == q.y) {
        numerator = mod(3 * p.x * p.x + A);
        denominator = mod(2 * p.y);
    } else {
        numerator = mod(q.y - p.y);
        denominator = mod(q.x - p.x);
    }
    if (denominator == 0) return zero;
    int slope = mod(numerator * power_mod(denominator, P - 2));
    Point answer;
    answer.x = mod(slope * slope - p.x - q.x);
    answer.y = mod(slope * (p.x - answer.x) - p.y);
    answer.infinity = 0;
    return answer;
}

Point scalar_multiply(Point p, int n) {
    Point result = {0, 1, 1};
    while (n > 0) {
        if (n & 1) result = point_add(result, p);
        p = point_add(p, p);
        n >>= 1;
    }
    return result;
}

/* Generate a random curve point whose order is greater than 231. */
Point random_base_point(void) {
    for (;;) {
        int x = rand() % P;
        int rhs = mod(x * x * x + A * x + B);
        int possible_y[2], count = 0;
        for (int y = 0; y < P; y++) {
            if (mod(y * y) == rhs) {
                possible_y[count++] = y;
                if (count == 2) break;
            }
        }
        if (!count) continue;
        Point p = {x, possible_y[rand() % count], 0};
        if (!scalar_multiply(p, 231).infinity) {
            /* Ensure every allowed individual private key has a valid public point. */
            int valid = 1;
            Point current = {0, 1, 1};
            for (int i = 1; i <= 231; i++) {
                current = point_add(current, p);
                if (current.infinity) { valid = 0; break; }
            }
            if (valid) return p;
        }
    }
}

/* The assignment uses x^8+x^4+x^3+x^2+1 (0x11d), not AES's 0x11b. */
byte gf_multiply(byte a, byte b) {
    byte result = 0;
    for (int i = 0; i < 8; i++) {
        if (b & 1) result ^= a;
        int carry = a & 0x80;
        a <<= 1;
        if (carry) a ^= 0x1d;
        b >>= 1;
    }
    return result;
}

void prepare_sboxes(void) {
    for (int i = 0; i < 256; i++) {
        sub[i] = aes_sbox[gf_multiply(111, (byte)i) ^ 212];
        inverse_sub[sub[i]] = (byte)i;
    }
}

void add_round_key(byte state[16], const byte keys[240], int round) {
    for (int i = 0; i < 16; i++) state[i] ^= keys[round * 16 + i];
}

void substitute(byte state[16], int inverse) {
    for (int i = 0; i < 16; i++)
        state[i] = inverse ? inverse_sub[state[i]] : sub[state[i]];
}

/* State uses AES column-major storage: state[row + 4 * column]. */
void shift_rows(byte state[16], int inverse) {
    byte copy[16];
    for (int i = 0; i < 16; i++) copy[i] = state[i];
    for (int row = 0; row < 4; row++)
        for (int col = 0; col < 4; col++) {
            int from = inverse ? (col - row + 4) % 4 : (col + row) % 4;
            state[row + 4 * col] = copy[row + 4 * from];
        }
}

void mix_columns(byte state[16], int inverse) {
    const byte (*matrix)[4] = inverse ? inverse_mix : mix;
    for (int col = 0; col < 4; col++) {
        byte old[4], result[4] = {0};
        for (int row = 0; row < 4; row++) old[row] = state[row + 4 * col];
        for (int row = 0; row < 4; row++)
            for (int k = 0; k < 4; k++)
                result[row] ^= gf_multiply(matrix[row][k], old[k]);
        for (int row = 0; row < 4; row++) state[row + 4 * col] = result[row];
    }
}

/* AES-256 expands a 32-byte key into 15 round keys (240 bytes). */
void expand_key(const byte key[32], byte expanded[240]) {
    for (int i = 0; i < 32; i++) expanded[i] = key[i];
    byte rcon = 1;
    for (int i = 8; i < 60; i++) {
        byte temp[4];
        for (int j = 0; j < 4; j++) temp[j] = expanded[4 * (i - 1) + j];
        if (i % 8 == 0) {
            byte first = temp[0];
            temp[0] = sub[temp[1]] ^ rcon;
            temp[1] = sub[temp[2]];
            temp[2] = sub[temp[3]];
            temp[3] = sub[first];
            rcon = gf_multiply(rcon, 2);
        } else if (i % 8 == 4) {
            for (int j = 0; j < 4; j++) temp[j] = sub[temp[j]];
        }
        for (int j = 0; j < 4; j++)
            expanded[4 * i + j] = expanded[4 * (i - 8) + j] ^ temp[j];
    }
}

void aes256_block(const byte input[16], byte output[16],
                  const byte expanded[240], int decrypt) {
    byte state[16];
    for (int i = 0; i < 16; i++) state[i] = input[i];

    if (!decrypt) {
        add_round_key(state, expanded, 0);
        for (int round = 1; round < 14; round++) {
            substitute(state, 0);
            shift_rows(state, 0);
            mix_columns(state, 0);
            add_round_key(state, expanded, round);
        }
        substitute(state, 0);
        shift_rows(state, 0);
        add_round_key(state, expanded, 14);
    } else {
        add_round_key(state, expanded, 14);
        for (int round = 13; round >= 1; round--) {
            shift_rows(state, 1);
            substitute(state, 1);
            add_round_key(state, expanded, round);
            mix_columns(state, 1);
        }
        shift_rows(state, 1);
        substitute(state, 1);
        add_round_key(state, expanded, 0);
    }
    for (int i = 0; i < 16; i++) output[i] = state[i];
}

/* EDE: encrypt K1, decrypt K2, encrypt K1. Decryption reverses it. */
void triple_aes(const byte input[16], byte output[16], const byte key[64], int decrypt) {
    byte key1[240], key2[240], temp1[16], temp2[16];
    expand_key(key, key1);
    expand_key(key + 32, key2);
    if (!decrypt) {
        aes256_block(input, temp1, key1, 0);
        aes256_block(temp1, temp2, key2, 1);
        aes256_block(temp2, output, key1, 0);
    } else {
        aes256_block(input, temp1, key1, 1);
        aes256_block(temp1, temp2, key2, 0);
        aes256_block(temp2, output, key1, 1);
    }
}

/* MAC = SHA512((K xor 125) || SHA512(K xor 215) || message). */
void make_mac(const byte key[64], const byte message[16], byte mac[64]) {
    byte inner_input[64], inner_hash[64], outer_input[144];
    for (int i = 0; i < 64; i++) {
        inner_input[i] = key[i] ^ 215;
        outer_input[i] = key[i] ^ 125;
    }
    SHA512(inner_input, 64, inner_hash);
    for (int i = 0; i < 64; i++) outer_input[64 + i] = inner_hash[i];
    for (int i = 0; i < 16; i++) outer_input[128 + i] = message[i];
    SHA512(outer_input, sizeof(outer_input), mac);
}

void print_bytes(const char *label, const byte *data, int size) {
    printf("%s", label);
    for (int i = 0; i < size; i++) printf("%02x%s", data[i], i + 1 == size ? "\n" : " ");
}

int main(void) {
    int nA, nB;
    byte message[16], ciphertext[16], decrypted[16];
    byte KA[64], KB[64], macA[64], macB[64];

    srand((unsigned int)time(NULL));
    prepare_sboxes();

    printf("Enter Alice's private key (1 to 231): ");
    if (scanf("%d", &nA) != 1 || nA < 1 || nA > 231) {
        printf("Invalid Alice private key.\n");
        return 1;
    }
    printf("Enter Bob's private key (1 to 231): ");
    if (scanf("%d", &nB) != 1 || nB < 1 || nB > 231) {
        printf("Invalid Bob private key.\n");
        return 1;
    }

    /* Retry the random base point if these keys yield the point at infinity. */
    Point alpha, publicA, publicB, sharedA, sharedB;
    do {
        alpha = random_base_point();
        publicA = scalar_multiply(alpha, nA);
        publicB = scalar_multiply(alpha, nB);
        sharedA = scalar_multiply(publicB, nA);
        sharedB = scalar_multiply(publicA, nB);
    } while (sharedA.infinity || sharedB.infinity);

    printf("\nRandom point alpha: (%d, %d)\n", alpha.x, alpha.y);
    printf("Shared secret SK: (%d, %d)\n", sharedA.x, sharedA.y);

    /* Each coordinate is 0..1020, encoded as two big-endian bytes. */
    byte secretA[4] = {(byte)(sharedA.x >> 8), (byte)sharedA.x,
                       (byte)(sharedA.y >> 8), (byte)sharedA.y};
    byte secretB[4] = {(byte)(sharedB.x >> 8), (byte)sharedB.x,
                       (byte)(sharedB.y >> 8), (byte)sharedB.y};
    SHA512(secretA, sizeof(secretA), KA);
    SHA512(secretB, sizeof(secretB), KB);
    print_bytes("KA (64 bytes): ", KA, 64);
    print_bytes("KB (64 bytes): ", KB, 64);

    printf("\nEnter 16 message bytes in hexadecimal (space separated):\n");
    for (int i = 0; i < 16; i++) {
        unsigned int value;
        if (scanf("%2x", &value) != 1 || value > 255) {
            printf("Invalid message byte.\n");
            return 1;
        }
        message[i] = (byte)value;
    }

    triple_aes(message, ciphertext, KA, 0);
    make_mac(KA, message, macA);
    print_bytes("\nAlice ciphertext CA: ", ciphertext, 16);
    print_bytes("Alice MACA: ", macA, 64);

    triple_aes(ciphertext, decrypted, KB, 1);
    make_mac(KB, decrypted, macB);
    print_bytes("\nBob decrypted MB: ", decrypted, 16);
    print_bytes("Bob MACB: ", macB, 64);

    int equal_keys = 1, equal_message = 1, equal_mac = 1;
    for (int i = 0; i < 64; i++) {
        if (KA[i] != KB[i]) equal_keys = 0;
        if (macA[i] != macB[i]) equal_mac = 0;
    }
    for (int i = 0; i < 16; i++)
        if (message[i] != decrypted[i]) equal_message = 0;
    printf("\nKA = KB: %s\n", equal_keys ? "YES" : "NO");
    printf("MA = MB: %s\n", equal_message ? "YES" : "NO");
    printf("MACA = MACB: %s\n", equal_mac ? "YES" : "NO");
    return equal_keys && equal_message && equal_mac ? 0 : 1;
}
