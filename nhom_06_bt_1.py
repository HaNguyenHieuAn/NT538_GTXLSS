"""
Bài tập quá trình 01 - Giải thuật xử lý song song
Hiện thực thuật toán tính cộng dồn (Prefix Sum / Scan) song song
theo phương pháp Divide-and-Conquer (mô hình Fork-Join, bài giảng L2)
cho mảng 1000 phần tử liên tiếp từ 1 tới 1000.

Độ phức tạp (Work-Depth model):
- Work:  O(n)
- Depth: O(log n)
"""

from __future__ import annotations

import os
import threading


class ReduceNode:
    """Lưu một nút trong cây Reduce (tổng của đoạn [s, t) và 2 nút con)."""

    __slots__ = ("total", "left", "right")

    def __init__(self, total: int, left=None, right=None):
        self.total = total
        self.left = left
        self.right = right


def reduce_tree(A: list[int], s: int, t: int, threshold: int) -> ReduceNode:
    """
    Bước 1 (Up-sweep): Tính tổng đoạn A[s:t] theo Divide-and-Conquer song song
    và lưu lại cây Reduce để dùng cho bước scan_r.
    """
    # Base case: đoạn chỉ còn 1 phần tử
    if s == t - 1:
        return ReduceNode(A[s])

    mid = (s + t) // 2

    if t - s > threshold:
        left_holder: list[ReduceNode | None] = [None]

        def compute_left():
            left_holder[0] = reduce_tree(A, s, mid, threshold)

        # Fork: tạo luồng tính nửa trái, luồng hiện tại tính nửa phải
        t_left = threading.Thread(target=compute_left)
        t_left.start()
        right_node = reduce_tree(A, mid, t, threshold)
        # Join: chờ luồng trái hoàn thành
        t_left.join()
        left_node = left_holder[0]
    else:
        left_node = reduce_tree(A, s, mid, threshold)
        right_node = reduce_tree(A, mid, t, threshold)

    assert left_node is not None
    return ReduceNode(left_node.total + right_node.total, left_node, right_node)


def scan_r(
    A: list[int],
    B: list[int],
    s: int,
    t: int,
    offset: int,
    node: ReduceNode,
    threshold: int,
) -> None:
    """
    Bước 2 (Down-sweep): Truyền offset từ gốc xuống lá song song để tính
    prefix sum cho từng phần tử B[s:t].
    Mỗi luồng ghi vào vùng chỉ số tách biệt nên không xảy ra data race.
    """
    # Base case: đoạn chỉ còn 1 phần tử
    if s == t - 1:
        B[s] = offset + A[s]
        return

    mid = (s + t) // 2
    assert node.left is not None and node.right is not None
    left_sum = node.left.total

    if t - s > threshold:
        # Fork: nửa trái dùng offset, nửa phải dùng offset + left_sum
        t_left = threading.Thread(
            target=scan_r,
            args=(A, B, s, mid, offset, node.left, threshold),
        )
        t_left.start()
        scan_r(A, B, mid, t, offset + left_sum, node.right, threshold)
        # Join: chờ luồng trái hoàn thành
        t_left.join()
    else:
        scan_r(A, B, s, mid, offset, node.left, threshold)
        scan_r(A, B, mid, t, offset + left_sum, node.right, threshold)


def scan(A: list[int], threshold: int | None = None) -> list[int]:
    """
    Tính mảng cộng dồn (inclusive prefix sum) song song cho mảng A.
    """
    n = len(A)
    if n == 0:
        return []

    # Ngưỡng base case (granularity) để tránh tạo quá nhiều luồng cho đoạn nhỏ
    if threshold is None:
        num_workers = os.cpu_count() or 4
        threshold = max(1, n // (num_workers * 2))

    B = [0] * n
    # Bước 1: Gọi reduce(A, n) và lưu lại cây reduce
    root = reduce_tree(A, 0, n, threshold)
    # Bước 2: Gọi scan_r(A, B, 0, n, 0)
    scan_r(A, B, 0, n, 0, root, threshold)
    return B


if __name__ == "__main__":
    # Mảng 1000 phần tử liên tiếp từ 1 tới 1000
    A = list(range(1, 1001))

    # Hiện thực prefix sum song song
    B = scan(A)

    # In ra giá trị của mảng prefix sum
    print(B)
