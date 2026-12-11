"""
Bài tập quá trình 03 - Giải thuật xử lý song song
Hiện thực thuật toán Merge Sort song song (với thuật toán Parallel Merge sử dụng
tìm kiếm nhị phân theo mô hình Fork-Join, bài giảng L4) cho mảng 10000 phần tử
ngẫu nhiên.

Ý tưởng thuật toán (theo bài giảng L4):
1. Parallel Mergesort:
   - Chia đôi mảng thành hai nửa đều nhau.
   - Sắp xếp đệ quy hai nửa song song (Fork-Join).
   - Trộn hai nửa đã sắp xếp lại với nhau bằng thuật toán Parallel Merge.
2. Parallel Merge:
   - Chọn phần tử trung vị (median) của mảng lớn hơn.
   - Dùng tìm kiếm nhị phân (binary search) để xác định vị trí của median trong mảng còn lại.
   - Đặt median vào đúng vị trí cuối cùng trong mảng kết quả.
   - Đệ quy song song để trộn hai mảng con bên trái và hai mảng con bên phải vào hai vùng
     tách biệt của mảng kết quả (race-free).

Độ phức tạp (Work-Depth model):
- Parallel Merge:     Work O(n),       Depth O(log^2 n)
- Parallel Mergesort: Work O(n log n), Depth O(log^3 n)
"""

from __future__ import annotations

import os
import random
import threading


def binary_search(arr: list[int], start: int, end: int, target: int) -> int:
    """
    Tìm kiếm nhị phân vị trí chèn (lower_bound) của target trong đoạn arr[start:end].
    Trả về độ lệch m2 (0 <= m2 <= end - start) sao cho:
    - Mọi phần tử trong arr[start : start + m2] đều < target
    - Mọi phần tử trong arr[start + m2 : end] đều >= target
    """
    lo = start
    hi = end
    while lo < hi:
        mid = (lo + hi) // 2
        if arr[mid] < target:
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
    vào C[c_start : c_start + (a_end - a_start) + (b_end - b_start)].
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

    while p1 < a_end:
        C[p3] = A[p1]
        p1 += 1
        p3 += 1

    while p2 < b_end:
        C[p3] = B[p2]
        p2 += 1
        p3 += 1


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
    Trộn song song hai đoạn đã sắp xếp A[a_start:a_end] và B[b_start:b_end]
    vào mảng đích C bắt đầu tại c_start (theo thuật toán Parallel Merge, bài giảng L4).
    Mỗi luồng ghi vào vùng chỉ số tách biệt trong C nên không xảy ra data race.
    """
    n1 = a_end - a_start
    n2 = b_end - b_start

    # Đảm bảo n1 >= n2 để luôn chia đôi mảng lớn hơn
    if n1 < n2:
        A, a_start, a_end, B, b_start, b_end = B, b_start, b_end, A, a_start, a_end
        n1, n2 = n2, n1

    # Base case: một trong hai đoạn con rỗng
    if n1 == 0:
        return
    if n2 == 0:
        C[c_start : c_start + n1] = A[a_start:a_end]
        return

    # Ngưỡng granularity: dùng trộn tuần tự khi tổng kích thước đủ nhỏ
    if n1 + n2 <= threshold:
        sequential_merge(A, a_start, a_end, B, b_start, b_end, C, c_start)
        return

    # Tìm phần tử trung vị của A và tìm kiếm nhị phân vị trí trong B
    m = n1 // 2
    median = A[a_start + m]
    m2 = binary_search(B, b_start, b_end, median)

    # Đặt phần tử trung vị vào đúng vị trí trong mảng kết quả C
    c_mid = c_start + m + m2
    C[c_mid] = median

    # Fork-Join: trộn song song hai nửa trái và hai nửa phải
    t_left = threading.Thread(
        target=parallel_merge,
        args=(A, a_start, a_start + m, B, b_start, b_start + m2, C, c_start, threshold),
    )
    t_left.start()
    parallel_merge(
        A, a_start + m + 1, a_end, B, b_start + m2, b_end, C, c_mid + 1, threshold
    )
    t_left.join()


def _sequential_mergesort_into(
    src: list[int], dst: list[int], start: int, end: int
) -> None:
    """
    Merge sort tuần tự dùng 2 bộ đệm src và dst (cùng chứa dữ liệu ban đầu trên [start, end)).
    Sau khi kết thúc, kết quả đã sắp xếp nằm trong dst[start:end].
    """
    if end - start <= 1:
        return

    mid = (start + end) // 2
    _sequential_mergesort_into(dst, src, start, mid)
    _sequential_mergesort_into(dst, src, mid, end)
    sequential_merge(src, start, mid, src, mid, end, dst, start)


def _parallel_mergesort_into(
    src: list[int],
    dst: list[int],
    start: int,
    end: int,
    sort_threshold: int,
    merge_threshold: int,
) -> None:
    """
    Merge sort song song (Divide-and-Conquer + Fork-Join).
    Giả thiết ban đầu: src[start:end] và dst[start:end] chứa cùng dữ liệu gốc.
    Sau khi kết thúc, kết quả đã sắp xếp nằm trong dst[start:end].
    """
    n = end - start
    if n <= 1:
        return

    if n <= sort_threshold:
        _sequential_mergesort_into(src, dst, start, end)
        return

    mid = (start + end) // 2

    # Fork: tạo luồng sắp xếp nửa trái vào src[start:mid],
    # luồng hiện tại sắp xếp nửa phải vào src[mid:end]
    t_left = threading.Thread(
        target=_parallel_mergesort_into,
        args=(dst, src, start, mid, sort_threshold, merge_threshold),
    )
    t_left.start()
    _parallel_mergesort_into(dst, src, mid, end, sort_threshold, merge_threshold)
    # Join: chờ luồng trái hoàn thành
    t_left.join()

    # Trộn song song src[start:mid] và src[mid:end] vào dst[start:end]
    parallel_merge(src, start, mid, src, mid, end, dst, start, merge_threshold)


def parallel_mergesort(
    A: list[int],
    sort_threshold: int | None = None,
    merge_threshold: int | None = None,
) -> list[int]:
    """
    Sắp xếp mảng A tăng dần bằng thuật toán Merge Sort song song.
    Trả về một mảng mới đã được sắp xếp mà không làm thay đổi mảng đầu vào A.
    """
    n = len(A)
    if n <= 1:
        return list(A)

    # Ngưỡng granularity để tránh tạo quá nhiều luồng cho đoạn nhỏ
    num_workers = os.cpu_count() or 4
    if sort_threshold is None:
        sort_threshold = max(64, n // (num_workers * 2))
    if merge_threshold is None:
        merge_threshold = max(64, n // (num_workers * 2))

    # Hai bộ đệm có kích thước n (double buffering) để tránh cấp phát mảng con lặp lại
    src = list(A)
    dst = list(A)
    _parallel_mergesort_into(src, dst, 0, n, sort_threshold, merge_threshold)
    return dst


if __name__ == "__main__":
    # Tạo mảng 10000 phần tử ngẫu nhiên
    n = 10000
    A = [random.randint(0, 100000) for _ in range(n)]

    # Thực hiện Merge Sort song song
    ketqua = parallel_mergesort(A)

    # In ra giá trị kích thước của mảng kết quả, phần tử đầu tiên, phần tử cuối cùng
    print(len(ketqua))
    print(ketqua[0])
    print(ketqua[-1])
