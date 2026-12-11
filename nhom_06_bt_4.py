"""
Bài tập quá trình - Giải thuật xử lý song song
Hiện thực thuật toán Merge Sort song song theo phương pháp Divide-and-Conquer
và thuật toán Parallel Merge dùng tìm kiếm nhị phân (mô hình Fork-Join, bài giảng L4)
cho mảng 10000 phần tử ngẫu nhiên.

Độ phức tạp (Work-Depth model, bài giảng L4):
- Parallel Merge:      Work O(n),       Depth O(log^2 n)
- Parallel Merge Sort: Work O(n log n), Depth O(log^3 n)
"""

from __future__ import annotations

import os
import random
import threading


def binary_search(B: list[int], start: int, end: int, target: int) -> int:
    """
    Tìm kiếm nhị phân (lower_bound) vị trí chèn target trong mảng đã sắp xếp B[start:end].
    Trả về số lượng phần tử nhỏ hơn target trong đoạn B[start:end] (giá trị trong [0, end - start]).
    """
    lo = start
    hi = end
    while lo < hi:
        mid = (lo + hi) // 2
        if B[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo - start


def sequential_merge(
    A: list[int],
    a_start: int,
    a_end: int,
    B: list[int],
    b_start: int,
    b_end: int,
    C: list[int],
    c_start: int,
) -> None:
    """
    Trộn tuần tự hai đoạn đã sắp xếp A[a_start:a_end] và B[b_start:b_end]
    vào C[c_start : c_start + (a_end - a_start) + (b_end - b_start)] (bài giảng L4).
    """
    p1 = a_start
    p2 = b_start
    p3 = c_start

    while p1 < a_end and p2 < b_end:
        if A[p1] <= B[p2]:
            C[p3] = A[p1]
            p1 += 1
        else:
            C[p3] = B[p2]
            p2 += 1
        p3 += 1

    if p1 < a_end:
        rem = a_end - p1
        C[p3 : p3 + rem] = A[p1:a_end]
    elif p2 < b_end:
        rem = b_end - p2
        C[p3 : p3 + rem] = B[p2:b_end]


def parallel_merge(
    A: list[int],
    a_start: int,
    a_end: int,
    B: list[int],
    b_start: int,
    b_end: int,
    C: list[int],
    c_start: int,
    threshold: int,
) -> None:
    """
    Trộn song song hai mảng đã sắp xếp A[a_start:a_end] và B[b_start:b_end]
    vào mảng đích C bắt đầu từ c_start (bài giảng L4):
    1. Chọn phần tử trung vị x = A'[m] của mảng lớn hơn.
    2. Dùng tìm kiếm nhị phân để tìm vị trí m2 của x trong mảng còn lại B'.
    3. Đặt x vào đúng vị trí C[c_start + m + m2].
    4. Đệ quy song song (Fork-Join) để trộn 2 nửa trái và 2 nửa phải vào 2 vùng tách biệt của C.
    """
    n1 = a_end - a_start
    n2 = b_end - b_start

    # Đảm bảo luôn chia đôi mảng có kích thước lớn hơn
    if n1 < n2:
        A, a_start, a_end, B, b_start, b_end = B, b_start, b_end, A, a_start, a_end
        n1, n2 = n2, n1

    # Base case: một trong hai mảng con rỗng
    if n1 == 0:
        return
    if n2 == 0:
        C[c_start : c_start + n1] = A[a_start:a_end]
        return

    # Granularity: trộn tuần tự khi kích thước đủ nhỏ để giảm chi phí tạo luồng
    if n1 + n2 <= threshold:
        sequential_merge(A, a_start, a_end, B, b_start, b_end, C, c_start)
        return

    # Chọn trung vị của A' và tìm kiếm nhị phân trong B'
    m = n1 // 2
    x = A[a_start + m]
    m2 = binary_search(B, b_start, b_end, x)

    # Đặt x vào đúng vị trí trong mảng kết quả C
    c_mid = c_start + m + m2
    C[c_mid] = x

    # Fork: tạo luồng trộn nửa trái, luồng hiện tại trộn nửa phải
    # Hai nhánh ghi vào hai vùng chỉ số hoàn toàn tách biệt của C nên không có data race
    t_left = threading.Thread(
        target=parallel_merge,
        args=(A, a_start, a_start + m, B, b_start, b_start + m2, C, c_start, threshold),
    )
    t_left.start()
    parallel_merge(
        A, a_start + m + 1, a_end, B, b_start + m2, b_end, C, c_mid + 1, threshold
    )
    # Join: chờ luồng trộn nửa trái hoàn thành
    t_left.join()


def _mergesort_recursive(
    src: list[int],
    dst: list[int],
    s: int,
    t: int,
    sort_threshold: int,
    merge_threshold: int,
) -> None:
    """
    Sắp xếp đoạn [s, t) từ src vào dst theo Divide-and-Conquer song song.
    Tiền điều kiện: src[s:t] == dst[s:t] chứa cùng dữ liệu ban đầu.
    Hậu điều kiện: dst[s:t] chứa các phần tử của đoạn [s, t) đã sắp xếp tăng dần.
    """
    n = t - s
    if n <= 1:
        return

    mid = (s + t) // 2

    # Bước 1 & 2: Chia đôi mảng và sắp xếp hai nửa đệ quy (song song bằng Fork-Join)
    # Hoán đổi vai trò (dst, src) để kết quả sắp xếp hai nửa nằm trong src[s:mid] và src[mid:t]
    if n > sort_threshold:
        t_left = threading.Thread(
            target=_mergesort_recursive,
            args=(dst, src, s, mid, sort_threshold, merge_threshold),
        )
        t_left.start()
        _mergesort_recursive(dst, src, mid, t, sort_threshold, merge_threshold)
        t_left.join()
    else:
        _mergesort_recursive(dst, src, s, mid, sort_threshold, merge_threshold)
        _mergesort_recursive(dst, src, mid, t, sort_threshold, merge_threshold)

    # Bước 3: Trộn song song hai nửa đã sắp xếp src[s:mid] và src[mid:t] vào dst[s:t]
    parallel_merge(src, s, mid, src, mid, t, dst, s, merge_threshold)


def parallel_mergesort(
    A: list[int],
    sort_threshold: int | None = None,
    merge_threshold: int | None = None,
) -> list[int]:
    """
    Sắp xếp tăng dần mảng A bằng thuật toán Merge Sort song song (Fork-Join + Parallel Merge).
    Trả về mảng mới đã sắp xếp, không làm thay đổi mảng đầu vào A.
    """
    n = len(A)
    if n <= 1:
        return list(A)

    num_workers = os.cpu_count() or 4
    if sort_threshold is None:
        sort_threshold = max(64, n // (num_workers * 2))
    if merge_threshold is None:
        merge_threshold = max(64, n // (num_workers * 2))

    # Hai bộ đệm ping-pong giúp tránh cấp phát mảng phụ ở mỗi mức đệ quy
    buf = list(A)
    result = list(A)
    _mergesort_recursive(buf, result, 0, n, sort_threshold, merge_threshold)
    return result


if __name__ == "__main__":
    # Tạo mảng 10000 phần tử ngẫu nhiên
    A = [random.randint(0, 100000) for _ in range(10000)]

    # Hiện thực Merge Sort song song
    ketqua = parallel_mergesort(A)

    # In ra kích thước mảng kết quả, phần tử đầu tiên và phần tử cuối cùng
    print(len(ketqua))
    print(ketqua[0])
    print(ketqua[-1])
