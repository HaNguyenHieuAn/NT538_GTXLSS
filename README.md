# NT538 - Giải thuật xử lý song song (UIT)

Repository lưu trữ tài liệu bài giảng và các bài tập quá trình môn **NT538 - Giải thuật xử lý song song** (Nhóm 06).

---

## Cấu trúc thư mục

| Thành phần | Mô tả |
| :--- | :--- |
| `Lecture1.pptx`, `L2.pptx` – `L5.pptx` | Slide bài giảng lý thuyết (Work-Depth, PRAM, Fork-Join, Divide-and-Conquer, Sorting, Deterministic Parallelism) |
| `nhom_06_bt_1.py` | **Bài tập 1:** Cộng dồn song song (*Parallel Prefix Sum / Scan*) |
| `nhom_06_bt_2.py` | **Bài tập 2:** Làm phẳng mảng 2 chiều song song (*Parallel Flatten*) |
| `nhom_06_bt_3.py` | **Bài tập 3:** Sắp xếp trộn song song (*Parallel Mergesort*) |
| `nhom_06_bt_4.py` | **Bài tập 4:** Sắp xếp nhanh song song (*Parallel Quicksort*) |

---

## Tổng quan các bài tập

Tất cả bài tập đều được hiện thực bằng Python (`threading`) theo mô hình **Binary Fork-Join**, đảm bảo **race-free** (các luồng ghi vào vùng nhớ tách biệt) và có ngưỡng **granularity (`threshold`)** để tránh chi phí tạo luồng quá nhỏ.

| Bài tập | File | Bài toán & Đầu vào | Thuật toán áp dụng | Độ phức tạp (Work / Depth) |
| :--- | :--- | :--- | :--- | :--- |
| **Bài 1** | [`nhom_06_bt_1.py`](./nhom_06_bt_1.py) | Tính Prefix Sum (inclusive) cho mảng `1..1000` | Divide-and-Conquer 2 pha: **Up-sweep** (`reduce_tree`) + **Down-sweep** (`scan_r`) | Work: $O(n)$<br>Depth: $O(\log n)$ |
| **Bài 2** | [`nhom_06_bt_2.py`](./nhom_06_bt_2.py) | Làm phẳng mảng 2D ngẫu nhiên kích thước `1000x1000` | `parallel_for` đếm kích thước hàng + `scan_exclusive` tính `offset` + `parallel_for` lồng nhau ghi kết quả | Work: $O(N)$<br>Depth: $O(\log N)$ |
| **Bài 3** | [`nhom_06_bt_3.py`](./nhom_06_bt_3.py) | Sắp xếp mảng `10000` phần tử ngẫu nhiên | **Parallel Mergesort** kết hợp **Parallel Merge** (chọn median + `binary_search`) và *double buffering* | Work: $O(n \log n)$<br>Depth: $O(\log^3 n)$ |
| **Bài 4** | [`nhom_06_bt_4.py`](./nhom_06_bt_4.py) | Sắp xếp mảng `10000` phần tử ngẫu nhiên | **Parallel Quicksort** dùng **Parallel Partition** (3-way: `<`, `==`, `>`) tối ưu 1 lượt Exclusive Scan (`scan_gt[k] = k - scan_less[k] - scan_eq[k]`) | Work: $O(n \log n)$<br>Depth: $O(\log^2 n)$ (kỳ vọng & w.h.p.) |

---

## Hướng dẫn chạy

Yêu cầu **Python 3.10+** (chỉ sử dụng thư viện chuẩn, không cần cài đặt gói ngoài).

```bash
# Bài 1: In ra mảng prefix sum của 1..1000
python nhom_06_bt_1.py

# Bài 2: In ra kích thước mảng sau khi flatten (1000000)
python nhom_06_bt_2.py

# Bài 3: In ra kích thước, phần tử đầu và cuối sau khi Merge Sort song song
python nhom_06_bt_3.py

# Bài 4: In ra kích thước, phần tử đầu và cuối sau khi Quick Sort song song
python nhom_06_bt_4.py
```
