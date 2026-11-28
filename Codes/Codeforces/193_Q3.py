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
        idx += 1
        
        a = []
        for _ in range(n):
            a.append(input_data[idx])
            idx += 1
            
        if n == 1:
            out.append("1")
            continue
            
        blocks = []
        current_color = a[0]
        current_len = 1
        
        for i in range(1, n):
            if a[i] == current_color:
                current_len += 1
            else:
                blocks.append((current_color, current_len))
                current_color = a[i]
                current_len = 1
        blocks.append((current_color, current_len))
        
        k = len(blocks)
        if k == 1:
            out.append("1")
            continue
            
        can_add_two = False
        for i in range(k - 1):
            if blocks[i][1] >= 2 and blocks[i+1][1] >= 2:
                can_add_two = True
                break
                
        if can_add_two:
            out.append(str(k + 2))
            continue
            
        can_add_one = False
        for i in range(k):
            if blocks[i][1] >= 2:
                if i < k - 1:
                    if i + 1 == k - 1 or blocks[i+2][0] != blocks[i][0]:
                        can_add_one = True
                        break
                if i > 0:
                    if i - 1 == 0 or blocks[i-2][0] != blocks[i][0]:
                        can_add_one = True
                        break
                        
        if can_add_one:
            out.append(str(k + 1))
        else:
            out.append(str(k))
            
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    solve()