"""Java starters share their control flow with the C++ examples."""

JAVA = {
    'alternating': """int length = 1;
int best = 1;
for (int i = 1; i < a.length; i++) {
    if ((a[i] % 2 != 0) != (a[i-1] % 2 != 0)) length++;
    else length = 0;
    best = Math.max(best, length);
}
return best;""",
    'atleast': """int count = 0;
for (int i = 0; i < a.length; i++) {
    if (a[i] > k) count++;
}
return count;""",
    'profit': """int low = 0;
int best = 0;
for (int i = 0; i < a.length; i++) {
    best = Math.max(best, a[i] - low);
    low = Math.min(low, a[i]);
}
return best;""",
    'rising': """int length = 1;
int best = 1;
for (int i = 1; i < a.length; i++) {
    if (a[i] >= a[i-1]) length++;
    else length = 1;
    best = Math.max(best, length);
}
return best;""",
    'last': """int lo = 0;
int hi = a.length;
while (lo < hi) {
    int mid = (lo + hi) / 2;
    if (a[mid] < k) lo = mid + 1;
    else hi = mid;
}
if (lo < a.length && a[lo] == k) return lo;
return -1;""",
    'exact': """for (int i = 0; i < a.length; i++) {
    int total = 0;
    for (int j = i; j < a.length; j++) {
        total += a[j];
        if (total == k) return j - i + 1;
    }
}
return 0;""",
    'shortest': """int left = 0;
int total = 0;
int best = a.length + 1;
for (int right = 0; right < a.length; right++) {
    total += a[right];
    while (total >= k) {
        best = Math.min(best, right - left + 1);
        total -= a[left];
        left++;
    }
}
if (best > a.length) return -1;
return best;""",
    'first': """int lo = 0;
int hi = a.length - 1;
while (lo <= hi) {
    int mid = (lo + hi) / 2;
    if (a[mid] == k) return mid;
    if (a[mid] < k) lo = mid + 1;
    else hi = mid - 1;
}
return -1;""",
    'maximum': """int best = 0;
int current = 0;
for (int i = 0; i < a.length; i++) {
    current = Math.max(a[i], current + a[i]);
    best = Math.max(best, current);
}
return best;""",
}


def templates(key, problem):
    java = JAVA[key]
    cpp = java.replace('a.length', 'a.size()').replace('Math.', 'std::')
    return dict(python=problem['code'], java=java, cpp=cpp)
