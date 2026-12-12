# Phân Tích, Đối Chiếu Lý Thuyết & Đơn Giản Hóa Thuật Toán Cộng Dồn Song Song (Parallel Prefix Sum / Scan)

## 1. Tổng quan bài toán và mục tiêu của code

### Đề bài (Bài tập quá trình 01)

* **Yêu cầu:** Hiện thực lại thuật toán tính cộng dồn (**Prefix Sum** hay còn gọi là **Scan**) đã học một cách song song (theo cách đã học trên lớp) cho mảng gồm $1000$ phần tử liên tiếp (từ $1$ tới $1000$).
* **Đầu ra cần hiển thị:** In ra giá trị của mảng prefix sum (ví dụ: `print(B)`).

### Định nghĩa toán học của bài toán

* **Đầu vào (Input):** Mảng số nguyên $A$ gồm $n = 1000$ phần tử liên tiếp:
  $$A = [1, 2, 3, \dots, 1000]$$
* **Đầu ra (Output):** Mảng cộng dồn (**Inclusive Prefix Sum**) $B$ cùng độ dài $n = 1000$, trong đó mỗi phần tử $B[i]$ bằng tổng tất cả các phần tử từ đầu mảng đến vị trí $i$:
  $$B[i] = A[0] + A[1] + \dots + A[i] = \sum_{k=0}^{i} A[k]$$
* **Ví dụ minh họa ($n = 8$, Slide `L2.pptx`):**
  * $A = [1, 2, 3, 4, 5, 6, 7, 8]$
  * $B = [1, 3, 6, 10, 15, 21, 28, 36]$
* **Kết quả mong đợi với $n = 1000$:** $B = [1, 3, 6, 10, \dots, 500500]$, vì phần tử cuối cùng là tổng cấp số cộng $\frac{1000 \times 1001}{2} = 500500$.

### Mục tiêu của đoạn code gốc (`nhom_06_bt_1.py`)

* Tạo mảng $A$ chứa $1000$ số nguyên liên tiếp từ $1$ đến $1000$.
* Cài đặt thuật toán **Prefix Sum** song song theo phương pháp **Chia để trị (Divide-and-Conquer)** kết hợp mô hình **Fork-Join** (bài giảng **L2**).
* Đảm bảo đạt độ phức tạp lý thuyết tối ưu $W = O(n)$, $D = O(\log n)$, không xảy ra lỗi tranh chấp dữ liệu (**Data Race**), rồi in mảng kết quả $B$ ra màn hình.

## 2. Kiến thức lý thuyết trong slide được áp dụng

Đoạn code `nhom_06_bt_1.py` tổng hợp kiến thức từ **3 bài giảng**: `Lecture1.pptx`, `L2.pptx` và `L5.pptx`.

### Bảng đối chiếu trực tiếp: Lý thuyết trong slide $\leftrightarrow$ Code gốc

| Bài giảng & Slide | Kiến thức lý thuyết | Đoạn code tương ứng trong `nhom_06_bt_1.py` |
| :--- | :--- | :--- |
| **Lecture 1 — Slide 22–29** | **Mô hình chi phí Work-Depth:** Tổng khối lượng công việc $W$ (Work), chuỗi phụ thuộc dài nhất $D$ (Depth/Span); thời gian chạy trên $p$ bộ xử lý là $O\left(\frac{W}{p} + D\right)$. Yêu cầu đạt tính hiệu quả công việc (*work-efficiency*: $W = O(n)$) và độ sâu đa logarit ($D = O(\log n)$). | Phần docstring đầu file và kiến trúc 2 pha đệ quy chia đôi mảng giúp đạt $W = O(n)$ và $D = O(\log n)$. |
| **L2 — Slide 8** | **Thuật toán Reduce chia để trị:** Chia mảng thành 2 nửa, tính tổng song song nửa trái $L$ và nửa phải $R$, sau đó trả về $L + R$. | Lớp `ReduceNode` và hàm `reduce_tree(A, s, t, threshold)` tính tổng các đoạn con và lưu lại thành cây nhị phân. |
| **L2 — Slide 9, 10** | **Prefix Sum bằng Chia để trị (Divide-and-Conquer):** Gồm 2 bước: (1) Gọi `reduce(A, n)` và **lưu lại cây Reduce**; (2) Gọi `scan_r(A, B, s, t, offset)` với quy ước nửa khoảng $[s, t)$, điều kiện dừng `s == t - 1`, nửa trái nhận `offset`, nửa phải nhận `offset + leftSum`, tại lá gán `B[s] = offset + A[s]`. | Hàm `scan(A, threshold)` gọi tuần tự `reduce_tree(...)` rồi `scan_r(...)`; trong `scan_r` dùng `left_sum = node.left.total`, truyền `offset` sang trái và `offset + left_sum` sang phải. |
| **L2 — Slide 23–28, 38** | **Mô hình Fork-Join & Binary Forking:** Một luồng tách (Fork) tạo luồng mới chạy nhánh trái, luồng hiện tại chạy nhánh phải, sau đó đồng bộ (Join) chờ nhánh trái xong mới tiếp tục (tương đương `cilk_spawn` và `cilk_sync`). | Các câu lệnh `t_left = threading.Thread(...)`, `t_left.start()`, gọi đệ quy nửa phải trên luồng chính và `t_left.join()`. |
| **L5 — Slide 8–14** | **Tránh Determinacy Race (Data Race):** Các tác vụ chạy song song không được cùng truy cập vào một ô nhớ khi có ít nhất một tác vụ ghi dữ liệu. | Mảng `A` chỉ được đọc; trong `scan_r`, nửa trái chỉ ghi vào $B[s \dots \text{mid}-1]$ và nửa phải chỉ ghi vào $B[\text{mid} \dots t-1]$ (tách biệt hoàn toàn). |

### Code đang vận dụng phương pháp gì? Tại sao Agent chọn cách này thay vì cách khác?

Trong bài giảng **L2**, giảng viên trình bày **2 phương pháp** cài đặt Prefix Sum song song đạt $O(n)$ Work và $O(\log n)$ Depth:

1. **Cách 1 (Slide 9–10) — Chia để trị (Divide-and-Conquer):** Xây dựng cây Reduce lưu tổng từng đoạn con, sau đó đẩy `offset` từ gốc xuống các lá.
2. **Cách 2 (Slide 12–13, 26) — Thu nhỏ kích thước bài toán (Reduce to smaller sizes):** Cộng từng cặp phần tử kề nhau $B[i] = In[2i] + In[2i+1]$ để giảm nửa kích thước mảng, gọi đệ quy rồi khôi phục lại mảng ban đầu.

**Lý do AI Agent chọn Cách 1 (Chia để trị):**

* **Tự nhiên với mọi kích thước $n$ (kể cả số lẻ):** Đề bài cho $n = 1000$. Khi chia đôi liên tiếp ($1000 \rightarrow 500 \rightarrow 250 \rightarrow 125$), ta gặp số lẻ $125$. Cách 1 dùng đoạn nửa khoảng $[s, t)$ tách thành $[s, \text{mid})$ và $[\text{mid}, t)$ nên xử lý chính xác mọi kích thước $n$ mà không cần đệm mảng hay viết rẽ nhánh phức tạp ở cuối mảng.
* **Khớp sát mã giả Slide L2 trang 9:** Slide đã cho sẵn bộ hàm `scan(A, B)` và `scan_r(A, B, s, t, offset)` với `s = t - 1` và `mid = (s + t) / 2`.
* **Phù hợp trực tiếp với Binary Fork-Join:** Mỗi lời gọi đệ quy tách đúng 2 nhánh trái – phải, khớp hoàn toàn với giả định *binary forking* ở **L2 — Slide 28**.

### Đánh giá mức độ bám sát slide & Kiến thức ngoài slide

* **Mức độ bám sát:** Rất sát về mặt **bản chất thuật toán** và cấu trúc 2 pha ở Slide **L2 — trang 9**.
* **Những kiến thức NGOÀI slide được Agent đưa vào:**
  1. **Kiểm soát độ mịn (Granularity control / `threshold`)** và `os.cpu_count()`: Slide lý thuyết tách luồng đến tận khi còn $1$ phần tử. Trên thực tế trong Python, tạo quá nhiều luồng cho các đoạn nhỏ sẽ gây tốn kém chi phí quản lý luồng (*overhead*), nên Agent thêm biến `threshold` để ngừng tách luồng khi đoạn đủ nhỏ.
  2. **Cú pháp Python nâng cao:** `from __future__ import annotations`, chú thích kiểu dữ liệu (*Type Hints*) như `list[ReduceNode | None]`, `int | None`, `-> None`, tối ưu bộ nhớ bằng `__slots__`, câu lệnh `assert`, hàm lồng nhau `compute_left()` và mẹo `left_holder = [None]` để lấy giá trị trả về từ `threading.Thread`.

> **Lưu ý thực tế về Python (GIL):** Trong trình thông dịch Python chuẩn (CPython), khóa **GIL (Global Interpreter Lock)** chỉ cho phép $1$ luồng thực thi mã bytecode Python tại một thời điểm, nên `threading` không tăng tốc CPU thuần như Cilk/C++ trong slide. Tuy nhiên, vì mô hình lý thuyết của môn học là **bộ nhớ dùng chung (Shared Memory)**, việc dùng `threading` giúp các luồng đọc/ghi trực tiếp trên cùng mảng `A`, `B` và cây `ReduceNode`, mô phỏng đúng kiến trúc Fork-Join trong bài giảng.

## 3. Phân tích ý tưởng và tư duy xây dựng thuật toán

### Bài toán cần giải quyết và hạn chế của cách làm tuần tự

Nếu lập trình tuần tự, ta viết rất ngắn gọn:

```python
B[0] = A[0]
for i in range(1, n):
    B[i] = B[i - 1] + A[i]
```

Cách này có Work tối ưu $W = O(n)$, nhưng **không thể chạy song song** vì để tính $B[i]$ bắt buộc phải chờ tính xong $B[i - 1]$. Chuỗi phụ thuộc kéo dài xuyên suốt $n$ bước nên Depth là $D = O(n)$ — dù có $1000$ bộ xử lý thì vẫn phải chạy nối tiếp từng phép cộng một.

### Tư duy Chia để trị (Divide-and-Conquer)

Để phá vỡ chuỗi phụ thuộc dây chuyền, ta đặt câu hỏi: *Nếu cắt đôi mảng $A$ thành **nửa trái** và **nửa phải**, rồi giao cho 2 bộ xử lý tự tính cộng dồn riêng trên nửa của mình cùng lúc thì điều gì xảy ra?*

Xét ví dụ $A = [1, 2, 3, 4 \mid 5, 6, 7, 8]$:

1. **Nửa trái** $[1, 2, 3, 4]$ tự tính cộng dồn ra $[1, 3, 6, 10]$. Kết quả này **đã đúng hoàn toàn** vì không có phần tử nào đứng trước nó (lượng bù $\text{offset} = 0$).
2. **Nửa phải** $[5, 6, 7, 8]$ tự tính cộng dồn cục bộ ra $[5, 11, 18, 26]$. So với đáp án đúng là $[15, 21, 28, 36]$, mọi phần tử ở nửa phải đều đang **thiếu đúng $10$ đơn vị** — và $10$ chính là **tổng toàn bộ các phần tử của nửa trái** ($1 + 2 + 3 + 4 = 10$).

Khái quát hóa tư duy này cho mọi đoạn con $[s, t)$ bất kỳ:

* Mỗi đoạn $[s, t)$ chỉ cần biết đúng một thông tin từ bên ngoài là **`offset`**: *tổng tất cả các phần tử nằm phía bên trái đoạn $[s, t)$*.
* Khi chia đôi $[s, t)$ tại `mid`:
  * Nửa trái $[s, \text{mid})$ có tập các phần tử đứng trước giống hệt đoạn cha $\Rightarrow$ truyền xuống **`offset`**.
  * Nửa phải $[\text{mid}, t)$ có thêm toàn bộ nửa trái đứng trước nó $\Rightarrow$ truyền xuống **`offset + leftSum`**.
* Khi đoạn chỉ còn duy nhất $1$ phần tử ($s = t - 1$), kết quả tại đó là:
  $$B[s] = \text{offset} + A[s]$$

### Tại sao bắt buộc phải có 2 pha (Up-sweep và Down-sweep)?

1. **Pha 1 — Đi từ dưới lên (Reduce / Up-sweep):** Tính tổng của tất cả các đoạn con và **lưu lại thành một cây nhị phân** (cây Reduce).
   * *Nếu bỏ qua bước lưu cây này thì sao?* Sang Pha 2, mỗi lần tách đôi mảng ta lại phải tính lại `leftSum` từ đầu. Khi đó mỗi tầng đệ quy tốn $O(n)$ phép cộng, qua $\log_2 n$ tầng thì tổng Work bị đội lên thành $O(n \log n)$ — mất tính *work-efficiency* (Slide **L2 — trang 3 & 7**).
2. **Pha 2 — Đi từ trên xuống (Scan / Down-sweep):** Đẩy `offset` từ gốc (khởi đầu bằng $0$) xuống từng lá dựa vào `leftSum` đã lưu sẵn ở nút con trái của cây Reduce.
   * *Nếu bỏ qua bước cộng `leftSum` cho nhánh phải thì sao?* Mọi nhánh đều nhận `offset = 0`, dẫn đến $B[s] = 0 + A[s] = A[s]$ (chưa hề cộng dồn).

### Mối liên hệ Đầu vào $\rightarrow$ Xử lý $\rightarrow$ Đầu ra

$$\text{Đầu vào } A \xrightarrow[\text{song song}]{\text{Pha 1: Reduce Tree (Up-sweep)}} \text{Cây tổng các đoạn con} \xrightarrow[\text{song song}]{\text{Pha 2: Truyền offset (Down-sweep)}} \text{Đầu ra } B$$

## 4. Mã giả (Pseudocode) và giải thích mã giả

Mã giả dưới đây diễn đạt bản chất thuật toán theo quy ước nửa khoảng $[s, t)$ (gồm chỉ số $s$, không gồm chỉ số $t$), độc lập với cú pháp Python:

```text
CẤU TRÚC NutCay:
    tong       // Tổng các phần tử trong đoạn [s, t)
    con_trai   // Nút quản lý nửa trái [s, mid)
    con_phai   // Nút quản lý nửa phải [mid, t)

// PHA 1 (Up-sweep): Xây dựng cây tổng từ dưới lên
HÀM TaoCayTong(A, s, t):
    NẾU s == t - 1 THÌ                    // Đoạn chỉ còn 1 phần tử
        TRẢ VỀ NutCay(tong = A[s], con_trai = Rỗng, con_phai = Rỗng)

    mid <- phần nguyên của (s + t) / 2

    CHẠY SONG SONG (Fork):
        nhánh 1: trai <- TaoCayTong(A, s, mid)
        nhánh 2: phai <- TaoCayTong(A, mid, t)
    CHỜ CẢ HAI NHÁNH XONG (Join)

    TRẢ VỀ NutCay(tong = trai.tong + phai.tong, con_trai = trai, con_phai = phai)

// PHA 2 (Down-sweep): Truyền offset từ trên xuống lá
HÀM TinhCongDon(A, B, s, t, offset, nut):
    NẾU s == t - 1 THÌ                    // Đã xuống đến phần tử đơn lẻ (nút lá)
        B[s] <- offset + A[s]
        KẾT THÚC HÀM

    mid <- phần nguyên của (s + t) / 2
    tong_trai <- nut.con_trai.tong        // Tra cứu tổng nửa trái đã lưu ở Pha 1

    CHẠY SONG SONG (Fork):
        nhánh 1: TinhCongDon(A, B, s, mid, offset, nut.con_trai)
        nhánh 2: TinhCongDon(A, B, mid, t, offset + tong_trai, nut.con_phai)
    CHỜ CẢ HAI NHÁNH XONG (Join)

// HÀM CHÍNH
HÀM PrefixSumSongSong(A, n):
    NẾU n == 0 THÌ TRẢ VỀ mảng rỗng
    Khởi tạo mảng B gồm n phần tử bằng 0
    goc <- TaoCayTong(A, 0, n)            // Bước 1: Tạo cây Reduce
    TinhCongDon(A, B, 0, n, 0, goc)       // Bước 2: Đẩy offset = 0 từ gốc xuống
    TRẢ VỀ B
```

### Giải thích ý nghĩa từng bước trong mã giả

* **Quy ước đoạn `[s, t)`:** $s$ là chỉ số bắt đầu, $t$ là chỉ số sau phần tử cuối cùng; số phần tử của đoạn là $t - s$. Ví dụ mảng $4$ phần tử (chỉ số $0, 1, 2, 3$) ứng với đoạn $[0, 4)$.
* **Điều kiện dừng `s == t - 1`:** Khi $t - s = 1$, đoạn chỉ còn đúng $1$ phần tử `A[s]`. Ở Pha 1, ta trả về nút lá mang giá trị `A[s]`. Ở Pha 2, ta tính ngay `B[s] = offset + A[s]`.
* **Điểm chia `mid = (s + t) // 2`:** Tách đoạn hiện tại thành 2 đoạn con không chồng lấn là $[s, \text{mid})$ và $[\text{mid}, t)$.
* **Khối `CHẠY SONG SONG (Fork)` và `CHỜ XONG (Join)`:** Hai nửa độc lập nhau nên chạy đồng thời. Ở Pha 1, phải **Join** trước khi cộng `trai.tong + phai.tong`. Ở Pha 2, phải **Join** để đảm bảo toàn bộ các ô của mảng `B` đã được điền xong trước khi hàm chính trả về kết quả.

## 5. Phân tích nguyên lý hoạt động của code gốc (`nhom_06_bt_1.py`)

### Luồng thực thi tổng thể từ đầu đến cuối

1. Chương trình bắt đầu tại khối `if __name__ == "__main__":`, khởi tạo mảng `A = list(range(1, 1001))` gồm các số từ $1$ đến $1000$, gọi `B = scan(A)` và in `print(B)`.
2. Hàm `scan(A)` kiểm tra nếu mảng rỗng thì trả về `[]`. Sau đó nó tính ngưỡng dừng tách luồng `threshold` dựa trên số nhân CPU (`os.cpu_count() or 4`) để tránh tạo luồng cho các đoạn quá nhỏ.
3. `scan(A)` cấp phát trước mảng kết quả `B = [0] * n` để các luồng ghi trực tiếp vào chỉ số riêng biệt mà không thay đổi kích thước mảng.
4. **Pha 1:** Gọi `root = reduce_tree(A, 0, n, threshold)`. Hàm đệ quy chia đôi mảng; nếu `t - s > threshold`, nó tạo luồng con `t_left` tính nửa trái (lưu kết quả vào `left_holder[0]`), luồng hiện tại tự tính `right_node`, gọi `t_left.join()`, rồi trả về nút cha `ReduceNode(left_node.total + right_node.total, left_node, right_node)`.
5. **Pha 2:** Gọi `scan_r(A, B, 0, n, 0, root, threshold)`. Hàm đi dọc theo cây `root` vừa tạo, chia đôi đoạn $[s, t)$, truyền `offset` sang `node.left` và `offset + node.left.total` sang `node.right`. Khi gặp lá (`s == t - 1`), nó ghi `B[s] = offset + A[s]`.
6. Sau khi toàn bộ các luồng trong `scan_r` đã `join()` xong, hàm `scan(A)` trả về mảng `B`.

### Vai trò của các cấu trúc dữ liệu và cơ chế trong code gốc

* **Mảng `A` và `B`:** Là bộ nhớ dùng chung (*Shared Memory*), truyền theo tham chiếu trong Python. Mọi luồng chỉ đọc `A` và ghi vào các vị trí $B[s]$ rời nhau nên tuyệt đối không có Data Race.
* **Lớp `ReduceNode`:** Cấu trúc cây nhị phân gồm 3 trường `total`, `left`, `right`, giúp lưu tổng từng đoạn con từ Pha 1 để Pha 2 tra cứu trong $O(1)$.
* **Hàm đệ quy + `threading.Thread`:** Cài đặt mô hình **Binary Fork-Join**. Khi đoạn đủ lớn (`t - s > threshold`), tạo luồng con chạy nửa trái và luồng hiện tại chạy nửa phải, rồi chờ bằng `t_left.join()`.
* **Biến `left_holder = [None]` và hàm lồng `compute_left()`:** Vì `threading.Thread` trong Python không trả về giá trị trực tiếp qua `return`, Agent phải dùng một danh sách $1$ phần tử làm "hộp chứa" để luồng con đặt nút trái vào `left_holder[0]`.

### Mô phỏng từng bước chạy (Dry Run)

Giả sử đầu vào nhỏ $A = [1, 2, 3, 4]$ ($n = 4$, chỉ số $0, 1, 2, 3$) và `threshold = 1`. Khởi tạo `B = [0, 0, 0, 0]`.

**Pha 1 — Gọi `reduce_tree(A, 0, 4)`:**

1. Đoạn `[0, 4)`: `mid = (0 + 4) // 2 = 2`. Tách song song thành `[0, 2)` và `[2, 4)`.
2. Nhánh `[0, 2)`: `mid = 1`, tách thành `[0, 1)` và `[1, 2)`:
   * `[0, 1)`: `0 == 1 - 1` $\rightarrow$ trả về lá `Node(total=1)`.
   * `[1, 2)`: `1 == 2 - 1` $\rightarrow$ trả về lá `Node(total=2)`.
   * Gộp lại: nút `[0, 2)` có `total = 1 + 2 = 3`.
3. Nhánh `[2, 4)`: `mid = 3`, tách thành `[2, 3)` và `[3, 4)`:
   * `[2, 3)`: trả về lá `Node(total=3)`.
   * `[3, 4)`: trả về lá `Node(total=4)`.
   * Gộp lại: nút `[2, 4)` có `total = 3 + 4 = 7`.
4. Gộp tại gốc `[0, 4)`: `root` có `total = 3 + 7 = 10`, `left = Node(3)`, `right = Node(7)`.

Cây Reduce thu được sau Pha 1:

```text
           [0,4): total=10
           /             \
    [0,2): total=3   [2,4): total=7
      /       \        /       \
 [0,1):1  [1,2):2  [2,3):3  [3,4):4
```

**Pha 2 — Gọi `scan_r(A, B, 0, 4, offset=0, node=root)`:**

1. Tại gốc `[0, 4)` với `offset = 0`, `mid = 2`, `left_sum = root.left.total = 3`:
   * Nhánh trái `[0, 2)` nhận `offset = 0`, `node = Node(3)`.
   * Nhánh phải `[2, 4)` nhận `offset = 0 + 3 = 3`, `node = Node(7)`.
2. Tại `[0, 2)` với `offset = 0`, `mid = 1`, `left_sum = 1`:
   * Trái `[0, 1)`, `offset = 0` $\rightarrow$ lá: `B[0] = 0 + A[0] = 0 + 1 = 1`.
   * Phải `[1, 2)`, `offset = 0 + 1 = 1` $\rightarrow$ lá: `B[1] = 1 + A[1] = 1 + 2 = 3`.
3. Tại `[2, 4)` với `offset = 3`, `mid = 3`, `left_sum = 3`:
   * Trái `[2, 3)`, `offset = 3` $\rightarrow$ lá: `B[2] = 3 + A[2] = 3 + 3 = 6`.
   * Phải `[3, 4)`, `offset = 3 + 3 = 6` $\rightarrow$ lá: `B[3] = 6 + A[3] = 6 + 4 = 10`.
4. Kết quả cuối cùng: `B = [1, 3, 6, 10]`.

## 6. Phân tích chi tiết từng hàm và từng dòng lệnh của code gốc

### Phần 1: Các dòng `import` và lớp `ReduceNode`

```python
from __future__ import annotations

import os
import threading


class ReduceNode:
    __slots__ = ("total", "left", "right")

    def __init__(self, total: int, left=None, right=None):
        self.total = total
        self.left = left
        self.right = right
```

* **Mục đích:** Nhập thư viện cần thiết và định nghĩa cấu trúc một nút trong cây Reduce để lưu tổng đoạn và 2 nút con.
* **Chi tiết từng dòng:**
  * `from __future__ import annotations`: Cho phép dùng cú pháp chú thích kiểu mới (`ReduceNode | None`) mà không bị lỗi tham chiếu kiểu chưa định nghĩa xong. Bỏ đi vẫn chạy bình thường nếu không viết type hints.
  * `import os`, `import threading`: `os` để gọi `os.cpu_count()`, `threading` để tạo và đồng bộ luồng.
  * `__slots__ = ("total", "left", "right")`: Khóa cố định 3 thuộc tính của đối tượng để tiết kiệm RAM. Nếu bỏ dòng này, thuật toán vẫn chạy đúng hoàn toàn.
  * `__init__(self, total, left=None, right=None)`: Gán tổng và 2 nút con (mặc định là `None` cho nút lá).
* **Lỗi sinh viên hay mắc:** Quên `self.` trước tên thuộc tính (ví dụ viết `total = total` thay vì `self.total = total`), làm đối tượng không lưu được giá trị.

### Phần 2: Hàm `reduce_tree(A, s, t, threshold)`

* **Mục đích:** Thực hiện Pha 1 (Up-sweep) — tính tổng đoạn $A[s:t]$ song song và xây dựng cây `ReduceNode`.
* **Tham số:** Mảng `A`, cận trái `s`, cận phải (không bao gồm) `t`, ngưỡng `threshold`.
* **Trả về:** Nút gốc `ReduceNode` đại diện cho đoạn $[s, t)$.
* **Được gọi ở đâu:** Gọi $1$ lần từ hàm `scan`, sau đó tự gọi đệ quy cho 2 nửa.
* **Chi tiết từng dòng lệnh:**
  * `if s == t - 1: return ReduceNode(A[s])`: Điều kiện dừng khi đoạn chỉ còn $1$ phần tử. *Lỗi hay gặp:* Viết nhầm thành `if s == t:` (nhầm giữa đoạn đóng và nửa khoảng) sẽ gây đệ quy vô tận (`RecursionError`).
  * `mid = (s + t) // 2`: Chia lấy phần nguyên để tìm chỉ số giữa. *Lỗi hay gặp:* Dùng `/` thay vì `//` tạo ra số thực `float`, gây lỗi `TypeError` khi làm chỉ số mảng.
  * `if t - s > threshold:`: Chỉ tạo luồng mới khi kích thước đoạn vượt ngưỡng; ngược lại chạy tuần tự ở nhánh `else:`.
  * `left_holder = [None]` và `def compute_left(): left_holder[0] = reduce_tree(...)`: Tạo mảng tạm $1$ phần tử để luồng con ghi nút kết quả của nửa trái vào `left_holder[0]`.
  * `t_left = threading.Thread(target=compute_left)` và `t_left.start()`: **Fork** — chạy luồng con xử lý nửa trái.
  * `right_node = reduce_tree(A, mid, t, threshold)`: Luồng hiện tại xử lý song song nửa phải.
  * `t_left.join()` và `left_node = left_holder[0]`: **Join** — chờ luồng trái làm xong rồi mới đọc kết quả. *Nếu đặt `join()` trước `right_node = ...`:* chương trình bị biến thành chạy tuần tự. *Nếu bỏ `join()`:* có thể đọc `left_holder[0]` khi vẫn là `None`, gây crash.
  * `assert left_node is not None`: Khẳng định phục vụ bộ kiểm tra kiểu tĩnh; bỏ đi không ảnh hưởng logic chạy thật.
  * `return ReduceNode(left_node.total + right_node.total, left_node, right_node)`: Gộp tổng 2 con và trả về nút cha.

### Phần 3: Hàm `scan_r(A, B, s, t, offset, node, threshold)`

* **Mục đích:** Thực hiện Pha 2 (Down-sweep) — đẩy `offset` từ gốc xuống từng lá để điền kết quả vào mảng `B`.
* **Tham số:** Mảng gốc `A`, mảng kết quả `B`, đoạn $[s, t)$, tổng các phần tử đứng trước `offset`, nút cây tương ứng `node`, ngưỡng `threshold`.
* **Trả về:** `None` (ghi trực tiếp kết quả vào `B`).
* **Được gọi ở đâu:** Gọi từ hàm `scan` ngay sau khi `reduce_tree` hoàn thành.
* **Chi tiết từng dòng lệnh:**
  * `if s == t - 1: B[s] = offset + A[s]; return`: Khi xuống đến lá `s`, ghi tổng cộng dồn vào `B[s]` và dừng nhánh đệ quy. *Lỗi hay gặp:* Quên `return`, khiến chương trình chạy tiếp xuống dòng `node.left.total` (khi `node.left` là `None` $\rightarrow$ lỗi `AttributeError`).
  * `mid = (s + t) // 2`: Phải chia giống hệt `reduce_tree` để đoạn $[s, \text{mid})$ khớp với `node.left` và $[\text{mid}, t)$ khớp với `node.right`.
  * `left_sum = node.left.total`: Tra cứu tổng nửa trái đã tính ở Pha 1 trong $O(1)$.
  * Khối Fork-Join: `t_left = threading.Thread(target=scan_r, args=(A, B, s, mid, offset, node.left, threshold))` $\rightarrow$ `t_left.start()` $\rightarrow$ `scan_r(A, B, mid, t, offset + left_sum, node.right, threshold)` $\rightarrow$ `t_left.join()`.
  * *Lưu ý quan trọng:* Nửa trái nhận `offset` và `node.left`; nửa phải nhận `offset + left_sum` và `node.right`. Quên cộng `left_sum` hoặc truyền nhầm `node.left` cho nhánh phải sẽ làm sai toàn bộ nửa phải.

### Phần 4: Hàm `scan(A, threshold=None)` và khối `if __name__ == "__main__":`

* **Mục đích:** Điều phối toàn bộ quy trình: xử lý trường hợp biên, tự tính ngưỡng `threshold`, cấp phát `B`, chạy nối tiếp Pha 1 rồi Pha 2, và kiểm thử với mảng $1 \dots 1000$.
* **Chi tiết từng dòng lệnh:**
  * `if n == 0: return []`: Tránh lỗi khi mảng đầu vào rỗng.
  * `num_workers = os.cpu_count() or 4` và `threshold = max(1, n // (num_workers * 2))`: Tính ngưỡng độ mịn dựa theo số nhân CPU của máy.
  * `B = [0] * n`: Cấp phát trước mảng kết quả. Tuyệt đối không dùng `B.append(...)` trong luồng song song vì vừa gây Data Race vừa làm đảo lộn thứ tự phần tử.
  * `root = reduce_tree(...)` rồi `scan_r(...)` rồi `return B`: Chạy tuần tự Pha 1 xong mới chạy Pha 2.
  * `A = list(range(1, 1001))`: Tạo danh sách $1000$ phần tử từ $1$ đến $1000$ (vì `range(1, 1001)` dừng trước `1001`). Sau đó gọi `B = scan(A)` và `print(B)`.

## 7. Đánh giá những điểm phức tạp, chưa hợp lý của code gốc

Đánh giá dựa trên 5 tiêu chí đối với sinh viên mới bắt đầu học lập trình song song:

1. **Độ chính xác và tính đúng đắn:**
   * **Chính xác $100\%$.** Chạy đúng cho $n = 1000$, xử lý tốt mảng rỗng ($n = 0$), mảng $1$ phần tử ($n = 1$) và mảng có độ dài lẻ; hoàn toàn không có Data Race.
2. **Mức độ phù hợp với lý thuyết trong slide:**
   * Rất sát về mặt thuật toán cốt lõi (đúng mã giả Divide-and-Conquer ở **L2 — Slide 9** và nguyên lý Binary Fork-Join).
3. **Độ phức tạp và khả năng viết tay trên giấy:**
   * Còn rườm rà đối với sinh viên cơ bản. Khi viết tay trên giấy rất dễ nhầm dấu hai chấm, ngoặc vuông của type hints hoặc quên các chi tiết kỹ thuật lắt léo.
4. **Những cú pháp, kỹ thuật nâng cao không cần thiết:**
   * `from __future__ import annotations`, `__slots__`, `assert left_node is not None`: không phục vụ bản chất thuật toán.
   * Type hints kiểu `list[ReduceNode | None]`, `int | None`, `-> None`: rối mắt, dễ viết sai cú pháp trên giấy.
   * `os.cpu_count() or 4` cùng tham số `threshold` phải truyền xuyên suốt cả $3$ hàm gây nặng đầu.
   * Thủ thuật `left_holder = [None]` + hàm lồng `compute_left()` ở Pha 1 khiến cấu trúc 2 hàm `reduce_tree` và `scan_r` bị lệch nhau, khó nhớ.
5. **Phần có thể rút gọn mà vẫn giữ nguyên bản chất thuật toán:**
   * Thay vì để `reduce_tree` trả về nút bằng `return`, ta **tạo sẵn `node.left = Node()` và `node.right = Node()` rồi truyền trực tiếp vào `reduce_tree`** (giống cách truyền mảng `B` ở `scan_r`).
   * Nhờ đó, ta **xóa bỏ hoàn toàn** hàm lồng `compute_left`, mảng tạm `left_holder`, `assert`, `__slots__`, thư viện `os` và toàn bộ type hints, đồng thời làm cho Pha 1 và Pha 2 có cấu trúc đối xứng gần như giống hệt nhau!

## 8. Code phiên bản đơn giản hóa dành cho sinh viên

Phiên bản dưới đây chỉ dùng duy nhất thư viện chuẩn `threading` với cú pháp Python cơ bản nhất, giữ nguyên $100\%$ thuật toán Divide-and-Conquer (Fork-Join) và cực kỳ dễ suy luận để tự viết tay trên giấy trong phòng thi:

```python
import threading

# Ngưỡng tối thiểu để tạo luồng mới (tránh tạo quá nhiều luồng cho đoạn nhỏ)
LIMIT = 100


class Node:
    def __init__(self):
        self.total = 0
        self.left = None
        self.right = None


# Bước 1 (Up-sweep): Xây dựng cây tổng song song cho đoạn A[s:t]
def reduce_tree(A, s, t, node):
    # Trường hợp cơ bản: đoạn chỉ còn 1 phần tử
    if s == t - 1:
        node.total = A[s]
        return

    mid = (s + t) // 2
    node.left = Node()
    node.right = Node()

    # Nếu đoạn đủ lớn thì chạy song song (Fork - Join)
    if t - s > LIMIT:
        t_left = threading.Thread(target=reduce_tree, args=(A, s, mid, node.left))
        t_left.start()                       # Fork: tạo luồng tính nửa trái
        reduce_tree(A, mid, t, node.right)   # Luồng chính tự tính nửa phải
        t_left.join()                        # Join: chờ luồng trái xong
    else:
        reduce_tree(A, s, mid, node.left)
        reduce_tree(A, mid, t, node.right)

    # Tổng nút cha = tổng con trái + tổng con phải
    node.total = node.left.total + node.right.total


# Bước 2 (Down-sweep): Truyền offset từ trên xuống để tính mảng B
def scan_r(A, B, s, t, offset, node):
    # Trường hợp cơ bản: đã xuống đến 1 phần tử
    if s == t - 1:
        B[s] = offset + A[s]
        return

    mid = (s + t) // 2
    left_sum = node.left.total

    # Nếu đoạn đủ lớn thì chạy song song (Fork - Join)
    if t - s > LIMIT:
        t_left = threading.Thread(target=scan_r, args=(A, B, s, mid, offset, node.left))
        t_left.start()                                          # Fork: nửa trái dùng offset
        scan_r(A, B, mid, t, offset + left_sum, node.right)     # Nửa phải dùng offset + left_sum
        t_left.join()                                           # Join: chờ luồng trái xong
    else:
        scan_r(A, B, s, mid, offset, node.left)
        scan_r(A, B, mid, t, offset + left_sum, node.right)


# Hàm chính tính Prefix Sum song song
def scan(A):
    n = len(A)
    if n == 0:
        return []

    B = [0] * n
    root = Node()

    reduce_tree(A, 0, n, root)      # Pha 1: Tính tổng và lưu cây
    scan_r(A, B, 0, n, 0, root)     # Pha 2: Đẩy offset xuống tính B

    return B


# Chương trình chính
if __name__ == "__main__":
    A = list(range(1, 1001))        # Mảng 1000 phần tử từ 1 đến 1000
    B = scan(A)
    print(B)
```

## 9. Giải thích chi tiết code phiên bản mới

### Cấu trúc tổng thể

Chương trình gồm 4 khối ngắn gọn, nối tiếp nhau tự nhiên:

1. `class Node`: Lưu 3 thông tin của một nút cây (`total`, `left`, `right`).
2. `reduce_tree(A, s, t, node)`: Pha 1 — đi từ dưới lên để điền giá trị `total` cho mọi nút.
3. `scan_r(A, B, s, t, offset, node)`: Pha 2 — đi từ trên xuống, lấy `node.left.total` để truyền `offset` xuống và ghi vào `B`.
4. `scan(A)` và `main`: Cấp phát `B`, tạo nút gốc `root`, gọi nối tiếp Pha 1 $\rightarrow$ Pha 2 rồi in kết quả.

### Điểm sáng giúp code mới ngắn và dễ hiểu hơn hẳn

Thay vì bắt `reduce_tree` phải tạo nút và trả về qua `return` (gây rắc rối khi dùng `threading.Thread`), phiên bản mới khởi tạo sẵn `node.left = Node()` và `node.right = Node()` **trước khi tách luồng**, sau đó truyền `node.left` cho luồng con và `node.right` cho luồng chính. Vì `node.left` và `node.right` là hai đối tượng nằm ở hai vùng nhớ tách biệt nhau, việc ghi dữ liệu song song vào chúng hoàn toàn an toàn, **không xảy ra Data Race**.

### So sánh trực tiếp code gốc và code phiên bản đơn giản hóa

| Tiêu chí | Code gốc (`nhom_06_bt_1.py`) | Code phiên bản mới |
| :--- | :--- | :--- |
| **Thư viện sử dụng** | `__future__`, `os`, `threading` | Chỉ dùng duy nhất `threading` |
| **Định nghĩa nút cây** | Dùng `__slots__`, tham số mặc định, type hints | Chỉ 4 dòng khởi tạo `total`, `left`, `right` |
| **Lấy kết quả luồng trái ở Pha 1** | Viết hàm lồng `compute_left()`, mảng tạm `left_holder = [None]` và `assert` | Truyền sẵn `node.left` vào `args=(...)`, giống hệt cách gọi ở Pha 2 |
| **Xử lý ngưỡng tách luồng** | Tính động theo `os.cpu_count()`, phải truyền biến `threshold` qua mọi hàm | Dùng $1$ hằng số cố định `LIMIT = 100`, bớt $1$ tham số ở cả $3$ hàm |
| **Độ đồng nhất giữa 2 pha** | Pha 1 và Pha 2 viết theo $2$ kiểu khác nhau | Pha 1 và Pha 2 có **cấu trúc đối xứng giống hệt nhau** |

### Mẹo ghi nhớ thứ tự triển khai khi làm bài thi

Chỉ cần nhớ **4 bước đối xứng** cho cả hai hàm `reduce_tree` và `scan_r`:

1. **Điều kiện dừng (`if s == t - 1:`):** Pha 1 gán `node.total = A[s]`; Pha 2 gán `B[s] = offset + A[s]`, rồi `return`.
2. **Chia đôi (`mid = (s + t) // 2`):** Pha 1 tạo `node.left = Node()`, `node.right = Node()`; Pha 2 lấy `left_sum = node.left.total`.
3. **Chạy song song (Fork-Join):** `Thread` xử lý nửa trái `[s, mid)`, luồng chính xử lý nửa phải `[mid, t)`, rồi `t_left.join()`.
4. **Tổng hợp sau Join:** Riêng Pha 1 có thêm $1$ dòng cuối: `node.total = node.left.total + node.right.total`.

## 10. Hướng dẫn tư duy để tự viết code bằng giấy trong phòng thi

Khi không có máy tính hay code mẫu trong phòng thi, hãy đi theo quy trình **7 bước tư duy** sau:

### Bước 1: Đọc đề bài — Xác định thông tin cốt lõi

* Gạch chân 4 thông tin: **Tên bài toán** (*cộng dồn / Prefix Sum*), **yêu cầu thực hiện** (*song song theo cách đã học*), **dữ liệu đầu vào** (*mảng $1000$ phần tử liên tiếp từ $1$ tới $1000$*), **đầu ra** (*in mảng `B`*).

### Bước 2: Xác định Đầu vào (Input) và Đầu ra (Output)

* Viết nháp một ví dụ nhỏ ($n = 4$):
  * Input: `A = [1, 2, 3, 4]`
  * Output: `B = [1, 3, 6, 10]`
* Kiểm tra ngay kiểu cộng dồn: `B[0] == A[0]` $\Rightarrow$ **Inclusive Prefix Sum** (khác với Exclusive có `B[0] = 0`).

### Bước 3: Nhận diện kiến thức lý thuyết cần sử dụng

* Thấy "tính tổng mảng song song" $\rightarrow$ **Reduce** (Slide L1, L2).
* Thấy "tính cộng dồn song song" $\rightarrow$ **Prefix Sum Chia để trị** (Pha 1: Reduce lưu cây; Pha 2: đẩy `offset`).
* Thấy "song song trong Python theo Fork-Join" $\rightarrow$ `threading.Thread` với cặp `start()` và `join()`.

### Bước 4: Chia bài toán thành các bước nhỏ độc lập

* Vẽ nhanh 3 hộp ra nháp:
  $$\text{Mảng } A \rightarrow \text{Hộp 1 (reduce\_tree: dựng cây tổng)} \rightarrow \text{Hộp 2 (scan\_r: đẩy offset điền } B\text{)} \rightarrow \text{Mảng } B$$

### Bước 5: Viết mã giả ngắn ra nháp

* Chỉ cần chốt 2 công thức xương sống:
  * Pha 1: `node.total = node.left.total + node.right.total`
  * Pha 2: Trái nhận `offset`, Phải nhận `offset + node.left.total`; tại lá: `B[s] = offset + A[s]`.

### Bước 6: Chuyển mã giả thành code theo "Khung mẫu Fork-Join Chia để trị"

Bạn có thể áp dụng **khung mẫu (template)** sau cho nhiều bài chia để trị song song trong môn học (Reduce, Prefix Sum, Parallel Merge Sort, Parallel Quicksort...):

```python
# MẪU KHUNG CHUNG CHO THUẬT TOÁN CHIA ĐỂ TRỊ SONG SONG (FORK-JOIN)
def ham_chia_de_tri(A, s, t, ...):
    # 1. Điều kiện dừng (đoạn còn 1 phần tử)
    if s == t - 1:
        # Xử lý phần tử A[s]
        return

    # 2. Chia đôi đoạn [s, t)
    mid = (s + t) // 2

    # 3. Chuẩn bị dữ liệu cho 2 nhánh (tạo node con hoặc lấy left_sum)
    ...

    # 4. Fork - Join (hoặc đệ quy tuần tự nếu đoạn nhỏ)
    if t - s > LIMIT:
        t_left = threading.Thread(target=ham_chia_de_tri, args=(A, s, mid, ...))
        t_left.start()
        ham_chia_de_tri(A, mid, t, ...)
        t_left.join()
    else:
        ham_chia_de_tri(A, s, mid, ...)
        ham_chia_de_tri(A, mid, t, ...)

    # 5. Tổng hợp kết quả sau khi 2 nhánh đã xong (nếu cần)
    ...
```

### Bước 7: Tự kiểm tra và phát hiện lỗi trên giấy (Checklist 1 phút)

Chạy nháp bằng tay với mảng **độ dài lẻ** `A = [1, 2, 3]` và rà soát 5 điểm hay mất điểm nhất:

1. Phép chia điểm giữa đã là `// 2` chưa (tuyệt đối không viết `/ 2`).
2. Nhánh `if s == t - 1:` đã có `return` ở cuối chưa.
3. Vị trí `t_left.join()` phải nằm **sau** lời gọi nhánh phải và **trước** dòng cộng `node.total = ...`.
4. Ở `scan_r`, nhánh phải có cộng `+ left_sum` và truyền `node.right` đúng chưa.
5. Tạo mảng đầu vào phải là `range(1, 1001)` (không phải `range(1, 1000)` vì sẽ thiếu số $1000$).

## 11. Tổng hợp kiến thức, cú pháp và logic quan trọng cần ghi nhớ

### Kiến thức thuật toán

* **Độ phức tạp Prefix Sum song song (Work-Depth Model):**
  * Work: $W(n) = O(n)$ (hiệu quả tương đương thuật toán tuần tự tốt nhất).
  * Depth (Span): $D(n) = O(\log n)$ (mở rộng rất tốt khi tăng số bộ xử lý).
  * Thời gian thực thi trên $p$ bộ xử lý (Greedy Scheduler): $T_p = O\left(\frac{n}{p} + \log n\right)$.
* **Quy ước nửa khoảng `[s, t)`:**
  * Lời gọi gốc: `s = 0`, `t = len(A)`.
  * Điều kiện dừng ($1$ phần tử): `s == t - 1`.
  * Điểm chia: `mid = (s + t) // 2` $\Rightarrow$ nửa trái $[s, \text{mid})$, nửa phải $[\text{mid}, t)$.
* **Quy tắc vàng truyền `offset` (Pha 2):**
  * Tại gốc: `offset = 0`.
  * Xuống nửa trái: giữ nguyên `offset`.
  * Xuống nửa phải: `offset + node.left.total`.
  * Tại lá: `B[s] = offset + A[s]` (Inclusive) hoặc `B[s] = offset` (Exclusive).
* **Nguyên tắc tránh Data Race (L5):** Các luồng chạy song song chỉ được ghi vào các vùng nhớ hoặc đối tượng tách biệt hoàn toàn (`node.left` vs `node.right`; $B[s:\text{mid}]$ vs $B[\text{mid}:t]$).

### Cú pháp Python cơ bản cần nhớ

* Khởi tạo mảng $1000$ phần tử từ $1$ đến $1000$: `A = list(range(1, 1001))`
* Cấp phát sẵn mảng kết quả gồm $n$ số $0$: `B = [0] * n`
* Chia lấy phần nguyên: `mid = (s + t) // 2`
* Khởi tạo, chạy song song (Fork) và chờ đồng bộ (Join) với `threading`:

```python
import threading

t_left = threading.Thread(target=ten_ham, args=(tham_so_1, tham_so_2))
t_left.start()
# ... luồng chính làm nhánh phải ...
t_left.join()
```

## 12. Câu hỏi tự kiểm tra khả năng hiểu và vận dụng

Hãy tự trả lời các câu hỏi sau trên giấy trước khi xem gợi ý:

1. **Hiểu bản chất Work-Depth:** Nếu bỏ Pha 1 (`reduce_tree`) và trong `scan_r` ta dùng `sum(A[s:mid])` để tính `left_sum`, chương trình vẫn ra đáp án đúng hay sai? Khi đó Work và Depth của thuật toán thay đổi thành bao nhiêu?
   * *Gợi ý:* Đáp án vẫn **đúng**, nhưng tổng Work tăng lên $O(n \log n)$ (mỗi tầng cộng lại gần như cả mảng) và nếu `sum` chạy tuần tự thì Depth tăng lên $O(n)$ (vì ở ngay tầng gốc đã phải cộng tuần tự $n/2$ phần tử). Nếu `sum` chạy bằng parallel reduce thì Depth là $O(\log^2 n)$ và Work vẫn là $O(n \log n)$ — không còn tối ưu như cách lưu cây Reduce ($O(n)$ Work, $O(\log n)$ Depth).

2. **Phát hiện lỗi song song (Debug trên giấy):** Điều gì sẽ xảy ra nếu ta đặt `t_left.join()` nằm **ngay sau** `t_left.start()` và **trước** lời gọi đệ quy nửa phải? Còn nếu xóa hoàn toàn dòng `t_left.join()` trong `reduce_tree` thì lỗi gì sẽ xảy ra?
   * *Gợi ý:* Đặt `join()` trước lời gọi nửa phải sẽ buộc luồng chính ngồi chờ nhánh trái làm xong rồi mới làm nhánh phải $\Rightarrow$ mất hoàn toàn tính song song (chạy tuần tự). Nếu xóa hẳn `join()` trong `reduce_tree`, luồng chính có thể cộng `node.left.total + node.right.total` khi luồng trái chưa tính xong `node.left.total` (vẫn đang bằng $0$) $\Rightarrow$ gây **Data Race** và sai kết quả.

3. **Kiểm tra trường hợp độ dài lẻ:** Hãy chạy tay (dry run) hàm `reduce_tree` và `scan_r` phiên bản đơn giản hóa với mảng $A = [2, 5, 1, 4, 3]$ ($n = 5$). Vẽ lại cây `Node` sau Pha 1 và ghi giá trị `offset` tại mỗi lá ở Pha 2.
   * *Gợi ý:* Đoạn $[0, 5)$ tách thành $[0, 2)$ (`total = 7`) và $[2, 5)$ (`total = 8`, tách tiếp thành $[2, 3)$ `total = 1` và $[3, 5)$ `total = 7`), tổng gốc là $15$. Ở Pha 2, giá trị `offset` lần lượt tại 5 lá là $[0, 2, 7, 8, 12]$ và mảng kết quả $B = [2, 7, 8, 12, 15]$.

4. **Biến thể đề thi (Exclusive Prefix Sum):** Trong bài toán *Flatten* ở Slide `L3.pptx`, người ta cần **Exclusive Prefix Sum** (ví dụ $[3, 5, 2] \rightarrow [0, 3, 8]$). Chỉ cần sửa **đúng $1$ dòng lệnh** trong code phiên bản mới để biến Inclusive thành Exclusive — đó là dòng nào và sửa thành gì?
   * *Gợi ý:* Trong hàm `scan_r`, sửa dòng `B[s] = offset + A[s]` thành `B[s] = offset`.

5. **Mở rộng phép toán kết hợp (Prefix Product):** Slide `L2.pptx` nêu ý tưởng Prefix Sum áp dụng được cho mọi phép toán hai ngôi có tính kết hợp (*associative*). Nếu đề thi yêu cầu tính **mảng tích cộng dồn** ($B[i] = A[0] \times A[1] \times \dots \times A[i]$), cần sửa những chỗ nào trong code phiên bản mới?
   * *Gợi ý:* Đổi toàn bộ phép cộng `+` sang phép nhân `*` ở $3$ vị trí (`node.left.total * node.right.total`, `offset * left_sum`, `offset * A[s]`), đồng thời đổi giá trị đơn vị khởi đầu của `offset` khi gọi `scan_r` ở hàm `scan` từ `0` thành `1` (vì phần tử đơn vị của phép nhân là $1$, nếu để $0$ thì mọi kết quả nhân vào đều ra $0$).