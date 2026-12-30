"""Small independent specifications. All public indices are zero based."""
from itertools import accumulate


def shortest(a, k):
    prefix = list(accumulate(a, initial=0))
    for size in range(1, len(a) + 1):
        for start in range(len(a) - size + 1):
            if prefix[start + size] - prefix[start] >= k:
                return size, [start, start + size - 1]
    return -1, []


def maximum(a, k):
    total, i, j = max((sum(a[i:j+1]), i, j)
                      for i in range(len(a)) for j in range(i, len(a)))
    return total, [i, j]


def first(a, k):
    for i, x in enumerate(a):
        if x == k:
            return i, [i, i]
    return -1, []


def exact(a, k):
    first = {0: -1}
    best, witness = 0, []
    for i, total in enumerate(accumulate(a)):
        start = first.get(total - k)
        if start is not None and i - start > best:
            best, witness = i - start, [start + 1, i]
        first.setdefault(total, i)
    return best, witness


def last(a, k):
    for i in reversed(range(len(a))):
        if a[i] == k:
            return i, [i, i]
    return -1, []


def rising(a, k):
    start, best, witness = 0, 1, [0, 0]
    for i in range(1, len(a)):
        if a[i] <= a[i-1]:
            start = i
        if i - start + 1 > best:
            best, witness = i - start + 1, [start, i]
    return best, witness


def profit(a, k):
    best, witness = 0, []
    for i in range(len(a)):
        for j in range(i+1, len(a)):
            if a[j] - a[i] > best:
                best, witness = a[j] - a[i], [i, j]
    return best, witness


def atleast(a, k):
    return sum(x >= k for x in a), []


def alternating(a, k):
    best, witness = 1, [0, 0]
    for i in range(len(a)):
        for j in range(i+1, len(a)):
            if a[j] % 2 == a[j-1] % 2:
                break
            if j-i+1 > best:
                best, witness = j-i+1, [i,j]
    return best, witness


PROBLEMS = {
    'alternating': dict(
        name='Longest alternating parity run', tag='Dynamic programming',
        spec='Return the longest nonempty contiguous length with alternating odd and even values. k is unused.',
        oracle=alternating, sample=([2, 4, 1, 6], 0),
        note='Resetting to zero after equal parity loses the current value, which can always begin a new run.',
        code="""length = 1
best = 1
for i in range(1, len(a)):
    if (a[i] % 2 != 0) != (a[i-1] % 2 != 0):
        length += 1
    else:
        length = 0
    best = max(best, length)
return best"""),
    'atleast': dict(
        name='Count threshold matches', tag='Linear scan',
        spec='Return the number of values greater than or equal to k.',
        oracle=atleast, sample=([3, 1, 3, 4], 3),
        note='Using strict greater-than misses values exactly equal to the threshold.',
        code="""count = 0
for i in range(len(a)):
    if a[i] > k:
        count += 1
return count"""),
    'profit': dict(
        name='Maximum trading gain', tag='Greedy',
        spec='Return the maximum gain a[j] − a[i] with i < j, or 0 if no gain is possible. k is unused.',
        oracle=profit, sample=([4, 7, 2, 8], 0),
        note='The running minimum must come from the array. Starting at zero can invent an earlier price.',
        code="""low = 0
best = 0
for i in range(len(a)):
    best = max(best, a[i] - low)
    low = min(low, a[i])
return best"""),
    'rising': dict(
        name='Longest increasing run', tag='Linear scan',
        spec='Find the longest strictly increasing contiguous length. k is unused.',
        oracle=rising, sample=([1, 2, 2, 3], 0),
        note='Equal neighbors break a strictly increasing run. Reset the length to one on a tie.',
        code="""length = 1
best = 1
for i in range(1, len(a)):
    if a[i] >= a[i-1]:
        length += 1
    else:
        length = 1
    best = max(best, length)
return best"""),
    'last': dict(
        name='Last occurrence', tag='Binary search',
        spec='Return the last index of k in a sorted array, or −1 if missing.',
        oracle=last, sample=([1, 2, 2, 2, 4], 2),
        note='Stopping at the first equal value ignores later duplicates. Save the candidate and search to the right.',
        code="""lo = 0
hi = len(a)
while lo < hi:
    mid = (lo + hi) // 2
    if a[mid] < k:
        lo = mid + 1
    else:
        hi = mid
if lo < len(a) and a[lo] == k:
    return lo
return -1"""),
    'exact': dict(
        name='Longest exact sum', tag='Prefix sums',
        spec='Return the longest contiguous length with sum equal to k, or 0 if missing. Negative values are allowed.',
        oracle=exact, sample=([3, -1, 1], 3),
        note='The first match may be shorter than a later one. Save the best length and keep searching.',
        code="""for i in range(len(a)):
    total = 0
    for j in range(i, len(a)):
        total += a[j]
        if total == k:
            return j - i + 1
return 0"""),
    'shortest': dict(
        name='Shortest subarray', tag='Sliding window',
        spec='Return the shortest nonempty contiguous length with sum ≥ k, or −1. Values can be negative. k is positive.',
        oracle=shortest, sample=([2, -3, 1, 5, -2, 3], 5),
        note='With negative numbers, dropping the left value can increase the sum. A window that only shrinks after reaching k can miss the answer.',
        code="""left = 0
total = 0
best = len(a) + 1
for right in range(len(a)):
    total += a[right]
    while total >= k:
        best = min(best, right - left + 1)
        total -= a[left]
        left += 1
if best > len(a):
    return -1
return best"""),
    'maximum': dict(
        name='Maximum subarray', tag='Dynamic programming',
        spec='Return the largest sum of a nonempty contiguous subarray. The array may contain only negative values. k is unused.',
        oracle=maximum, sample=([-8, -3, -6, -2, -5], 0),
        note='Starting best at zero allows the empty subarray. For an all-negative input, even the best nonempty sum is negative.',
        code="""best = 0
current = 0
for i in range(len(a)):
    current = max(a[i], current + a[i])
    best = max(best, current)
return best"""),
    'first': dict(
        name='First occurrence', tag='Binary search',
        spec='Return the first index of k in a sorted array, or −1 if missing. Duplicate values are allowed.',
        oracle=first, sample=([1, 2, 2, 2, 2, 7, 9], 2),
        note='An equal value at the midpoint may have earlier copies. Keep the hit as a candidate and search left.',
        code="""lo = 0
hi = len(a) - 1
while lo <= hi:
    mid = (lo + hi) // 2
    if a[mid] == k:
        return mid
    if a[mid] < k:
        lo = mid + 1
    else:
        hi = mid - 1
return -1""")
}
