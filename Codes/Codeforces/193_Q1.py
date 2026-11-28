import math

n = int(input())

for _ in range(n):
    x = int(input()) + 1
    
    prime = True
    for i in range(2, math.isqrt(x)+1):
        if x%i==0:
            prime=False
            break
    print("YES" if prime else "NO")