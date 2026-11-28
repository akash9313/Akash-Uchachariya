#include <iostream>
#include <string>
#include <algorithm>

using namespace std;

void solve() {
    long long X, Y;
    cin >> X >> Y;

    long long best_dist = -1;
    long long best_k = -1;
    long long best_p = -1;

    for (long long k = 0; k * (k + 1) / 2 <= X + Y; ++k) {
        long long S = k * (k + 1) / 2;
        
        long long min_p = max(0LL, S - Y);
        long long max_p = min(X, S);

        if (min_p > max_p) continue;

        long long ideal_p = (X - Y + S) / 2;
        
        long long candidates[2] = {ideal_p, ideal_p + 1};
        
        for (long long p : candidates) {
            long long p_clamped = max(min_p, min(max_p, p));
            long long q = S - p_clamped;
            
            long long dist = (X - p_clamped) * (X - p_clamped) + (Y - q) * (Y - q);
            
            if (best_dist == -1 || dist < best_dist) {
                best_dist = dist;
                best_k = k;
                best_p = p_clamped;
            }
        }
    }

    string ans = "";
    long long curr_p = best_p;
    
    for (long long w = best_k; w >= 1; --w) {
        if (curr_p >= w) {
            ans += "X";
            curr_p -= w;
        } else {
            ans += "Y";
        }
    }
    
    cout << ans << "\n";
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    
    int t;
    if (cin >> t) {
        while (t--) {
            solve();
        }
    }
    return 0;
}