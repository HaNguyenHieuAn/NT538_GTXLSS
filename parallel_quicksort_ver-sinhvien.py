"""
Bài tập quá trình 04 - Phiên bản đơn giản hóa dành cho sinh viên
Hiện thực thuật toán Parallel Quicksort theo đúng lý thuyết trong slide:
- Exclusive Prefix Sum (Scan chia để trị 2 pha: Up-sweep + Down-sweep) [L2]
- Parallel Filter / Packing [L3, L4]
- Parallel Quicksort (Fork-Join, chọn pivot ngẫu nhiên, race-free) [L4, L5]
"""

import random
import threading

# Ngưỡng kích thước đoạn: nhỏ hơn ngưỡng này thì chạy tuần tự để tránh tạo quá nhiều luồng
THRESHOLD = 1000


# ============================================================
# TẦNG 1: EXCLUSIVE PREFIX SUM (SCAN) SONG SONG (L2 - Slides 9-10)
# ============================================================

def build_tree(flag, tree, node, s, t):
    """Pha Up-sweep: Tính tổng từng đoạn [s, t] và lưu vào mảng cây Reduce."""
    if s == t:
        tree[node] = flag[s]
        return

    mid = (s + t) // 2
    if t - s >= THRESHOLD:
        t_left = threading.Thread(target=build_tree, args=(flag, tree, 2 * node, s, mid))
        t_left.start()
        build_tree(flag, tree, 2 * node + 1, mid + 1, t)
        t_left.join()
    else:
        build_tree(flag, tree, 2 * node, s, mid)
        build_tree(flag, tree, 2 * node + 1, mid + 1, t)

    tree[node] = tree[2 * node] + tree[2 * node + 1]


def scan_down(ps, tree, node, s, t, offset):
    """Pha Down-sweep: Truyền tổng tiền tố (offset) từ gốc xuống các lá."""
    if s == t:
        ps[s] = offset
        return

    mid = (s + t) // 2
    left_sum = tree[2 * node]

    if t - s >= THRESHOLD:
        t_left = threading.Thread(target=scan_down, args=(ps, tree, 2 * node, s, mid, offset))
        t_left.start()
        scan_down(ps, tree, 2 * node + 1, mid + 1, t, offset + left_sum)
        t_left.join()
    else:
        scan_down(ps, tree, 2 * node, s, mid, offset)
        scan_down(ps, tree, 2 * node + 1, mid + 1, t, offset + left_sum)


def exclusive_scan(flag):
    """Tính Exclusive Prefix Sum của mảng cờ 0/1, trả về (ps, total)."""
    n = len(flag)
    if n == 0:
        return [], 0

    tree = [0] * (4 * n)
    ps = [0] * n
    build_tree(flag, tree, 1, 0, n - 1)
    scan_down(ps, tree, 1, 0, n - 1, 0)
    total = tree[1]
    return ps, total


# ============================================================
# TẦNG 2: PARALLEL FILTER / PACKING (L3 - Slide 36, L4 - Slide 19)
# ============================================================

def pack_elements(A, flag, ps, B, s, t):
    """Ghi song song các phần tử có flag[i] == 1 vào vị trí đích B[ps[i]]."""
    if t - s >= THRESHOLD:
        mid = (s + t) // 2
        t_left = threading.Thread(target=pack_elements, args=(A, flag, ps, B, s, mid))
        t_left.start()
        pack_elements(A, flag, ps, B, mid + 1, t)
        t_left.join()
    else:
        for i in range(s, t + 1):
            if flag[i] == 1:
                B[ps[i]] = A[i]


def parallel_filter(A, flag):
    """Lọc song song các phần tử của A có flag[i] == 1 thành mảng mới B."""
    n = len(A)
    if n == 0:
        return []

    ps, total = exclusive_scan(flag)
    B = [0] * total
    pack_elements(A, flag, ps, B, 0, n - 1)
    return B


def mark_flags(A, pivot, flag_less, flag_eq, flag_greater, s, t):
    """Đánh dấu cờ song song cho 3 vùng: < pivot, == pivot, > pivot."""
    if t - s >= THRESHOLD:
        mid = (s + t) // 2
        t_left = threading.Thread(
            target=mark_flags,
            args=(A, pivot, flag_less, flag_eq, flag_greater, s, mid),
        )
        t_left.start()
        mark_flags(A, pivot, flag_less, flag_eq, flag_greater, mid + 1, t)
        t_left.join()
    else:
        for i in range(s, t + 1):
            if A[i] < pivot:
                flag_less[i] = 1
            elif A[i] == pivot:
                flag_eq[i] = 1
            else:
                flag_greater[i] = 1


# ============================================================
# TẦNG 3: PARALLEL QUICKSORT (L4 - Slides 15-22)
# ============================================================

def sequential_quicksort(A):
    """Quicksort tuần tự cơ bản dùng cho các mảng con có kích thước <= THRESHOLD."""
    if len(A) <= 1:
        return A

    pivot = A[random.randint(0, len(A) - 1)]
    left = []
    equal = []
    right = []

    for x in A:
        if x < pivot:
            left.append(x)
        elif x == pivot:
            equal.append(x)
        else:
            right.append(x)

    return sequential_quicksort(left) + equal + sequential_quicksort(right)


def sort_worker(arr, results, idx):
    """Hàm phụ để lưu kết quả trả về từ Thread vào mảng results."""
    results[idx] = parallel_quicksort(arr)


def parallel_quicksort(A):
    """Thuật toán Quick Sort song song theo mô hình Fork-Join."""
    n = len(A)
    if n <= 1:
        return A
    if n <= THRESHOLD:
        return sequential_quicksort(A)

    # Bước 1: Chọn chốt ngẫu nhiên đều
    pivot = A[random.randint(0, n - 1)]

    # Bước 2: Đánh dấu cờ song song
    flag_less = [0] * n
    flag_eq = [0] * n
    flag_greater = [0] * n
    mark_flags(A, pivot, flag_less, flag_eq, flag_greater, 0, n - 1)

    # Bước 3: Phân hoạch song song bằng Parallel Filter
    left = parallel_filter(A, flag_less)
    equal = parallel_filter(A, flag_eq)
    right = parallel_filter(A, flag_greater)

    # Bước 4: Đệ quy sắp xếp song song hai mảng con (Fork-Join)
    results = [None, None]
    t_left = threading.Thread(target=sort_worker, args=(left, results, 0))
    t_left.start()
    results[1] = parallel_quicksort(right)
    t_left.join()

    # Bước 5: Ghép kết quả
    return results[0] + equal + results[1]


# ============================================================
# CHƯƠNG TRÌNH CHÍNH
# ============================================================
if __name__ == "__main__":
    n = 10000
    A = [random.randint(0, 100000) for _ in range(n)]

    ketqua = parallel_quicksort(A)

    print(len(ketqua))
    print(ketqua[0])
    print(ketqua[-1])