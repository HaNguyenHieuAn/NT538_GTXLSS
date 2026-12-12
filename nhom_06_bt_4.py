"""
Bài tập quá trình 04 - Giải thuật xử lý song song
Hiện thực thuật toán Quick Sort song song (Parallel Quicksort) theo bài giảng L4
(sử dụng thuật toán Parallel Partition dựa trên Parallel Filter / Packing và
Exclusive Prefix Sum theo mô hình Fork-Join ở bài giảng L2, L3, đảm bảo không có
data race theo bài giảng L5) cho mảng 10000 phần tử ngẫu nhiên.

Ý tưởng thuật toán (theo bài giảng L4 - Slides 15-22):
1. Parallel Quicksort:
   - Chọn ngẫu nhiên đều một phần tử làm chốt (pivot).
   - Phân hoạch (partition) mảng song song bằng thuật toán Parallel Filter / Packing
     thành 3 vùng tách biệt: phần tử < pivot, phần tử == pivot, và phần tử > pivot.
   - Đệ quy sắp xếp song song (Fork-Join) hai mảng con bên trái (< pivot) và bên phải
     (> pivot); các phần tử == pivot đã nằm đúng vị trí cuối cùng.
2. Parallel Partition (tối ưu 1 lượt scan theo Slides 19-21):
   - Bước 1 (parallel_for): Tạo mảng đánh dấu flag_less (A[i] < pivot) và flag_eq (A[i] == pivot).
   - Bước 2 (Divide-and-Conquer Scan): Tính Exclusive Prefix Sum song song cho cả hai cờ
     trong một lượt (Up-sweep + Down-sweep). Vị trí của nhóm > pivot được suy trực tiếp
     không cần scan lần hai: scan_gt[k] = k - scan_less[k] - scan_eq[k]
     (tổng quát hóa công thức scan2[i] = i - scan1[i] trong bài giảng để xử lý cả phần tử trùng).
   - Bước 3 (parallel_for): Ghi song song các phần tử vào vị trí đích tách biệt (race-free).

Độ phức tạp (Work-Depth model):
- Parallel Partition: Work O(n),       Depth O(log n)
- Parallel Quicksort: Work O(n log n), Depth O(log^2 n) (kỳ vọng và w.h.p.)
"""

from __future__ import annotations

import os
import random
import threading
from typing import Callable


class ReducePairNode:
    """Lưu một nút trong cây Reduce cho cặp bộ đếm (less_total, eq_total) trên đoạn [s, t)."""

    __slots__ = ("less_total", "eq_total", "left", "right")

    def __init__(
        self,
        less_total: int,
        eq_total: int,
        left: ReducePairNode | None = None,
        right: ReducePairNode | None = None,
    ) -> None:
        self.less_total = less_total
        self.eq_total = eq_total
        self.left = left
        self.right = right


def parallel_for(start: int, end: int, body: Callable[[int], None], threshold: int) -> None:
    """
    Hiện thực vòng lặp parallel_for theo mô hình binary Fork-Join (Divide-and-Conquer):
    chia đôi đoạn [start, end), fork luồng xử lý nửa trái, luồng hiện tại xử lý nửa phải,
    sau đó join để đồng bộ.
    """
    if start >= end:
        return

    if end - start <= threshold:
        for idx in range(start, end):
            body(idx)
        return

    mid = (start + end) // 2
    t_left = threading.Thread(target=parallel_for, args=(start, mid, body, threshold))
    t_left.start()
    parallel_for(mid, end, body, threshold)
    t_left.join()


def _reduce_pair_tree(
    flag_less: list[int],
    flag_eq: list[int],
    s: int,
    t: int,
    threshold: int,
) -> ReducePairNode:
    """
    Bước Up-sweep của thuật toán Scan: tính tổng hai mảng cờ flag_less[s:t] và flag_eq[s:t]
    song song theo Divide-and-Conquer và lưu lại cây Reduce.
    """
    if t - s <= threshold:
        less_sum = 0
        eq_sum = 0
        for i in range(s, t):
            less_sum += flag_less[i]
            eq_sum += flag_eq[i]
        return ReducePairNode(less_sum, eq_sum)

    mid = (s + t) // 2
    left_holder: list[ReducePairNode | None] = [None]

    def compute_left() -> None:
        left_holder[0] = _reduce_pair_tree(flag_less, flag_eq, s, mid, threshold)

    # Fork: tạo luồng tính nửa trái, luồng hiện tại tính nửa phải
    t_left = threading.Thread(target=compute_left)
    t_left.start()
    right_node = _reduce_pair_tree(flag_less, flag_eq, mid, t, threshold)
    # Join: chờ luồng trái hoàn thành
    t_left.join()
    left_node = left_holder[0]

    assert left_node is not None
    return ReducePairNode(
        left_node.less_total + right_node.less_total,
        left_node.eq_total + right_node.eq_total,
        left_node,
        right_node,
    )


def _scan_exclusive_pair_r(
    scan_less: list[int],
    scan_eq: list[int],
    s: int,
    t: int,
    prefix_less: int,
    prefix_eq: int,
    node: ReducePairNode,
) -> None:
    """
    Bước Down-sweep của Exclusive Prefix Sum: truyền tổng tiền tố từ gốc xuống lá song song
    để biến đổi trực tiếp mảng cờ trên [s, t) thành Exclusive Prefix Sum.
    """
    if node.left is None:
        acc_less = prefix_less
        acc_eq = prefix_eq
        for i in range(s, t):
            v_less = scan_less[i]
            v_eq = scan_eq[i]
            scan_less[i] = acc_less
            scan_eq[i] = acc_eq
            acc_less += v_less
            acc_eq += v_eq
        return

    assert node.right is not None
    mid = (s + t) // 2
    left_less = node.left.less_total
    left_eq = node.left.eq_total

    # Fork: nửa trái giữ nguyên prefix, nửa phải cộng thêm tổng của nửa trái
    t_left = threading.Thread(
        target=_scan_exclusive_pair_r,
        args=(scan_less, scan_eq, s, mid, prefix_less, prefix_eq, node.left),
    )
    t_left.start()
    _scan_exclusive_pair_r(
        scan_less,
        scan_eq,
        mid,
        t,
        prefix_less + left_less,
        prefix_eq + left_eq,
        node.right,
    )
    # Join: chờ luồng trái hoàn thành
    t_left.join()


def parallel_partition(
    src: list[int],
    dst: list[int],
    scan_less: list[int],
    scan_eq: list[int],
    start: int,
    end: int,
    pivot: int,
    threshold: int,
) -> tuple[int, int]:
    """
    Phân hoạch song song đoạn src[start:end] theo pivot vào dst[start:end]
    bằng thuật toán Parallel Filter / Packing (bài giảng L4 - Slides 17-21).

    Sau khi kết thúc:
    - dst[start : mid_left]      chứa mọi phần tử < pivot
    - dst[mid_left : mid_right]  chứa mọi phần tử == pivot
    - dst[mid_right : end]       chứa mọi phần tử > pivot

    Trả về (mid_left, mid_right). Mỗi luồng ghi vào các chỉ số tách biệt nên race-free.
    """
    # Bước 1: Tạo mảng cờ đánh dấu song song bằng parallel_for
    def mark_flags(i: int) -> None:
        val = src[i]
        if val < pivot:
            scan_less[i] = 1
            scan_eq[i] = 0
        elif val == pivot:
            scan_less[i] = 0
            scan_eq[i] = 1
        else:
            scan_less[i] = 0
            scan_eq[i] = 0

    parallel_for(start, end, mark_flags, threshold)

    # Bước 2: Exclusive Prefix Sum song song (Up-sweep + Down-sweep)
    root = _reduce_pair_tree(scan_less, scan_eq, start, end, threshold)
    total_less = root.less_total
    total_eq = root.eq_total
    _scan_exclusive_pair_r(scan_less, scan_eq, start, end, 0, 0, root)

    mid_left = start + total_less
    mid_right = mid_left + total_eq

    # Bước 3: Gom (pack) các phần tử vào vị trí đích song song.
    # Vị trí của phần tử > pivot được suy trực tiếp từ 1 lượt scan:
    # scan_gt = (i - start) - scan_less[i] - scan_eq[i]
    def scatter(i: int) -> None:
        val = src[i]
        if val < pivot:
            dst[start + scan_less[i]] = val
        elif val == pivot:
            dst[mid_left + scan_eq[i]] = val
        else:
            scan_gt = (i - start) - scan_less[i] - scan_eq[i]
            dst[mid_right + scan_gt] = val

    parallel_for(start, end, scatter, threshold)
    return mid_left, mid_right


def _sequential_quicksort(arr: list[int], start: int, end: int) -> None:
    """
    Quicksort tuần tự phân hoạch 3 vùng (Dutch National Flag) với pivot ngẫu nhiên
    và tối ưu đệ quy đuôi trên đoạn arr[start:end].
    Dùng cho các đoạn con nhỏ hơn ngưỡng granularity để tránh chi phí tạo luồng.
    """
    lo = start
    hi = end
    while hi - lo > 1:
        pivot = arr[random.randint(lo, hi - 1)]
        lt = lo
        i = lo
        gt = hi

        while i < gt:
            val = arr[i]
            if val < pivot:
                arr[lt], arr[i] = arr[i], arr[lt]
                lt += 1
                i += 1
            elif val > pivot:
                gt -= 1
                arr[i], arr[gt] = arr[gt], arr[i]
            else:
                i += 1

        # Đệ quy trên nửa nhỏ hơn, lặp trên nửa lớn hơn để giới hạn chiều sâu ngăn xếp O(log n)
        if lt - lo < hi - gt:
            _sequential_quicksort(arr, lo, lt)
            lo = gt
        else:
            _sequential_quicksort(arr, gt, hi)
            hi = lt


def _parallel_quicksort_inplace(
    arr: list[int],
    buf: list[int],
    scan_less: list[int],
    scan_eq: list[int],
    start: int,
    end: int,
    sort_threshold: int,
    partition_threshold: int,
) -> None:
    """
    Sắp xếp song song đoạn arr[start:end] (kết quả đặt lại vào arr[start:end]),
    dùng buf[start:end] làm bộ đệm phụ.
    """
    n = end - start
    if n <= 1:
        return

    if n <= sort_threshold:
        _sequential_quicksort(arr, start, end)
        return

    # Chọn pivot ngẫu nhiên đều (L4 - Slide 13)
    pivot = arr[random.randint(start, end - 1)]

    # Phân hoạch song song arr[start:end] -> buf[start:end]
    mid_left, mid_right = parallel_partition(
        arr, buf, scan_less, scan_eq, start, end, pivot, partition_threshold
    )

    # Đặt các phần tử == pivot vào đúng vị trí cuối cùng trong arr
    if mid_right - mid_left > partition_threshold:
        def fill_pivot(i: int) -> None:
            arr[i] = pivot

        parallel_for(mid_left, mid_right, fill_pivot, partition_threshold)
    else:
        for i in range(mid_left, mid_right):
            arr[i] = pivot

    # Fork-Join: sắp xếp song song hai mảng con tách biệt từ buf vào arr
    t_left = threading.Thread(
        target=_parallel_quicksort_into,
        args=(
            buf,
            arr,
            scan_less,
            scan_eq,
            start,
            mid_left,
            sort_threshold,
            partition_threshold,
        ),
    )
    t_left.start()
    _parallel_quicksort_into(
        buf,
        arr,
        scan_less,
        scan_eq,
        mid_right,
        end,
        sort_threshold,
        partition_threshold,
    )
    t_left.join()


def _parallel_quicksort_into(
    src: list[int],
    dst: list[int],
    scan_less: list[int],
    scan_eq: list[int],
    start: int,
    end: int,
    sort_threshold: int,
    partition_threshold: int,
) -> None:
    """
    Sắp xếp song song đoạn src[start:end] và đặt kết quả đã sắp xếp vào dst[start:end].
    Kết hợp luân phiên với _parallel_quicksort_inplace để tránh sao chép lại toàn bộ mảng
    sau mỗi bước phân hoạch.
    """
    n = end - start
    if n <= 0:
        return
    if n == 1:
        dst[start] = src[start]
        return

    if n <= sort_threshold:
        dst[start:end] = src[start:end]
        _sequential_quicksort(dst, start, end)
        return

    # Chọn pivot ngẫu nhiên đều (L4 - Slide 13)
    pivot = src[random.randint(start, end - 1)]

    # Phân hoạch song song src[start:end] -> dst[start:end]
    # Lúc này các phần tử == pivot đã nằm sẵn trong dst[mid_left:mid_right]
    mid_left, mid_right = parallel_partition(
        src, dst, scan_less, scan_eq, start, end, pivot, partition_threshold
    )

    # Fork-Join: sắp xếp song song hai mảng con tách biệt tại chỗ trên dst (dùng src làm bộ đệm)
    t_left = threading.Thread(
        target=_parallel_quicksort_inplace,
        args=(
            dst,
            src,
            scan_less,
            scan_eq,
            start,
            mid_left,
            sort_threshold,
            partition_threshold,
        ),
    )
    t_left.start()
    _parallel_quicksort_inplace(
        dst,
        src,
        scan_less,
        scan_eq,
        mid_right,
        end,
        sort_threshold,
        partition_threshold,
    )
    t_left.join()


def parallel_quicksort(
    A: list[int],
    sort_threshold: int | None = None,
    partition_threshold: int | None = None,
) -> list[int]:
    """
    Sắp xếp mảng A tăng dần bằng thuật toán Quick Sort song song (Parallel Quicksort).
    Trả về một mảng mới đã được sắp xếp mà không làm thay đổi mảng đầu vào A.
    """
    n = len(A)
    if n <= 1:
        return list(A)

    # Ngưỡng granularity để tránh tạo quá nhiều luồng cho đoạn nhỏ
    num_workers = os.cpu_count() or 4
    if sort_threshold is None:
        sort_threshold = max(64, n // (num_workers * 2))
    if partition_threshold is None:
        partition_threshold = max(64, n // (num_workers * 2))

    # Cấp phát trước bộ đệm phụ và mảng scan (double buffering, race-free theo từng đoạn tách biệt)
    result = list(A)
    buf = [0] * n
    scan_less = [0] * n
    scan_eq = [0] * n

    _parallel_quicksort_inplace(
        result, buf, scan_less, scan_eq, 0, n, sort_threshold, partition_threshold
    )
    return result


if __name__ == "__main__":
    # Tạo mảng 10000 phần tử ngẫu nhiên
    n = 10000
    A = [random.randint(0, 100000) for _ in range(n)]

    # Hiện thực Quick Sort song song
    ketqua = parallel_quicksort(A)

    # In ra giá trị kích thước của mảng kết quả, phần tử đầu tiên, phần tử cuối cùng
    print(len(ketqua))
    print(ketqua[0])
    print(ketqua[-1])
