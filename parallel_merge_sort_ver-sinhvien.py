import random
import threading


# 1. Tìm kiếm nhị phân: trả về số phần tử nhỏ hơn target trong mảng B
def binary_search(B, target):
    lo = 0
    hi = len(B)
    while lo < hi:
        mid = (lo + hi) // 2
        if B[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


# 2. Trộn tuần tự 2 mảng đã sắp xếp A, B vào mảng C từ vị trí pos
def sequential_merge(A, B, C, pos):
    p1 = 0
    p2 = 0
    p3 = pos

    while p1 < len(A) and p2 < len(B):
        if A[p1] <= B[p2]:
            C[p3] = A[p1]
            p1 += 1
        else:
            C[p3] = B[p2]
            p2 += 1
        p3 += 1

    while p1 < len(A):
        C[p3] = A[p1]
        p1 += 1
        p3 += 1

    while p2 < len(B):
        C[p3] = B[p2]
        p2 += 1
        p3 += 1


# 3. Trộn song song 2 mảng đã sắp xếp A, B vào mảng C từ vị trí pos (Slide L4)
def parallel_merge(A, B, C, pos, depth):
    # Base case: một trong hai mảng rỗng
    if len(A) == 0:
        for i in range(len(B)):
            C[pos + i] = B[i]
        return
    if len(B) == 0:
        for i in range(len(A)):
            C[pos + i] = A[i]
        return

    # Hết độ sâu cho phép tạo luồng -> trộn tuần tự để tránh tạo quá nhiều luồng
    if depth <= 0:
        sequential_merge(A, B, C, pos)
        return

    # Bước 1: Chọn phần tử trung vị của mảng A
    m = len(A) // 2
    median = A[m]

    # Bước 2: Dùng tìm kiếm nhị phân tìm vị trí của median trong mảng B
    m2 = binary_search(B, median)

    # Bước 3: Đặt median vào đúng vị trí trong mảng kết quả C
    c_mid = pos + m + m2
    C[c_mid] = median

    # Bước 4: Đệ quy song song (Fork - Join) cho nửa trái và nửa phải
    t = threading.Thread(
        target=parallel_merge,
        args=(A[:m], B[:m2], C, pos, depth - 1)
    )
    t.start()                                              # Fork
    parallel_merge(A[m + 1:], B[m2:], C, c_mid + 1, depth - 1)
    t.join()                                               # Join


# 4. Sắp xếp trộn song song (Divide-and-Conquer + Fork-Join)
def parallel_mergesort(A, depth=3):
    n = len(A)
    # Base case: mảng 0 hoặc 1 phần tử đã tự sắp xếp
    if n <= 1:
        return A

    # Bước 1: Chia đôi mảng
    mid = n // 2
    left = A[:mid]
    right = A[mid:]

    # Bước 2: Sắp xếp hai nửa
    if depth > 0:
        left_res = [None]

        def run_left():
            left_res[0] = parallel_mergesort(left, depth - 1)

        t = threading.Thread(target=run_left)
        t.start()                                          # Fork
        right_sorted = parallel_mergesort(right, depth - 1)
        t.join()                                           # Join
        left_sorted = left_res[0]
    else:
        left_sorted = parallel_mergesort(left, 0)
        right_sorted = parallel_mergesort(right, 0)

    # Bước 3: Trộn hai nửa đã sắp xếp vào mảng kết quả C
    C = [0] * n
    parallel_merge(left_sorted, right_sorted, C, 0, depth)
    return C


if __name__ == "__main__":
    n = 10000
    A = [random.randint(0, 100000) for _ in range(n)]

    ketqua = parallel_mergesort(A, depth=3)

    print(len(ketqua))
    print(ketqua[0])
    print(ketqua[-1])