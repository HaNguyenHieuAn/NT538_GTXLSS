"""
Bài tập quá trình 02 - Giải thuật xử lý song song
Hiện thực thuật toán làm phẳng mảng 2 chiều (Flatten) song song
theo bài giảng L3 (kết hợp Exclusive Prefix Sum bằng Divide-and-Conquer
theo mô hình Fork-Join ở bài giảng L2) cho mảng 1000x1000 phần tử ngẫu nhiên.

Thuật toán Flatten(A, n) (L3 - Slide 23):
1. parallel_for (i = 0 to n): S[i] = |A[i]|
2. offset = scan_exclusive(S, n)
3. parallel_for (i = 0 to n):
       off = offset[i]
       parallel_for (j = 0 to S[i]):
           B[off + j] = A[i][j]

Độ phức tạp (Work-Depth model):
- Work:  O(N)
- Depth: O(log N)
với N là tổng số phần tử của mảng 2 chiều.
"""

from __future__ import annotations

import os
import random
import threading
from typing import Any, Callable


class ReduceNode:
    """Lưu một nút trong cây Reduce (tổng của đoạn [s, t) và 2 nút con)."""

    __slots__ = ("total", "left", "right")

    def __init__(self, total: int, left: ReduceNode | None = None, right: ReduceNode | None = None):
        self.total = total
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
    # Fork: tạo luồng cho nửa trái, luồng hiện tại chạy nửa phải
    t_left = threading.Thread(target=parallel_for, args=(start, mid, body, threshold))
    t_left.start()
    parallel_for(mid, end, body, threshold)
    # Join: chờ luồng trái hoàn thành
    t_left.join()


def reduce_tree(A: list[int], s: int, t: int, threshold: int) -> ReduceNode:
    """
    Bước Up-sweep của thuật toán Scan: tính tổng đoạn A[s:t] song song
    theo Divide-and-Conquer và lưu lại cây Reduce.
    """
    if s == t - 1:
        return ReduceNode(A[s])

    mid = (s + t) // 2

    if t - s > threshold:
        left_holder: list[ReduceNode | None] = [None]

        def compute_left() -> None:
            left_holder[0] = reduce_tree(A, s, mid, threshold)

        t_left = threading.Thread(target=compute_left)
        t_left.start()
        right_node = reduce_tree(A, mid, t, threshold)
        t_left.join()
        left_node = left_holder[0]
    else:
        left_node = reduce_tree(A, s, mid, threshold)
        right_node = reduce_tree(A, mid, t, threshold)

    assert left_node is not None
    return ReduceNode(left_node.total + right_node.total, left_node, right_node)


def scan_exclusive_r(
    offset: list[int],
    s: int,
    t: int,
    prefix: int,
    node: ReduceNode,
    threshold: int,
) -> None:
    """
    Bước Down-sweep của Exclusive Prefix Sum: truyền tổng tiền tố (prefix)
    từ gốc xuống lá song song để tính offset[i] = sum(S[0:i]).
    """
    if s == t - 1:
        offset[s] = prefix
        return

    mid = (s + t) // 2
    assert node.left is not None and node.right is not None
    left_sum = node.left.total

    if t - s > threshold:
        t_left = threading.Thread(
            target=scan_exclusive_r,
            args=(offset, s, mid, prefix, node.left, threshold),
        )
        t_left.start()
        scan_exclusive_r(offset, mid, t, prefix + left_sum, node.right, threshold)
        t_left.join()
    else:
        scan_exclusive_r(offset, s, mid, prefix, node.left, threshold)
        scan_exclusive_r(offset, mid, t, prefix + left_sum, node.right, threshold)


def scan_exclusive(S: list[int], threshold: int | None = None) -> tuple[list[int], int]:
    """
    Tính mảng Exclusive Prefix Sum song song cho mảng kích thước S.
    Trả về (offset, total_size) với offset[i] = sum(S[0:i]) và total_size = sum(S).
    """
    n = len(S)
    if n == 0:
        return [], 0

    if threshold is None:
        num_workers = os.cpu_count() or 4
        threshold = max(1, n // (num_workers * 2))

    offset = [0] * n
    root = reduce_tree(S, 0, n, threshold)
    scan_exclusive_r(offset, 0, n, 0, root, threshold)
    return offset, root.total


def flatten(
    A: list[list[Any]],
    row_threshold: int | None = None,
    col_threshold: int | None = None,
) -> list[Any]:
    """
    Làm phẳng mảng 2 chiều (hoặc mảng lồng nhau các mảng 1 chiều) A
    thành mảng 1 chiều B một cách song song theo thuật toán bài giảng L3.
    """
    n = len(A)
    if n == 0:
        return []

    num_workers = os.cpu_count() or 4
    if row_threshold is None:
        row_threshold = max(1, n // (num_workers * 2))

    # Bước 1: parallel_for (i = 0 to n) S[i] = |A[i]|
    S = [0] * n

    def compute_size(i: int) -> None:
        S[i] = len(A[i])

    parallel_for(0, n, compute_size, row_threshold)

    # Bước 2: offset = scan_exclusive(S, n)
    offset, total_size = scan_exclusive(S, row_threshold)
    if total_size == 0:
        return []

    # Chọn ngưỡng granularity cho vòng parallel_for bên trong để tránh tạo quá nhiều luồng
    if col_threshold is None:
        col_threshold = max(1, total_size // (num_workers * 2))

    # Bước 3: Ghi các phần tử vào mảng kết quả B song song (không xảy ra data race
    # vì mỗi cặp (i, j) ghi vào vị trí độc lập offset[i] + j)
    B: list[Any] = [None] * total_size

    def copy_row(i: int) -> None:
        off = offset[i]
        row = A[i]

        def copy_elem(j: int) -> None:
            B[off + j] = row[j]

        parallel_for(0, S[i], copy_elem, col_threshold)

    parallel_for(0, n, copy_row, row_threshold)
    return B


if __name__ == "__main__":
    # Tạo mảng 2 chiều 1000x1000 phần tử ngẫu nhiên
    rows, cols = 1000, 1000
    A = [[random.randint(0, 1000) for _ in range(cols)] for _ in range(rows)]

    # Hiện thực thuật toán làm phẳng mảng 2 chiều song song
    ketqua = flatten(A)

    # In ra giá trị kích thước của mảng kết quả
    print(len(ketqua))
