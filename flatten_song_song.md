# Phân Tích, Đối Chiếu Lý Thuyết & Đơn Giản Hóa Thuật Toán Làm Phẳng Mảng Song Song (Parallel Flatten)

## 1. Tổng quan bài toán và mục tiêu của code

### Đề bài (Bài tập quá trình 02)

* **Yêu cầu:** Hiện thực lại thuật toán làm phẳng mảng 2 chiều (**Flatten**) đã học một cách song song cho một mảng kích thước $1000 \times 1000$ chứa các phần tử ngẫu nhiên.

* **Đầu ra cần hiển thị:** In ra kích thước (tổng số phần tử) của mảng 1 chiều kết quả (ví dụ: `print(len(ketqua))` sẽ in ra `1000000`).

### Mục tiêu của đoạn code gốc (`nhom_06_bt_2.py`)

* Tạo ra một mảng 2 chiều $A$ gồm $1000$ hàng, mỗi hàng có $1000$ số nguyên ngẫu nhiên từ $0$ đến $1000$.

* Cài đặt thuật toán **Flatten** song song đúng theo cấu trúc 3 bước trong bài giảng **L3**, sử dụng **Exclusive Prefix Sum** (tổng tiền tố loại trừ) tính song song theo kỹ thuật **Chia để trị (Divide-and-Conquer)** trên mô hình **Fork-Join** (bài giảng **L2**).

* Trả về mảng 1 chiều $B$ nối liền toàn bộ các phần tử của các hàng trong $A$ theo đúng thứ tự ban đầu, không xảy ra lỗi xung đột bộ nhớ (**Data Race**), rồi in ra độ dài mảng $B$.

## 2. Kiến thức lý thuyết trong slide được áp dụng

Đoạn code `nhom_06_bt_2.py` tổng hợp kiến thức từ **4 bài giảng**: `Lecture1.pptx`, `L2.pptx`, `L3.pptx` và `L5.pptx`.

### Bảng đối chiếu trực tiếp: Lý thuyết trong slide $\leftrightarrow$ Code gốc

| Bài giảng & Slide | Kiến thức lý thuyết | Đoạn code tương ứng trong `nhom_06_bt_2.py` | 
| ----- | ----- | ----- | 
| **L3 — Slide 22, 23** | **Thuật toán `Flatten(A, n)`**: Gồm 3 bước: (1) Tính kích thước $S[i] = \lvert A[i] \rvert$, (2) Tính `offset = scan_exclusive(S, n)`, (3) Ghi song song `B[off + j] = A[i][j]`. | Hàm `flatten(A, ...)` (dòng 133–170). | 
| **L2 — Slide 8, 9, 10** | **Prefix Sum bằng Chia để trị (Divide-and-Conquer)**: Gồm 2 pha: pha 1 gọi `reduce` và lưu lại **cây Reduce**; pha 2 gọi `scan_r` đẩy biến tổng tiền tố từ gốc xuống lá để tính kết quả. | Lớp `ReduceNode`, hàm `reduce_tree(...)` (pha Up-sweep), hàm `scan_exclusive_r(...)` (pha Down-sweep) và hàm `scan_exclusive(...)` (dòng 28–130). | 
| **L2 — Slide 23–28** | **Mô hình Fork-Join & Binary Forking**: Một luồng tách (fork) thành 2 nhánh con chạy song song, sau đó chờ đồng bộ (join) mới chạy tiếp. | Hàm `parallel_for(...)` (dòng 37–57) dùng `threading.Thread` tạo luồng cho nửa trái, luồng hiện tại chạy nửa phải, rồi gọi `t_left.join()`. | 
| **Lecture 1 — Slide 22–29** | **Mô hình đánh giá chi phí Work-Depth**: Tổng khối lượng công việc $W = O(N)$, độ sâu chuỗi phụ thuộc dài nhất $D = O(\log N)$, thời gian chạy trên $p$ bộ xử lý là $O(W/p + D)$. | Được nêu trong phần chú thích đầu file và đảm bảo về mặt cấu trúc thuật toán (chia đôi nhị phân). | 
| **L5 — Slide 8–14** | **Tránh Determinacy Race (Data Race)**: Các vòng lặp song song phải ghi vào các ô nhớ hoàn toàn độc lập nhau. | Bước 1: luồng $i$ chỉ ghi `S[i]`. Bước 2: mỗi lá chỉ ghi `offset[s]`. Bước 3: cặp $(i, j)$ ghi vào vị trí duy nhất `offset[i] + j`. | 

### Code đang vận dụng phương pháp gì? Tại sao Agent chọn cách này thay vì cách khác?

1. **Cách tính Prefix Sum:** Trong **L2**, giảng viên dạy **2 cách** làm Prefix Sum song song:

   * *Cách 1 (Slide 9–10):* **Chia để trị (Divide-and-Conquer)** — xây cây `Reduce` rồi truyền `prefix` từ trên xuống.

   * *Cách 2 (Slide 12–13, 26):* **Thu nhỏ kích thước bài toán (Reduce to smaller sizes)** — cộng từng cặp $2$ phần tử để giảm độ dài mảng đi một nửa, đệ quy rồi mở rộng lại.

   * **Lý do Agent chọn Cách 1:** Cách 1 chia đoạn $[s, t)$ thành $[s, mid)$ và $[mid, t)$ nên tự động chạy đúng với **mọi kích thước** $n$ (cả chẵn lẫn lẻ, không cần lo xử lý phần tử lẻ cuối mảng) và rất dễ sửa thành **Exclusive Scan** (chỉ cần gán `offset[s] = prefix` ở lá, không cộng `A[s]`).

2. **Cách cài đặt song song:** Agent tự viết hàm `parallel_for` dùng `threading.Thread` kiểu nhị phân (**Binary Forking**, khớp với giả định ở **L2 — Slide 28**) thay vì dùng sẵn `ThreadPoolExecutor` của Python.

### Đánh giá mức độ bám sát slide & Kiến thức ngoài slide

* **Mức độ bám sát:** Rất sát về mặt **ý tưởng thuật toán** (đúng từng bước của `Flatten` ở L3 và `Divide-and-Conquer Scan` ở L2).

* **Những kiến thức NGOÀI slide được Agent đưa vào:**

  1. **Kiểm soát độ mịn (Granularity control / `threshold`)** và `os.cpu_count()`: Slide chỉ trình bày mã giả lý thuyết (tách luồng tới tận khi kích thước bằng $1$). Ngoài thực tế trong Python, tạo $1.000.000$ luồng hệ điều hành sẽ làm tràn bộ nhớ và treo máy, nên Agent thêm tham số `threshold` để ngừng tạo luồng khi đoạn đủ nhỏ.

  2. **Kỹ thuật nâng cao của Python:** `from __future__ import annotations`, `typing` (`Any`, `Callable`, kiểu hợp `int | None`), `__slots__`, `assert`, hàm lồng trong hàm (*nested function / closure*) và mẹo `left_holder = [None]` để lấy giá trị trả về từ `threading.Thread`.

## 3. Phân tích ý tưởng và tư duy xây dựng thuật toán

### Bài toán cần giải quyết

Cho một danh sách gồm $n$ mảng con 1 chiều $A = [A[0], A[1], \dots, A[n-1]]$ (mảng 2 chiều $1000 \times 1000$ là trường hợp đặc biệt khi mọi mảng con đều dài $1000$). Hãy gom tất cả phần tử vào **một mảng 1 chiều duy nhất** $B$ theo đúng thứ tự từ trái sang phải, từ hàng đầu đến hàng cuối.

Ví dụ (Slide L3 — trang 22):

* Đầu vào: $A = [[5, 1, 2],\ [3, 1],\ [9, 3, 5]]$

* Đầu ra: $B = [5, 1, 2, 3, 1, 9, 3, 5]$

### Tại sao cách tuần tự không chạy song song ngay được?

Nếu lập trình tuần tự bình thường, ta sẽ viết:

```
B = []
for row in A:
    for x in row:
        B.append(x)

```

Nếu cho nhiều luồng cùng chạy `B.append(x)` song song, sẽ có **2 vấn đề chết người**:

1. **Data Race (L5 — Slide 8):** Nhiều luồng cùng ghi vào cuối mảng `B` một lúc làm mất dữ liệu hoặc sai thứ tự.

2. **Mất thứ tự gốc:** Luồng xử lý hàng $2$ có thể chạy xong trước hàng $0$, khiến phần tử hàng $2$ bị đẩy lên đầu mảng `B`!

### Tư duy hình thành thuật toán song song (3 bước)

Muốn nhiều luồng cùng ghi dữ liệu vào mảng $B$ một cách **đồng thời, đúng thứ tự và không đụng nhau**, mỗi luồng phụ trách hàng $i$ bắt buộc phải biết trước **2 điều**:

1. Mảng $B$ tổng cộng dài bao nhiêu ô? (Để cấp phát trước một lần).

2. Hàng $i$ phải bắt đầu ghi từ **vị trí (chỉ số) nào** trong $B$?

Từ câu hỏi đó, thuật toán được hình thành tự nhiên thành **3 bước**:

* **Bước 1 — Đo độ dài từng mảng con (song song):**

  * Tạo mảng $S$ có $n$ phần tử, với $S[i] = \text{độ dài của } A[i]$.

  * *Ví dụ:* Với $A = [[5, 1, 2], [3, 1], [9, 3, 5]] \rightarrow S = [3, 2, 3]$.

  * *Tại sao cần bước này? Nếu bỏ qua thì sao?* Mảng lồng nhau tổng quát có các hàng dài ngắn khác nhau. Không có mảng $S$, ta không biết mỗi hàng chiếm bao nhiêu chỗ để tính vị trí cho hàng tiếp theo.

* **Bước 2 — Tính vị trí bắt đầu `offset` bằng Exclusive Prefix Sum (song song):**

  * Hàng $0$ đứng đầu nên bắt đầu ở chỉ số $0$.

  * Hàng $1$ đứng sau hàng $0$ nên bắt đầu ở chỉ số $S[0]$.

  * Hàng $2$ đứng sau hàng $0$ và $1$ nên bắt đầu ở chỉ số $S[0] + S[1]$.

  * Tổng quát, vị trí bắt đầu của hàng $i$ là:
    

    $$
    \text{offset}[i] = \sum_{k=0}^{i-1} S[k] \quad (\text{với } \text{offset}[0] = 0)
    $$

  * Đây chính xác là định nghĩa của **Exclusive Prefix Sum** (tổng tiền tố loại trừ phần tử hiện tại)!

  * *Ví dụ:* $S = [3, 2, 3] \rightarrow \text{offset} = [0, 3, 5]$, và tổng kích thước mảng kết quả $N = 3 + 2 + 3 = 8$.

  * *Tại sao cần bước này? Nếu bỏ qua thì sao?* Đây là "trái tim" của thuật toán. Nếu dùng vòng lặp cộng dồn tuần tự, độ sâu (Depth) sẽ là $O(n)$ (không còn đạt $O(\log N)$). Nếu bỏ qua bước này, các luồng sẽ không biết ghi vào đâu trong $B$, gây ghi đè dữ liệu.

* **Bước 3 — Sao chép dữ liệu vào mảng** $B$ **(song song):**

  * Cấp phát mảng $B$ có đúng $N$ phần tử.

  * Với mỗi hàng $i$, lấy vị trí bắt đầu `off = offset[i]`. Phần tử thứ $j$ của hàng $i$ sẽ được ghi thẳng vào ô `B[off + j] = A[i][j]`.

  * *Tại sao an toàn tuyệt đối?* Hàng $0$ chỉ ghi vào các ô $[0, 2]$, hàng $1$ chỉ ghi vào $[3, 4]$, hàng $2$ chỉ ghi vào $[5, 7]$. Các vùng nhớ này **tách rời hoàn toàn**, không bao giờ có 2 luồng ghi chung 1 ô $\rightarrow$ **Không có Data Race**.

### Mối liên hệ Đầu vào $\rightarrow$ Xử lý $\rightarrow$ Đầu ra

$$
\text{Đầu vào } A \xrightarrow{\text{Bước 1: đo độ dài}} S \xrightarrow{\text{Bước 2: Exclusive Scan}} (\text{offset}, N) \xrightarrow{\text{Bước 3: chép vào } B[\text{offset}[i]+j]} \text{Đầu ra } B
$$

## 4. Mã giả (Pseudocode) và giải thích mã giả

### Mã giả tổng thể thuật toán Flatten

```
HÀM Flatten(A, n):
    // Đầu vào: Mảng A gồm n mảng con 1 chiều
    // Đầu ra:  Mảng 1 chiều B chứa toàn bộ phần tử của A

    NẾU n == 0 THÌ TRẢ VỀ mảng rỗng

    // Bước 1: Tính kích thước từng mảng con song song
    Tạo mảng S kích thước n
    CHẠY SONG SONG với mọi i từ 0 đến n - 1:
        S[i] <- độ dài của A[i]

    // Bước 2: Tính mảng vị trí bắt đầu (Exclusive Prefix Sum) và tổng số phần tử
    (offset, total_size) <- Scan_Exclusive(S, n)

    // Bước 3: Chép các phần tử vào đúng vị trí trong mảng kết quả B
    Tạo mảng B kích thước total_size
    CHẠY SONG SONG với mọi i từ 0 đến n - 1:
        off <- offset[i]
        CHẠY SONG SONG với mọi j từ 0 đến S[i] - 1:
            B[off + j] <- A[i][j]

    TRẢ VỀ B

```

### Mã giả của `Scan_Exclusive` theo 2 cách trong Slide L2

#### Cách A: Chia để trị (Divide-and-Conquer — cách AI Agent sử dụng)

```
// Pha 1 (Up-sweep): Tính tổng từng đoạn và lưu vào cây nhị phân
HÀM Build_Reduce_Tree(S, s, t):
    NẾU đoạn chỉ có 1 phần tử (s == t - 1) THÌ:
        TRẢ VỀ NútLá(tổng = S[s])

    mid <- (s + t) / 2  // chia lấy phần nguyên
    CHẠY SONG SONG:
        nút_trái <- Build_Reduce_Tree(S, s, mid)
        nút_phải <- Build_Reduce_Tree(S, mid, t)

    TRẢ VỀ Nút(tổng = nút_trái.tổng + nút_phải.tổng, trái = nút_trái, phải = nút_phải)

// Pha 2 (Down-sweep): Truyền tổng các phần tử bên trái xuống lá
HÀM Down_Sweep(offset, s, t, prefix, nút):
    NẾU đoạn chỉ có 1 phần tử (s == t - 1) THÌ:
        offset[s] <- prefix
        KẾT THÚC

    mid <- (s + t) / 2
    tổng_trái <- nút.trái.tổng
    CHẠY SONG SONG:
        Down_Sweep(offset, s, mid, prefix, nút.trái)
        Down_Sweep(offset, mid, t, prefix + tổng_trái, nút.phải)

```

#### Cách B: Thu nhỏ kích thước bài toán (Shrink-by-half — cách đơn giản để viết tay trong phòng thi)

```
// Tính Inclusive Prefix Sum: Out[i] = In[0] + In[1] + ... + In[i]
HÀM PrefixSum_Inclusive(In, n):
    NẾU n == 1 THÌ TRẢ VỀ [In[0]]

    // Cộng từng cặp kề nhau để thu nhỏ kích thước xuống một nửa
    half <- n / 2  // chia lấy phần nguyên
    Tạo mảng B kích thước half
    CHẠY SONG SONG với mọi i từ 0 đến half - 1:
        B[i] <- In[2*i] + In[2*i + 1]

    // Gọi đệ quy trên mảng nhỏ B
    C <- PrefixSum_Inclusive(B, half)

    // Khôi phục kết quả về mảng kích thước n
    Tạo mảng Out kích thước n
    Out[0] <- In[0]
    CHẠY SONG SONG với mọi i từ 1 đến n - 1:
        NẾU i là số lẻ THÌ:
            Out[i] <- C[i / 2]
        NGƯỢC LẠI (i là số chẵn):
            Out[i] <- C[i / 2 - 1] + In[i]

    TRẢ VỀ Out

// Đổi từ Inclusive sang Exclusive Prefix Sum
HÀM Scan_Exclusive(S, n):
    inc <- PrefixSum_Inclusive(S, n)
    total_size <- inc[n - 1]
    Tạo mảng offset kích thước n
    offset[0] <- 0
    CHẠY SONG SONG với mọi i từ 1 đến n - 1:
        offset[i] <- inc[i - 1]
    TRẢ VỀ (offset, total_size)

```

### Giải thích ý nghĩa các bước chính trong mã giả

* `CHẠY SONG SONG ...` thể hiện mô hình **Fork-Join**: tách công việc cho nhiều luồng cùng làm, và **chỉ chuyển sang dòng lệnh kế tiếp sau khi toàn bộ các luồng trong khối song song đã hoàn thành** (Join).

* Ở Cách A, pha 1 đi từ dưới lên để biết tổng của từng nửa mảng; pha 2 đi từ trên xuống: nửa trái thừa hưởng nguyên `prefix` từ cha, còn nửa phải phải cộng thêm `tổng_trái` vì toàn bộ nửa trái nằm đứng trước nó.

* Ở Cách B, việc gom 2 phần tử thành 1 giúp kích thước bài toán giảm đi một nửa sau mỗi lần gọi đệ quy (chỉ mất $\log_2 n$ tầng). Khi khôi phục, các vị trí lẻ chính là tổng tròn của từng cặp nên có sẵn trong `C`, còn vị trí chẵn chỉ cần lấy tổng của cặp đứng ngay trước nó cộng thêm chính nó.

## 5. Phân tích nguyên lý hoạt động của code gốc (`nhom_06_bt_2.py`)

### Luồng thực thi tổng thể từ đầu đến cuối

1. Chương trình bắt đầu chạy tại khối `if __name__ == "__main__":`.

2. Tạo ma trận $A$ kích thước $1000 \times 1000$ bằng List Comprehension với `random.randint(0, 1000)`.

3. Gọi `flatten(A)`:

   * Xác định số luồng dự kiến dựa trên số nhân CPU: `num_workers = os.cpu_count() or 4`, từ đó tính ngưỡng dừng tách luồng cho hàng `row_threshold = max(1, n // (num_workers * 2))`.

   * **Bước 1:** Tạo mảng `S = [0] * n`. Gọi `parallel_for(0, n, compute_size, row_threshold)` để điền `S[i] = len(A[i])`.

   * **Bước 2:** Gọi `scan_exclusive(S, row_threshold)`:

     * Gọi `reduce_tree(S, 0, n, threshold)` xây dựng cây nhị phân `ReduceNode` lưu tổng của mọi đoạn con.

     * Gọi `scan_exclusive_r(offset, 0, n, 0, root, threshold)` duyệt cây từ gốc xuống lá để điền mảng `offset`.

     * Trả về cặp `(offset, root.total)`.

   * **Bước 3:** Tạo mảng `B = [None] * total_size`. Tính `col_threshold`. Gọi `parallel_for(0, n, copy_row, row_threshold)`. Với mỗi hàng `i`, hàm `copy_row` lại gọi `parallel_for(0, S[i], copy_elem, col_threshold)` để gán `B[off + j] = row[j]`.

   * Trả về mảng `B`.

4. Gán mảng trả về cho `ketqua` và in `len(ketqua)` ra màn hình (`1000000`).

### Vai trò của các cấu trúc dữ liệu và cơ chế trong code gốc

* **Mảng 1 chiều (`S`, `offset`, `B`):** Là bộ nhớ dùng chung (**Shared Memory**). Tất cả các luồng cùng đọc/ghi trực tiếp trên các mảng này nhưng tại các chỉ số không trùng nhau.

* **Lớp `ReduceNode` (Cây nhị phân):** Lưu giữ kết quả trung gian của pha Reduce (tổng của đoạn và con trỏ tới 2 nút con `left`, `right`) để pha `scan_exclusive_r` dùng lại mà không phải tính lại tổng nửa trái.

* **Hàm đệ quy + `threading.Thread`:** Mô phỏng cơ chế **Binary Fork-Join**. Khi kích thước đoạn lớn hơn `threshold`, luồng hiện tại tạo ra 1 luồng mới (`t_left`) xử lý nửa trái, bản thân nó tự xử lý nửa phải, sau đó gọi `t_left.join()` để chờ luồng trái làm xong rồi mới gộp kết quả.

* **Hàm lồng nhau (Closure) & tham số hàm (`body`):** `parallel_for` được viết tổng quát, nhận vào một hàm xử lý `body` (ví dụ `compute_size`, `copy_row`, `copy_elem`). Các hàm bên trong tự động "nhìn thấy" các biến bên ngoài như `A`, `S`, `B`, `offset`.

* **Biến `left_holder = [None]`:** Trong Python, `threading.Thread` không thể trực tiếp `return` giá trị về cho luồng cha. Do đó Agent tạo một danh sách $1$ phần tử làm "hộp chứa", để luồng con ghi kết quả vào `left_holder[0]`, sau khi `join()` xong thì luồng cha mở hộp lấy ra.

### Mô phỏng từng bước chạy (Dry Run)

Giả sử đầu vào nhỏ là $A = [[5, 1, 2],\ [3, 1],\ [9, 3, 5]]$ ($n = 3$) và `threshold = 1`.

**Bước 1 — Tính `S`:**

* `S = [0, 0, 0]`.

* `parallel_for(0, 3, compute_size, 1)` tách `[0, 3)` thành `[0, 1)` và `[1, 3)` (tách tiếp thành `[1, 2)` và `[2, 3)`).

* Kết quả sau khi Join: `S = [3, 2, 3]`.

**Bước 2 — Tính `scan_exclusive(S)`:**

* *Pha 1 (`reduce_tree(S, 0, 3)`):*

  * Chia `mid = (0 + 3) // 2 = 1`:

    * Nhánh trái `[0, 1)`: lá $\rightarrow$ `Node(total=3)`.

    * Nhánh phải `[1, 3)`: chia `mid = 2`:

      * Trái `[1, 2)`: lá $\rightarrow$ `Node(total=2)`.

      * Phải `[2, 3)`: lá $\rightarrow$ `Node(total=3)`.

      * Gộp `[1, 3)` $\rightarrow$ `Node(total=2+3=5)`.

    * Gộp gốc `[0, 3)` $\rightarrow$ `root = Node(total=3+5=8)`.

* *Pha 2 (`scan_exclusive_r(offset, 0, 3, prefix=0, root)`):*

  * Tại gốc `[0, 3)` với `prefix = 0`, `left_sum = 3`:

    * Nhánh trái `[0, 1)` nhận `prefix = 0` $\rightarrow$ là lá $\rightarrow$ gán `offset[0] = 0`.

    * Nhánh phải `[1, 3)` nhận `prefix = 0 + 3 = 3`, có `left_sum = 2`:

      * Nhánh trái `[1, 2)` nhận `prefix = 3` $\rightarrow$ là lá $\rightarrow$ gán `offset[1] = 3`.

      * Nhánh phải `[2, 3)` nhận `prefix = 3 + 2 = 5` $\rightarrow$ là lá $\rightarrow$ gán `offset[2] = 5`.

* Kết quả bước 2: `offset = [0, 3, 5]`, `total_size = 8`.

**Bước 3 — Chép vào `B`:**

* Khởi tạo `B = [None, None, None, None, None, None, None, None]`.

* Các luồng xử lý song song 3 hàng:

  * Hàng `i = 0`, `off = 0`: ghi `B[0]=5`, `B[1]=1`, `B[2]=2`.

  * Hàng `i = 1`, `off = 3`: ghi `B[3]=3`, `B[4]=1`.

  * Hàng `i = 2`, `off = 5`: ghi `B[5]=9`, `B[6]=3`, `B[7]=5`.

* Kết quả cuối cùng: `B = [5, 1, 2, 3, 1, 9, 3, 5]`, `len(B) = 8`.

## 6. Phân tích chi tiết từng hàm và từng dòng lệnh của code gốc

### Phần 1: Các dòng `import` và lớp `ReduceNode` (dòng 20–34)

* **Mục đích:** Nhập thư viện cần thiết và định nghĩa cấu trúc 1 nút trong cây Reduce.

* **Chi tiết từng dòng:**

  * `from __future__ import annotations`: Cho phép ghi chú kiểu dữ liệu `ReduceNode | None` ngay bên trong lớp `ReduceNode` trước khi lớp này định nghĩa xong. Nếu bỏ dòng này ở phiên bản Python cũ hơn hoặc viết không cẩn thận có thể gây lỗi `NameError`.

  * `import os, random, threading`: `os` để lấy số nhân CPU, `random` để tạo số ngẫu nhiên, `threading` để tạo luồng.

  * `from typing import Any, Callable`: Dùng cho gợi ý kiểu (*type hint*), không ảnh hưởng đến lúc chạy chương trình.

  * `class ReduceNode:` với `__slots__ = ("total", "left", "right")`: Khai báo cố định 3 thuộc tính của nút nhằm tiết kiệm RAM trong Python. Nếu bỏ dòng `__slots__`, chương trình vẫn chạy đúng bình thường.

  * `def __init__(self, total, left=None, right=None)`: Hàm khởi tạo lưu tổng của đoạn (`self.total`) và 2 con trỏ nút con (`self.left`, `self.right`). Nếu là nút lá thì `left` và `right` mặc định là `None`.

### Phần 2: Hàm `parallel_for(start, end, body, threshold)` (dòng 37–57)

* **Mục đích:** Thay thế cho cú pháp giả `parallel_for` trong slide, thực thi hàm `body(idx)` cho mọi chỉ số `idx` trong nửa khoảng $[start, end)$ theo mô hình Binary Fork-Join.

* **Tham số:** `start` (chỉ số bắt đầu, có tính), `end` (chỉ số kết thúc, không tính), `body` (hàm thực hiện công việc tại từng chỉ số), `threshold` (ngưỡng kích thước tối thiểu để tách luồng).

* **Trả về:** `None` (tác động trực tiếp lên mảng dùng chung thông qua `body`).

* **Được gọi ở đâu:** Trong hàm `flatten` ở Bước 1 (đo độ dài) và Bước 3 (chép hàng và chép phần tử).

* **Chi tiết dòng lệnh:**

  * `if start >= end: return`: Chặn trường hợp đoạn rỗng (ví dụ mảng con có độ dài $0$). Nếu bỏ đi và gặp đoạn rỗng có thể gây lặp vô tận hoặc lỗi chỉ số.

  * `if end - start <= threshold: for idx in range(start, end): body(idx); return`: **Điều kiện dừng tách luồng.** Khi đoạn đã đủ nhỏ, chạy vòng `for` tuần tự để tránh tốn chi phí tạo luồng mới.

  * `mid = (start + end) // 2`: Chia đôi đoạn làm 2 nửa `[start, mid)` và `[mid, end)`. *Lưu ý lỗi sinh viên hay gặp:* Dùng `/` thay vì `//` sẽ ra số thực `float`, làm hàm `range()` báo lỗi `TypeError`.

  * `t_left = threading.Thread(target=parallel_for, args=(start, mid, body, threshold))` và `t_left.start()`: **Fork** — khởi chạy một luồng mới xử lý nửa trái.

  * `parallel_for(mid, end, body, threshold)`: Luồng hiện tại không đứng chờ rảnh rỗi mà tự đi làm luôn nửa phải (đây là kỹ thuật chuẩn trong Fork-Join, giống `cilk_spawn` ở L2 Slide 38).

  * `t_left.join()`: **Join** — buộc luồng hiện tại đợi luồng trái làm xong hẳn mới thoát hàm. *Nếu bỏ dòng này:* hàm `flatten` sẽ nhảy sang Bước 2 khi Bước 1 chưa tính xong mảng `S` $\rightarrow$ sai kết quả hoàn toàn!

### Phần 3: Hàm `reduce_tree(A, s, t, threshold)` (dòng 60–83)

* **Mục đích:** Xây dựng cây Reduce tính tổng đoạn `A[s:t]` song song (pha Up-sweep của Prefix Sum).

* **Tham số:** Mảng `A`, cận trái `s`, cận phải `t`, ngưỡng `threshold`.

* **Trả về:** Nút gốc `ReduceNode` đại diện cho tổng của đoạn $[s, t)$.

* **Được gọi ở đâu:** Gọi 1 lần từ `scan_exclusive` và tự gọi đệ quy chính nó.

* **Chi tiết dòng lệnh:**

  * `if s == t - 1: return ReduceNode(A[s])`: Trường hợp cơ sở khi đoạn chỉ còn đúng $1$ phần tử `A[s]`.

  * `if t - s > threshold:`: Nếu đoạn đủ lớn thì tách luồng; ngược lại (`else:`) thì gọi đệ quy tuần tự cả 2 nhánh.

  * `left_holder = [None]` và `def compute_left(): left_holder[0] = reduce_tree(...)`: Vì `threading.Thread` không trả về giá trị, Agent bọc lời gọi đệ quy vào hàm `compute_left` để ghi kết quả vào ô `left_holder[0]`.

  * `right_node = reduce_tree(A, mid, t, threshold)` + `t_left.join()` + `left_node = left_holder[0]`: Tính nửa phải song song, chờ nửa trái xong, lấy kết quả nửa trái.

  * `assert left_node is not None`: Kiểm tra chắc chắn `left_node` không rỗng (chủ yếu phục vụ công cụ kiểm tra kiểu tĩnh).

  * `return ReduceNode(left_node.total + right_node.total, left_node, right_node)`: Tạo nút cha có tổng bằng tổng 2 con và gắn 2 con vào để pha sau dùng.

### Phần 4: Hàm `scan_exclusive_r(offset, s, t, prefix, node, threshold)` (dòng 86–113)

* **Mục đích:** Pha Down-sweep, truyền tổng tiền tố `prefix` từ gốc xuống từng lá để điền vào mảng `offset`.

* **Tham số:** Mảng kết quả `offset`, đoạn `[s, t)`, tổng các phần tử đứng trước `s` là `prefix`, nút cây tương ứng `node`, ngưỡng `threshold`.

* **Trả về:** `None` (ghi trực tiếp vào `offset`).

* **Chi tiết dòng lệnh:**

  * `if s == t - 1: offset[s] = prefix; return`: Khi xuống tới lá `s`, `prefix` chính là tổng toàn bộ các phần tử đứng trước vị trí `s`. **Điểm khác biệt cốt lõi với Slide L2 trang 9:** Ở L2 trang 9 (Inclusive Scan) ghi `B[s] = offset + A[s]`, còn ở đây (Exclusive Scan) chỉ ghi `offset[s] = prefix` (không cộng `A[s]`).

  * `left_sum = node.left.total`: Lấy tổng của nửa trái đã lưu sẵn trong cây Reduce (nhờ vậy tốn thời gian $O(1)$).

  * Nhánh trái truyền `prefix` và `node.left`; nhánh phải truyền `prefix + left_sum` và `node.right`. *Lỗi sinh viên hay mắc:* Quên cộng `left_sum` cho nhánh phải hoặc cộng nhầm `node.total` thay vì `node.left.total`.

### Phần 5: Hàm `scan_exclusive(S, threshold=None)` (dòng 116–130)

* **Mục đích:** Hàm bao (wrapper) gom 2 pha của Exclusive Prefix Sum lại thành 1 lời gọi gọn gàng.

* **Tham số:** Mảng kích thước `S`, ngưỡng `threshold` (tùy chọn).

* **Trả về:** Bộ đôi `(offset, root.total)` gồm mảng vị trí bắt đầu và tổng số phần tử $N$.

* **Chi tiết dòng lệnh:**

  * `if n == 0: return [], 0`: Xử lý biên khi mảng rỗng.

  * `if threshold is None: ...`: Tự tính ngưỡng dựa trên số nhân CPU.

  * `offset = [0] * n`: Cấp phát trước mảng kết quả gồm $n$ số $0$.

  * `root = reduce_tree(...)` rồi `scan_exclusive_r(..., 0, root, ...)`: Gọi tuần tự pha 1 xong mới gọi pha 2 (vì pha 2 phụ thuộc vào cây của pha 1). Tham số `prefix` ban đầu tại gốc là `0`.

### Phần 6: Hàm `flatten(A, row_threshold=None, col_threshold=None)` (dòng 133–170)

* **Mục đích:** Cài đặt trọn vẹn 3 bước của thuật toán Flatten ở Slide L3 trang 23.

* **Tham số:** Mảng 2 chiều `A`, cùng 2 ngưỡng tùy chọn cho hàng và cột.

* **Trả về:** Mảng 1 chiều `B`.

* **Chi tiết dòng lệnh:**

  * Bước 1: Tạo `S = [0] * n`, định nghĩa `compute_size(i)` và chạy `parallel_for`.

  * Bước 2: Gọi `offset, total_size = scan_exclusive(S, row_threshold)`. Nếu `total_size == 0` (mọi mảng con đều rỗng) thì trả về `[]`.

  * Bước 3: Cấp phát `B = [None] * total_size`. Định nghĩa `copy_row(i)` (trong đó lại định nghĩa `copy_elem(j)`) rồi chạy `parallel_for`. Cuối cùng `return B`.

### Phần 7: Khối `if __name__ == "__main__":` (dòng 173–182)

* **Mục đích:** Điểm khởi chạy chương trình khi thực thi trực tiếp file `.py`.

* **Chi tiết:** Tạo mảng `A` $1000 \times 1000$ ngẫu nhiên, gọi `ketqua = flatten(A)`, in `print(len(ketqua))`.

## 7. Đánh giá những điểm phức tạp, chưa hợp lý của code gốc

Đánh giá dựa trên 5 tiêu chí đối với sinh viên mới học lập trình song song:

1. **Độ chính xác và tính đúng đắn:**

   * Thuật toán **chạy đúng**, không có Data Race, xử lý được cả mảng con có kích thước khác nhau và mảng rỗng.

2. **Mức độ phù hợp với lý thuyết trong slide:**

   * Bám sát thuật toán ở Slide L2 và L3. Tuy nhiên lại pha trộn quá nhiều kỹ thuật tối ưu hóa hệ thống không có trong slide.

3. **Độ phức tạp và mức độ khó hiểu (Quá tải cho phòng thi viết giấy):**

   * Dài tới \~180 dòng với 6 hàm + 1 lớp + 4 hàm lồng bên trong.

   * Sinh viên rất khó tự viết tay đúng từng dấu ngoặc của: `ReduceNode`, `left_holder = [None]`, đệ quy lồng `parallel_for`, hàm lồng trong hàm 2 cấp (`flatten` $\rightarrow$ `copy_row` $\rightarrow$ `copy_elem`).

4. **Những cú pháp, kỹ thuật nâng cao không cần thiết:**

   * `from __future__ import annotations`, `typing.Any`, `typing.Callable`, cú pháp `int | None`, `list[list[Any]]`.

   * `__slots__ = ("total", "left", "right")` (tối ưu bộ nhớ Python nâng cao).

   * Các câu lệnh `assert ... is not None`.

   * Tự viết thủ công cơ chế chia ngưỡng `os.cpu_count() or 4` và `threshold`.

5. **Điểm chưa hợp lý thực tế trong code gốc:**

   * **Lỗi thiết kế ngưỡng `col_threshold` (dòng 154):** Agent tính `col_threshold = total_size // (num_workers * 2)`. Với mảng $1000 \times 1000$ trên máy 8 nhân, `total_size = 1.000.000` $\rightarrow$ `col_threshold = 62.500`, trong khi mỗi hàng chỉ có `1000` phần tử! Kết quả là vòng `parallel_for` bên trong `copy_row` **không bao giờ tách luồng**, nhưng lại vẫn phải tạo hàm con `copy_elem` và gọi hàm này tới $1.000.000$ lần, làm chậm chương trình một cách vô ích.

   * **Dùng `threading.Thread` thô với mẹo `left_holder`:** Rất rối rắm so với việc dùng `ThreadPoolExecutor` (công cụ chuẩn trong Python và cũng là công cụ được dùng trong kho lưu trữ tham khảo của môn học).

> **Lưu ý thực tế về Python (GIL):** Trong Python chuẩn (CPython), do có khóa **GIL (Global Interpreter Lock)**, các luồng (`Thread`) không tăng tốc thực sự cho tác vụ tính toán CPU nặng như trong C/C++ (Cilk/OpenMP). Tuy nhiên, vì mô hình lý thuyết của môn học là **bộ nhớ dùng chung (Shared Memory)**, việc dùng `ThreadPoolExecutor` trong Python giúp các luồng truy cập trực tiếp cùng một mảng `S`, `offset`, `B` giống hệt lý thuyết trong slide mà không phải sao chép dữ liệu qua lại giữa các tiến trình.

## 8. Code phiên bản đơn giản hóa dành cho sinh viên

Phiên bản dưới đây áp dụng đúng **thuật toán Flatten (Slide L3 — trang 23)** kết hợp **Prefix Sum thu nhỏ kích thước bài toán (Slide L2 — trang 13 & 26)** và `ThreadPoolExecutor`. Code ngắn gọn (\~70 dòng), không dùng lớp `ReduceNode`, không dùng `threshold`, không dùng cú pháp nâng cao, hoàn toàn có thể tự suy luận và viết tay trên giấy trong phòng thi.

```
import random
from concurrent.futures import ThreadPoolExecutor


# Tính Inclusive Prefix Sum song song (Slide L2 - trang 13 & 26)
# Ví dụ: [3, 2, 3] -> [3, 5, 8]
def prefix_sum(arr, executor):
    n = len(arr)

    # Trường hợp cơ sở: mảng chỉ có 1 phần tử
    if n == 1:
        return [arr[0]]

    # Bước 1: Cộng từng cặp phần tử liên tiếp song song để giảm kích thước còn một nửa
    half = n // 2
    B = [0] * half

    def cong_cap(i):
        B[i] = arr[2 * i] + arr[2 * i + 1]

    list(executor.map(cong_cap, range(half)))

    # Bước 2: Gọi đệ quy tính Prefix Sum trên mảng nhỏ B
    C = prefix_sum(B, executor)

    # Bước 3: Khôi phục kết quả về mảng kích thước n song song
    Out = [0] * n
    Out[0] = arr[0]

    def khoi_phuc(i):
        if i % 2 == 1:
            Out[i] = C[i // 2]
        else:
            Out[i] = C[i // 2 - 1] + arr[i]

    list(executor.map(khoi_phuc, range(1, n)))
    return Out


# Tính Exclusive Prefix Sum từ Inclusive Prefix Sum
# Ví dụ: [3, 2, 3] -> offset = [0, 3, 5], total_size = 8
def scan_exclusive(S, executor):
    n = len(S)
    if n == 0:
        return [], 0

    inc = prefix_sum(S, executor)
    total_size = inc[n - 1]

    # Dịch sang phải 1 vị trí: offset[0] = 0, offset[i] = inc[i - 1]
    offset = [0] * n

    def dich_phai(i):
        offset[i] = inc[i - 1]

    list(executor.map(dich_phai, range(1, n)))
    return offset, total_size


# Thuật toán Flatten song song (Slide L3 - trang 23)
def flatten(A):
    n = len(A)
    if n == 0:
        return []

    # Tạo một nhóm luồng dùng chung cho toàn bộ thuật toán
    with ThreadPoolExecutor() as executor:
        # Bước 1: Đo độ dài từng hàng song song: S[i] = |A[i]|
        S = [0] * n

        def tinh_do_dai(i):
            S[i] = len(A[i])

        list(executor.map(tinh_do_dai, range(n)))

        # Bước 2: Tính vị trí bắt đầu (offset) và tổng kích thước mảng kết quả
        offset, total_size = scan_exclusive(S, executor)
        if total_size == 0:
            return []

        # Bước 3: Sao chép từng hàng vào đúng vị trí trong mảng B song song
        B = [0] * total_size

        def chep_hang(i):
            off = offset[i]
            for j in range(S[i]):
                B[off + j] = A[i][j]

        list(executor.map(chep_hang, range(n)))

    return B


# Chương trình chính
if __name__ == "__main__":
    # Tạo mảng 2 chiều 1000x1000 phần tử ngẫu nhiên
    A = [[random.randint(0, 1000) for _ in range(1000)] for _ in range(1000)]

    # Làm phẳng mảng song song
    ketqua = flatten(A)

    # In ra kích thước của mảng kết quả
    print(len(ketqua))

```

## 9. Giải thích chi tiết code phiên bản mới

### Cấu trúc tổng thể

Chương trình chỉ còn **3 hàm rõ ràng**, mỗi hàm làm đúng 1 việc:

1. `prefix_sum(arr, executor)`: Tính tổng tiền tố cộng dồn (Inclusive) song song theo Slide L2 trang 26.

2. `scan_exclusive(S, executor)`: Chuyển từ tổng tiền tố Inclusive sang Exclusive (bằng cách dịch phải 1 ô) để lấy `offset` và `total_size`.

3. `flatten(A)`: Ghép đúng 3 bước của Slide L3 trang 23.

### Giải thích chi tiết từng điểm quan trọng trong bản mới

1. **Cú pháp `with ThreadPoolExecutor() as executor:`**

   * Tự động tạo một nhóm luồng phù hợp với máy và tự động đóng gọn gàng khi chạy xong khối `with`. Bạn không cần quan tâm `os.cpu_count()` hay `threshold`.

2. **Tại sao phải viết `list(executor.map(ham, range(n)))`?**

   * `executor.map(ham, range(n))` là cách viết ngắn gọn nhất cho vòng lặp `parallel_for (i = 0 to n)` trong Python (phần **Fork**).

   * Hàm `map` trong Python trả về bộ lặp lười (*iterator*), nên bọc thêm `list(...)` sẽ buộc luồng chính **đợi tất cả các luồng con chạy xong** rồi mới đi tiếp sang bước sau (phần **Join**). Nếu quên `list(...)`, các bước có thể chạy chồng chéo lên nhau.

3. **Tại sao `prefix_sum` chạy đúng cho cả** $n$ **chẵn lẫn** $n$ **lẻ mà không cần thêm phần tử** $0$**?**

   * Hãy kiểm tra với $n = 3$, `arr = [3, 2, 3]`:

     * `half = 3 // 2 = 1` $\rightarrow$ `B = [3 + 2] = [5]`.

     * Đệ quy: `C = [5]`.

     * Khôi phục `Out` độ dài $3$:

       * `Out[0] = arr[0] = 3`.

       * `i = 1` (lẻ): `Out[1] = C[1 // 2] = C[0] = 5`.

       * `i = 2` (chẵn): `Out[2] = C[2 // 2 - 1] + arr[2] = C[0] + 3 = 8`.

     * Kết quả: `[3, 5, 8]` — chính xác tuyệt đối!

   * **Cảnh báo khi ôn Slide L2:** Trong **Slide L2 trang 13**, có lỗi in nhầm 2 nhánh `if (i%2)` và `else` do tác giả trộn lẫn chỉ số bắt đầu từ $1$ và từ $0$. Sang đến **Slide L2 trang 26**, công thức đã được sửa lại chính xác theo chỉ số bắt đầu từ $0$ (`if (i%2) Out[i] = C[i/2]; else Out[i] = C[i/2 - 1] + In[i]`). Code trên đã bám đúng công thức chuẩn ở **trang 26**.

4. **Tại sao trong `chep_hang(i)` dùng `for j in range(S[i])` thay vì gọi tiếp `executor.map`?**

   * Mảng đề bài có $1000$ hàng, nghĩa là vòng ngoài đã chia ra tới $1000$ tác vụ song song (đã dư sức tận dụng toàn bộ các nhân CPU).

   * Nếu lại gọi `executor.map` ở vòng trong, ta sẽ tạo ra $1.000.000$ tác vụ con nhỏ xíu, vừa chậm đi rất nhiều, vừa dễ gây **Deadlock** (khi toàn bộ luồng trong Pool đều bận chờ tác vụ con do chính mình sinh ra — xem bài giảng **Lecture 1, Slide 12**).

   * *(Ghi chú khi thi lý thuyết: Nếu đề thi hỏi viết mã giả lý thuyết trên giấy để chứng minh Depth* $O(\log N)$*, bạn vẫn viết `parallel_for` cho cả vòng `j`; còn khi lập trình Python chạy thực tế với `ThreadPoolExecutor`, viết `for j` ở vòng trong là hợp lý và an toàn nhất).*

### So sánh code gốc và code phiên bản đơn giản hóa

| Tiêu chí | Code gốc (`nhom_06_bt_2.py`) | Code phiên bản mới | 
| ----- | ----- | ----- | 
| **Số dòng code** | \~180 dòng | \~75 dòng (giảm hơn một nửa) | 
| **Cấu trúc phụ trợ** | Phải tự viết lớp `ReduceNode` + hàm `parallel_for` + `left_holder` | Chỉ dùng mảng 1 chiều cơ bản + `ThreadPoolExecutor` | 
| **Thuật toán Scan** | Divide-and-Conquer (2 pha đệ quy + lưu cây) | Thu nhỏ kích thước (1 hàm đệ quy ngắn gọn) | 
| **Cú pháp nâng cao** | `__slots__`, `typing`, `annotations`, `assert`, `os.cpu_count` | Không dùng — chỉ dùng Python cơ bản | 
| **Khả năng viết tay trên giấy** | Rất khó nhớ, dễ sai dấu và nhầm tham số | Rất trực quan, dễ suy luận lại từng dòng | 

### Cách ghi nhớ thứ tự triển khai khi làm bài thi

Hãy nhớ theo câu thần chú **3 bước lớn — 3 bước nhỏ**:

* **Flatten (3 bước lớn):** **Đo** (`S`) $\rightarrow$ **Cộng dồn vị trí** (`offset`) $\rightarrow$ **Chép** (`B[off + j]`).

* **Prefix Sum (3 bước nhỏ):** **Gom cặp** (`B`) $\rightarrow$ **Đệ quy** (`C`) $\rightarrow$ **Tách lại chẵn/lẻ** (`Out`).

## 10. Hướng dẫn tư duy để tự viết code bằng giấy trong phòng thi

Khi ngồi trong phòng thi không có máy tính và không được xem code mẫu, hãy thực hiện đúng **7 bước tư duy** sau:

### Bước 1: Đọc đề bài — Xác định thông tin cốt lõi

* Gạch chân 3 từ khóa trong đề: **Tên bài toán** (*làm phẳng mảng 2 chiều / Flatten*), **yêu cầu song song** (*song song theo cách đã học*), **dữ liệu thử nghiệm & định dạng in** (*mảng* $1000 \times 1000$ *ngẫu nhiên, in `len(ketqua)`*).

### Bước 2: Xác định Đầu vào (Input) và Đầu ra (Output)

* **Input:** Mảng 2 chiều $A$ có $n$ hàng (mỗi hàng là 1 mảng 1 chiều).

* **Output:** Mảng 1 chiều $B$ có tổng độ dài $N = \sum \lvert A[i] \rvert$, giữ nguyên thứ tự phần tử.

### Bước 3: Nhận diện kiến thức lý thuyết cần dùng

* Tự hỏi: *"Bài toán này có cần ghi nhiều phần tử vào các vị trí liên tiếp trong mảng đích không?"*

* **Có!** $\rightarrow$ Liên hệ ngay tới **"Người bạn thân" Prefix Sum** (như lời nhắc ở Slide L4 trang 3: *"Prefix sum is our good friend!!!"*). Hễ bài toán song song nào cần biết **vị trí đích** trong mảng kết quả (như **Flatten**, **Filtering/Packing**, **Parallel Quicksort Partition**), chắc chắn phải dùng **Prefix Sum**!

### Bước 4: Chia bài toán thành các bước nhỏ độc lập

* Vẽ nhanh ra giấy nháp 3 hộp nối tiếp nhau:

  1. Biết độ dài từng hàng $\rightarrow$ mảng `S`.

  2. Biết chỗ bắt đầu từng hàng $\rightarrow$ mảng `offset` (Exclusive Prefix Sum của `S`).

  3. Đổ dữ liệu vào mảng đích `B` tại vị trí `offset[i] + j`.

### Bước 5: Chuyển từng bước thành mã giả nháp

* Nháp nhanh từng vòng lặp, ghi rõ vòng nào chạy song song (`par_for`), vòng nào phải đợi xong mới chạy bước tiếp theo.

### Bước 6: Chuyển mã giả thành code Python

* Áp dụng quy tắc chuyển đổi 1-1:

  * `par_for i = 0 to n - 1: <việc của i>` $\Longleftrightarrow$ Viết `def viec(i): ...` rồi gọi `list(executor.map(viec, range(n)))`.

  * Luôn nhớ kiểm tra **điều kiện dừng** (`if n == 0`, `if n == 1`) trước khi viết thân hàm.

### Bước 7: Tự kiểm tra và phát hiện lỗi trên giấy (Dry Run)

* Chọn ngay một bộ test **cực nhỏ và có số lẻ**, ví dụ: `A = [[10, 20], [30], [40, 50]]` ($n = 3$).

* Tự đóng vai máy tính, ghi giá trị các mảng ra lề giấy nháp:

  * `S = [2, 1, 2]`

  * `B_pair = [3]` $\rightarrow$ `C = [3]` $\rightarrow$ `inc = [2, 3, 5]`

  * `offset = [0, 2, 3]`, `total_size = 5`

  * `B = [10, 20, 30, 40, 50]`

* Kiểm tra đặc biệt 3 lỗi hay mất điểm nhất:

  1. Quên `list(...)` bọc ngoài `executor.map(...)`.

  2. Nhầm lẫn giữa Inclusive (`[2, 3, 5]`) và Exclusive (`[0, 2, 3]`) khiến ghi lệch mảng hoặc lỗi `IndexError`.

  3. Nhầm công thức chẵn/lẻ trong `prefix_sum` (luôn tự thử lại với `i = 1` và `i = 2` để kiểm chứng!).

### Khung tư duy & Mẫu code khung (Template) dùng lại cho các bài tương tự

Mô hình **"Đánh dấu/Đếm** $\rightarrow$ **Prefix Sum** $\rightarrow$ **Ghi vào vị trí đích"** dùng chung được cho cả **Flatten** lẫn **Filtering/Packing (L3, L4)**:

```
# MẪU KHUNG CHUNG CHO BÀI TOÁN GOM MẢNG SONG SONG (FLATTEN / FILTERING)
with ThreadPoolExecutor() as executor:
    # 1. Tính mảng đếm S (Flatten: S[i] = len(A[i]); Filtering: S[i] = 1 nếu thỏa điều kiện else 0)
    S = [0] * n
    def buoc_1(i):
        S[i] = ...
    list(executor.map(buoc_1, range(n)))

    # 2. Tính vị trí ghi bằng Exclusive Prefix Sum
    offset, total = scan_exclusive(S, executor)

    # 3. Cấp phát mảng B và ghi song song vào vị trí offset[i]
    B = [0] * total
    def buoc_3(i):
        # Flatten: chép cả hàng A[i] vào B[offset[i] + j]
        # Filtering: nếu S[i] == 1 thì gán B[offset[i]] = A[i]
        ...
    list(executor.map(buoc_3, range(n)))

```

## 11. Tổng hợp kiến thức, cú pháp và logic quan trọng cần ghi nhớ

### Kiến thức thuật toán

* **Inclusive Prefix Sum** (Tổng tiền tố bao gồm): $B[i] = A[0] + A[1] + \dots + A[i]$.

* **Exclusive Prefix Sum** (Tổng tiền tố loại trừ): $O[0] = 0$ và $O[i] = A[0] + A[1] + \dots + A[i-1]$ (tức là $O[i] = B[i-1]$ với $i \ge 1$).

* **Độ phức tạp (Work-Depth Model):**

  * Prefix Sum song song: Work $W = O(n)$, Depth $D = O(\log n)$.

  * Flatten song song: Work $W = O(N)$, Depth $D = O(\log N)$ với $N = \sum_{i=0}^{n-1} \lvert A[i] \rvert$.

  * Thời gian chạy trên $p$ bộ xử lý với bộ lập lịch tham lam (Greedy Scheduler): $T_p = O\left(\frac{W}{p} + D\right)$.

* **Nguyên tắc tránh Data Race (L5):** Hai luồng chạy song song không bao giờ được cùng truy cập vào 1 ô nhớ nếu có ít nhất 1 luồng thực hiện thao tác **Ghi (Write)**.

### Cú pháp Python cơ bản cần nhớ

* Tạo mảng $n$ phần tử khởi tạo bằng $0$: `S = [0] * n`

* Tạo mảng 2 chiều $1000 \times 1000$ ngẫu nhiên:
  `A = [[random.randint(0, 1000) for _ in range(1000)] for _ in range(1000)]`

* Chia lấy phần nguyên: `n // 2` (tuyệt đối không dùng `n / 2` làm chỉ số mảng).

* Chạy vòng lặp song song với `ThreadPoolExecutor`:

  ```
  from concurrent.futures import ThreadPoolExecutor
  with ThreadPoolExecutor() as executor:
      list(executor.map(ten_ham, range(n)))
  
  ```

## 12. Câu hỏi tự kiểm tra khả năng hiểu và vận dụng

Hãy tự trả lời các câu hỏi sau trên giấy trước khi xem gợi ý:

1. **Hiểu bản chất:** Trong thuật toán Flatten, nếu ở Bước 2 ta dùng **Inclusive Prefix Sum** thay vì **Exclusive Prefix Sum** (mà không đổi công thức ở Bước 3 là `B[off + j] = A[i][j]`), chuyện gì sẽ xảy ra khi chạy code?

   * *Gợi ý:* Hàng $0$ sẽ bắt đầu ghi từ vị trí `S[0]` thay vì `0` (bỏ trống đầu mảng `B`), và đến hàng cuối cùng `off + j` sẽ vượt quá kích thước mảng `B`, gây lỗi tràn chỉ số (`IndexError`).

2. **Tư duy song song & Data Race:** Tại sao Bước 3 của thuật toán Flatten (`B[off + j] = A[i][j]`) có thể chạy song song trên tất cả các hàng mà không cần dùng khóa (Lock) hay các lệnh nguyên tử (CAS/FAA)?

   * *Gợi ý:* Vì mảng `offset` đảm bảo vùng chỉ số $[\text{offset}[i],\ \text{offset}[i] + S[i] - 1]$ của từng hàng $i$ là đôi một rời nhau. Mỗi ô trong `B` chỉ được ghi bởi duy nhất một luồng $\rightarrow$ hoàn toàn không xảy ra Data Race.

3. **Phát hiện lỗi (Debug trên giấy):** Một sinh viên viết hàm `prefix_sum` như sau:

   ```
   if i % 2 == 1:
       Out[i] = C[i // 2 - 1] + arr[i]
   else:
       Out[i] = C[i // 2]
   
   ```

   Hãy chạy thử bằng tay với `arr = [1, 2, 3, 4]` để chỉ ra lỗi sai ở đâu và sửa lại cho đúng.

   * *Gợi ý:* Với `i = 1`, `C[1 // 2 - 1] = C[-1]` sẽ lấy phần tử cuối cùng của `C` là `10` cộng `2` thành `12` (sai hoàn toàn, đúng phải là `3`). Nguyên nhân là bị đảo ngược 2 nhánh `if` và `else`.

4. **Hiểu về độ phức tạp Work-Depth:** Nếu một bạn giữ nguyên Bước 1 và Bước 3 chạy song song, nhưng ở Bước 2 lại tính `offset` bằng vòng lặp `for` tuần tự (`offset[i] = offset[i-1] + S[i-1]`), thì Work và Depth của thuật toán Flatten sẽ thay đổi thành bao nhiêu? (Giả sử mảng có $n$ hàng và tổng $N$ phần tử).

   * *Gợi ý:* Work vẫn là $O(N)$, nhưng Depth sẽ tăng từ $O(\log N)$ lên $O(n + \log N) = O(n)$ (vì Bước 2 có chuỗi phụ thuộc dài $n$). Khi $n$ lớn, tính song song giảm đi rất mạnh.

5. **Vận dụng sang bài toán mới:** Từ mẫu code khung ở Mục 10, hãy mô tả cách thay đổi Bước 1 và Bước 3 để biến thuật toán **Flatten** thành thuật toán **Parallel Filtering** (lọc tất cả các số lẻ trong mảng 1 chiều `A` sang mảng `B`).

   * *Gợi ý:* Bước 1: gán `S[i] = 1` nếu `A[i] % 2 != 0`, ngược lại gán `0`. Bước 2: gọi `offset, total = scan_exclusive(S, executor)`. Bước 3: nếu `S[i] == 1` thì gán `B[offset[i]] = A[i]`.