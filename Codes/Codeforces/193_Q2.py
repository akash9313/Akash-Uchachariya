import sys

def solve():
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    t = int(input_data[0])
    idx = 1
    
    out = []
    for _ in range(t):
        n = int(input_data[idx])
        m = int(input_data[idx+1])
        x = int(input_data[idx+2])
        y = int(input_data[idx+3])
        idx += 4
        
        a = [int(val) for val in input_data[idx : idx+x]]
        idx += x
        b = [int(val) for val in input_data[idx : idx+y]]
        idx += y
        
        set_a = set(a)
        set_b = set(b)
        
        both = set_a.intersection(set_b)
        only_a = list(set_a - both)
        only_b = list(set_b - both)
        both_list = list(both)
        
        only_a.sort(reverse=True)
        only_b.sort(reverse=True)
        
        pool = []
        pool.extend(only_a[:n])
        pool.extend(only_b[:m])
        pool.extend(both_list)
        
        pool.sort(reverse=True)
        
        max_capacity = n + m - 1
        ans = sum(pool[:max_capacity])
        
        out.append(str(ans))
        
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    solve()