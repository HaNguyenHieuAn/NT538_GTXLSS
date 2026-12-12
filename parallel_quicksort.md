# PHÂN TÍCH, ĐỐI CHIẾU LÝ THUYẾT VÀ ĐƠN GIẢN HÓA THUẬT TOÁN PARALLEL QUICKSORT

---

## 1. Tổng quan bài toán và mục tiêu của code

### Yêu cầu đề bài (Bài tập quá trình 04)
- **Đầu vào (Input):** Một mảng $A$ gồm $n = 10000$ số nguyên được sinh ngẫu nhiên.
- **Yêu cầu xử lý:** Hiện thực thuật toán **Quick Sort song song (Parallel Quicksort)** theo đúng phương pháp đã học trên lớp.
- **Đầu ra (Output):** Mảng kết quả đã được sắp xếp theo thứ tự tăng dần; chương trình in ra lần lượt 3 giá trị:
  1. Kích thước của mảng kết quả (`len(ketqua)`).
  2. Phần tử đầu tiên (nhỏ nhất).
  3. Phần tử cuối cùng (lớn nhất).

### Mục tiêu của đoạn code gốc (`nhom_06_bt_4.py`)
Đoạn code do AI Agent tạo ra nhằm giải quyết trọn vẹn bài toán trên bằng ngôn ngữ Python, đạt được các mục tiêu kỹ thuật của môn học:
1. Sắp xếp đúng mảng $10000$ phần tử ngẫu nhiên (kể cả khi có nhiều phần tử trùng giá trị).
2. Thực hiện **song song hóa cả bước phân hoạch (Partition) lẫn bước gọi đệ quy**, đạt độ phức tạp lý thuyết trong mô hình Work-Depth:
   - Tổng khối lượng công việc: $W(n) = O(n \log n)$ (kỳ vọng và với xác suất cao - w.h.p.).
   - Độ sâu tính toán: $D(n) = O(\log^2 n)$.
3. Đảm bảo **không có tranh chấp dữ liệu (race-free)** khi nhiều luồng (threads) chạy đồng thời.

---

## 2. Kiến thức lý thuyết trong slide được áp dụng

### 2.1. Bảng đối chiếu chi tiết giữa Slide lý thuyết và Code gốc

| Slide bài giảng | Kiến thức / Công thức / Nguyên lý trong slide | Đoạn code tương ứng trong `nhom_06_bt_4.py` |
| :--- | :--- | :--- |
| **L1 (Slides 20–28)** | **Mô hình Work-Depth** ($W$, $D$, thời gian chạy $T_p = O(W/p + D)$) và **Reduce chia để trị** ($W = O(n)$, $D = O(\log n)$). | Hàm `_reduce_pair_tree(...)` tính tổng mảng cờ theo kiểu chia đôi đệ quy. |
| **L2 (Slides 9–10)** | **Prefix Sum (Scan) theo Divide-and-Conquer**: gồm 2 pha — pha Up-sweep gọi `reduce` và lưu cây Reduce; pha Down-sweep gọi `scan_r` truyền `offset` sang trái và `offset + leftSum` sang phải ($W = O(n)$, $D = O(\log n)$). | Lớp `ReducePairNode` (lưu cây Reduce), hàm `_reduce_pair_tree` (Up-sweep) và hàm `_scan_exclusive_pair_r` (Down-sweep). |
| **L2 (Slides 23–28)** | **Mô hình Fork-Join song song (Binary Forking)**: một luồng cha tách (fork) luồng con chạy song song, sau đó chờ đồng bộ (join) mới chạy tiếp. | Khối tạo luồng `threading.Thread(...)`, gọi `.start()` (Fork) và `.join()` (Join) xuất hiện trong `parallel_for`, `_reduce_pair_tree`, `_scan_exclusive_pair_r`, `_parallel_quicksort_inplace`, `_parallel_quicksort_into`. |
| **L3 (Slides 17–20)** | **Master Theorem** & quy tắc tính $W, D$ cho khối tuần tự / song song; **Exclusive Prefix Sum** dùng để tính chỉ số đích (Flatten). | Phân tích độ phức tạp ở phần docstring đầu file và cách tính chỉ số đích `start + scan_less[i]` trong `parallel_partition`. |
| **L3 (Slides 35–37) & L4 (Slides 18–19)** | **Parallel Filtering / Packing**: tạo mảng cờ 0/1 theo điều kiện $f(x)$, tính Prefix Sum của mảng cờ để biết chính xác vị trí ghi từng phần tử vào mảng đích $B$. | Toàn bộ hàm `parallel_partition(...)`: Bước 1 (`mark_flags`), Bước 2 (Scan), Bước 3 (`scatter`). |
| **L4 (Slide 13 & Slides 15–17)** | **Parallel Quicksort**: chọn `pivot` ngẫu nhiên đều để kỳ vọng độ sâu đệ quy là $O(\log n)$; bắt buộc phải phân hoạch song song để tránh $D(n) = O(n)$; sau đó đệ quy song song 2 nhánh trái/phải. | `pivot = arr[random.randint(start, end - 1)]`, gọi `parallel_partition`, sau đó Fork-Join 2 nhánh con trong `_parallel_quicksort_inplace` và `_parallel_quicksort_into`. |
| **L4 (Slides 20–21)** | **Tối ưu phân hoạch chỉ dùng 1 lượt Scan**: từ `scan1` (tổng tiền tố của bit 1), suy ra ngay `scan2[i] = i - scan1[i]` (tổng tiền tố của bit 0) mà không cần chạy Scan lần hai. | Dòng `scan_gt = (i - start) - scan_less[i] - scan_eq[i]` trong hàm `scatter` (tổng quát hóa cho 3 nhóm phần tử). |
| **L5 (Slides 7–15)** | **Tránh Determinacy Race (Race-Free)**: hai luồng song song không được cùng ghi vào một ô nhớ. Các vòng lặp `parallel_for` và 2 nhánh đệ quy phải thao tác trên các vùng nhớ độc lập. | Đọc từ `src` và ghi sang `dst` ở các chỉ số tách biệt nhau; mỗi luồng con xử lý đoạn `[start, mid)` và `[mid, end)` không giao nhau. |

### 2.2. Tại sao Agent chọn cách tiếp cận này thay vì cách khác?
1. **Tại sao chọn Scan Divide-and-Conquer (L2 Slide 9–10) thay vì Scan thu nhỏ kích thước một nửa (L2 Slide 13)?**
   - Cách thu nhỏ kích thước (`In[2i] + In[2i+1]`) xử lý rất rắc rối khi kích thước mảng $n$ không phải là lũy thừa của $2$ (đặc biệt mảng con trong Quicksort có kích thước bất kỳ: chẵn, lẻ, số nguyên tố...). Ngược lại, cách Divide-and-Conquer chia đôi đoạn `[s, t)` bằng `mid = (s + t) // 2` hoạt động trơn tru với **mọi kích thước $n$**.
2. **Tại sao phân hoạch thành 3 vùng (`< pivot`, `== pivot`, `> pivot`) thay vì 2 vùng (`< pivot`, `>= pivot`) như minh họa đơn giản trong slide?**
   - Trong mảng $10000$ số nguyên ngẫu nhiên trong $[0, 100000]$, chắc chắn có nhiều số bị trùng nhau. Nếu chỉ tách thành 2 vùng `< pivot` và `>= pivot` mà không loại bỏ phần tử `pivot` ra khỏi đệ quy, trường hợp toàn bộ mảng con bằng nhau (ví dụ `[5, 5, 5]`) sẽ làm một bên rỗng và bên kia vẫn còn nguyên `[5, 5, 5]` $\implies$ **đệ quy vô hạn (tràn bộ nhớ Stack)**. Tách thành 3 vùng giúp mọi phần tử `== pivot` nằm yên đúng vị trí cuối cùng và không bao giờ cần sắp xếp lại nữa.

### 2.3. Kiểm tra mức độ bám sát slide & Các kiến thức NGOÀI slide
- **Mức độ bám sát:** Ý tưởng cốt lõi (Parallel Quicksort = Random Pivot + Parallel Partition dùng Filter/Scan + Fork-Join đệ quy + Race-free) **bám sát 100%** nội dung các slide L1–L5.
- **Các kỹ thuật NGOÀI slide mà Agent đã tự thêm vào (cần chú ý):**
  1. **Ngưỡng hạt mịn (Granularity / Coarsening Threshold)** (`sort_threshold`, `partition_threshold`, `os.cpu_count()`): Trong slide lý thuyết, thuật toán chia nhỏ tới tận $n = 1$. Nhưng ngoài thực tế (nhất là trong Python), tạo hàng chục nghìn `Thread` sẽ rất chậm hoặc bị hệ điều hành từ chối. Do đó Agent dừng tạo luồng khi đoạn nhỏ hơn ngưỡng và chuyển sang chạy tuần tự.
  2. **Kỹ thuật Double Buffering / Đệ quy tương hỗ (Ping-pong recursion)**: Hai hàm `_parallel_quicksort_inplace` và `_parallel_quicksort_into` gọi qua lại lẫn nhau, đảo vai trò mảng nguồn `src` và mảng đích `dst` ở mỗi tầng đệ quy để đỡ phải copy mảng `buf` ngược về `arr`. Slide **không yêu cầu** kỹ thuật phức tạp này.
  3. **Thuật toán Dutch National Flag (phân hoạch 3 vùng tại chỗ) & Khử đệ quy đuôi** trong `_sequential_quicksort`: Slide L4 chỉ dạy Quicksort tuần tự cơ bản (2 con trỏ `i, j`), không dạy biến thể 3 con trỏ `lo, lt, i, gt, hi` và tối ưu ngăn xếp.
  4. **Các cú pháp Python nâng cao**: `from __future__ import annotations`, `typing.Callable`, `__slots__`, hàm lồng hàm (closure), kỹ thuật `left_holder = [None]` để lấy kết quả từ `Thread`, câu lệnh `assert`.

---

## 3. Phân tích ý tưởng và tư duy xây dựng thuật toán

### 3.1. Bài toán cần giải quyết
Cho mảng $A$ kích thước $n$ chưa có thứ tự. Ta cần sắp xếp $A$ tăng dần sao cho nhiều bộ xử lý (CPU core) có thể cùng làm việc để giảm thời gian chạy, đạt Work $O(n \log n)$ và Depth $O(\log^2 n)$.

### 3.2. Quá trình tư duy từ đề bài đến ý tưởng thuật toán

**Bước tư duy 1: Nhớ lại Quicksort tuần tự (L4 - Slide 11)**
- Chọn 1 phần tử làm chốt (`pivot`).
- Gom các phần tử nhỏ hơn `pivot` sang trái, lớn hơn `pivot` sang phải (gọi là bước **Partition**).
- Đệ quy sắp xếp nửa trái và nửa phải.

**Bước tư duy 2: Thử song song hóa đơn giản — và phát hiện "nút thắt cổ chai" (L4 - Slide 17)**
- Nếu ta chỉ cho 2 lời gọi đệ quy `Quicksort(trái)` và `Quicksort(phải)` chạy song song, còn bước `Partition` vẫn dùng vòng lặp tuần tự $O(n)$ thì sao?
- Ta có hệ thức truy hồi cho độ sâu (Depth):
  $$D(n) = D\left(\frac{n}{2}\right) + O(n) = O(n)$$
- **Kết luận:** Độ sâu vẫn là $O(n)$ (tuyến tính)! Dù có 1000 CPU thì tốc độ vẫn bị kẹt ở bước Partition đầu tiên. Do đó, **bắt buộc phải song song hóa bước Partition**.

**Bước tư duy 3: Làm sao phân hoạch (Partition) song song mà không bị tranh chấp (Data Race)?**
- Trong Quicksort tuần tự, ta dùng 1 biến đếm `pos` tăng dần mỗi khi gặp phần tử `< pivot`. Nhưng nếu nhiều luồng cùng tăng biến `pos` song song, sẽ xảy ra **Data Race** (hai luồng cùng đọc `pos = 3` và cùng ghi đè vào `B[3]`).
- **Ý tưởng đột phá từ L3 & L4 (Parallel Filter / Packing):**
  - Nếu mỗi phần tử `A[i]` **tự biết trước có bao nhiêu phần tử `< pivot` đứng trước nó**, thì số đếm đó chính là **vị trí đích duy nhất** của `A[i]` trong mảng kết quả!
  - Công cụ để đếm "có bao nhiêu phần tử thỏa mãn đứng trước vị trí $i$" chính là **Exclusive Prefix Sum (Scan)** trên mảng cờ $0/1$ (`flag`)!
  - Ví dụ: `flag = [0, 1, 0, 1, 1]` $\xrightarrow{\text{Exclusive Scan}}$ `ps = [0, 0, 1, 1, 2]`.
    - Ở $i=1$ (`flag[1]=1`), có $0$ số đứng trước $\implies$ ghi vào `B[0]`.
    - Ở $i=3$ (`flag[3]=1`), có $1$ số đứng trước $\implies$ ghi vào `B[1]`.
    - Ở $i=4$ (`flag[4]=1`), có $2$ số đứng trước $\implies$ ghi vào `B[2]`.
  - Mọi luồng có thể ghi vào `B[ps[i]]` **cùng một lúc** mà không bao giờ đụng nhau!

**Bước tư duy 4: Làm sao tính Prefix Sum song song trong $O(\log n)$ depth? (L2 - Slides 9–10)**
- Dùng chia để trị 2 pha:
  - **Pha 1 (Up-sweep / Reduce tree):** Chia đôi mảng liên tục để tính tổng của từng đoạn con và lưu vào một cây nhị phân.
  - **Pha 2 (Down-sweep / Scan):** Đi từ gốc cây xuống lá. Nếu tổng tất cả các phần tử đứng trước đoạn hiện tại là `offset`:
    - Nửa trái sẽ có cùng `offset`.
    - Nửa phải sẽ có `offset + tổng_nửa_trái` (lấy sẵn từ cây Reduce ở Pha 1!).
    - Xuống đến lá (1 phần tử), gán `ps[i] = offset`.

**Bước tư duy 5: Ghép nối hoàn chỉnh thành Parallel Quicksort**
- Chọn `pivot` ngẫu nhiên đều $\to$ Phân hoạch song song bằng Filter/Scan ($W = O(n), D = O(\log n)$) $\to$ Fork-Join sắp xếp song song nửa trái và nửa phải.
- Do chọn `pivot` ngẫu nhiên, kỳ vọng số tầng đệ quy là $O(\log n)$ $\implies$ Tổng Work $O(n \log n)$, Tổng Depth $O(\log n) \times O(\log n) = O(\log^2 n)$.

### 3.3. Tại sao phải thực hiện từng bước? Nếu bỏ qua thì điều gì xảy ra?

| Bước trong thuật toán | Điều gì xảy ra nếu bỏ qua hoặc làm sai? |
| :--- | :--- |
| **Chọn `pivot` ngẫu nhiên** | Nếu luôn chọn phần tử đầu tiên `A[0]`, gặp mảng đã sắp xếp sẵn thì độ sâu đệ quy tăng lên $O(n)$ và Work thành $O(n^2)$ (rất chậm, có thể tràn stack). |
| **Tách riêng phần tử `== pivot`** | Khi mảng có nhiều phần tử trùng giá trị (hoặc tất cả bằng nhau), phân hoạch 2 vùng không loại `pivot` sẽ gây **đệ quy vô hạn**. |
| **Tính Prefix Sum song song** | Nếu tính Prefix Sum bằng vòng lặp `for` tuần tự, độ sâu mỗi bước Partition thành $O(n)$, phá hỏng tính song song ($D(n) = O(n)$). |
| **Dùng mảng đích riêng `B` (hoặc `dst`)** | Nếu vừa đọc vừa ghi trực tiếp lên cùng mảng `A` song song, luồng này sẽ ghi đè dữ liệu mà luồng khác chưa kịp đọc $\implies$ **Read/Write Race**, làm hỏng kết quả. |
| **Gọi `join()` sau mỗi lần `fork`** | Luồng cha chạy tiếp trước khi luồng con tính xong $\implies$ sử dụng dữ liệu chưa hoàn thiện (rác hoặc số 0), kết quả sai hoàn toàn. |

### 3.4. Mối liên hệ giữa Đầu vào – Quá trình xử lý – Đầu ra
- **Đầu vào:** Mảng $A$ kích thước $n$ (chưa có thứ tự).
- **Xử lý lặp (đệ quy):**
  $$A \xrightarrow{\text{Đánh dấu cờ}} \text{Flag} \xrightarrow{\text{Exclusive Scan}} \text{Chỉ số đích } ps \xrightarrow{\text{Ghi song song (Pack)}} (\text{Trái}, \text{Bằng}, \text{Phải}) \xrightarrow{\text{Fork-Join Đệ quy}} (\text{Trái đã sắp}, \text{Bằng}, \text{Phải đã sắp})$$
- **Đầu ra:** Mảng kết quả ghép nối 3 vùng đã sắp xếp theo đúng thứ tự tăng dần, giữ nguyên kích thước $n$.

---

## 4. Mã giả và giải thích mã giả

Dưới đây là mã giả thể hiện đúng bản chất thuật toán theo slide (không phụ thuộc vào cú pháp ngôn ngữ lập trình nào).

### 4.1. Mã giả thuật toán Exclusive Prefix Sum (Scan chia để trị)

```text
HÀM XayCayTong(Flag, Cay, nut, s, t):
    NẾU s == t THÌ
        Cay[nut] = Flag[s]
        KẾT THÚC
    mid = (s + t) chia lấy phần nguyên cho 2
    CHẠY SONG SONG (Fork-Join):
        XayCayTong(Flag, Cay, 2 * nut, s, mid)           // Tính tổng nửa trái
        XayCayTong(Flag, Cay, 2 * nut + 1, mid + 1, t)   // Tính tổng nửa phải
    CHỜ CẢ HAI XONG (Join)
    Cay[nut] = Cay[2 * nut] + Cay[2 * nut + 1]

HÀM TruyenOffset(PS, Cay, nut, s, t, offset):
    NẾU s == t THÌ
        PS[s] = offset          // Tổng các phần tử đứng trước vị trí s
        KẾT THÚC
    mid = (s + t) chia lấy phần nguyên cho 2
    tongTrai = Cay[2 * nut]
    CHẠY SONG SONG (Fork-Join):
        TruyenOffset(PS, Cay, 2 * nut, s, mid, offset)
        TruyenOffset(PS, Cay, 2 * nut + 1, mid + 1, t, offset + tongTrai)
    CHỜ CẢ HAI XONG (Join)

HÀM TinhTongTienToDocQuyen(Flag, n):
    Khởi tạo mảng Cay và mảng kết quả PS
    Gọi XayCayTong(Flag, Cay, 1, 0, n - 1)
    Gọi TruyenOffset(PS, Cay, 1, 0, n - 1, 0)
    TRẢ VỀ (PS, tongTatCa = Cay[1])
```

- **Giải thích:**
  - `XayCayTong` (Up-sweep) đi từ dưới lên: mỗi nút cha lưu tổng của 2 nút con. Nút gốc `Cay[1]` chứa tổng toàn bộ mảng `Flag`.
  - `TruyenOffset` (Down-sweep) đi từ trên xuống: ban đầu ở gốc `offset = 0` (không có gì đứng trước toàn mảng). Nửa trái nhận nguyên `offset`; nửa phải nhận `offset + tongTrai` vì toàn bộ nửa trái đứng trước nó.

### 4.2. Mã giả thuật toán Parallel Filter / Packing

```text
HÀM LocSongSong(A, Flag, n):
    (PS, tongSoPhanTu) = TinhTongTienToDocQuyen(Flag, n)
    Tạo mảng kết quả B có kích thước tongSoPhanTu
    VỚI MỌI i từ 0 đến n - 1 CHẠY SONG SONG (parallel_for):
        NẾU Flag[i] == 1 THÌ
            B[PS[i]] = A[i]
    TRẢ VỀ B
```

- **Giải thích:**
  - Biết ngay kích thước mảng đích `B` là `tongSoPhanTu`.
  - Mỗi phần tử thỏa mãn (`Flag[i] == 1`) tự nhảy thẳng tới ô `B[PS[i]]` một cách độc lập, không xung đột với các phần tử khác.

### 4.3. Mã giả thuật toán Parallel Quicksort

```text
HÀM QuickSortSongSong(A, n):
    NẾU n <= 1 THÌ
        TRẢ VỀ A

    // Bước 1: Chọn chốt ngẫu nhiên
    pivot = một phần tử ngẫu nhiên trong A

    // Bước 2: Đánh dấu cờ song song cho 3 nhóm
    Khởi tạo 3 mảng FlagNho, FlagBang, FlagLon kích thước n (toàn số 0)
    VỚI MỌI i từ 0 đến n - 1 CHẠY SONG SONG (parallel_for):
        NẾU A[i] < pivot THÌ FlagNho[i] = 1
        NGƯỢC LẠI NẾU A[i] == pivot THÌ FlagBang[i] = 1
        NGƯỢC LẠI FlagLon[i] = 1

    // Bước 3: Phân hoạch song song bằng LocSongSong
    Trai = LocSongSong(A, FlagNho, n)
    Bang = LocSongSong(A, FlagBang, n)
    Phai = LocSongSong(A, FlagLon, n)

    // Bước 4: Đệ quy sắp xếp song song 2 mảng con
    CHẠY SONG SONG (Fork-Join):
        TraiDaSap = QuickSortSongSong(Trai, kích thước của Trai)
        PhaiDaSap = QuickSortSongSong(Phai, kích thước của Phai)
    CHỜ CẢ HAI XONG (Join)

    // Bước 5: Ghép kết quả
    TRẢ VỀ ghép nối (TraiDaSap + Bang + PhaiDaSap)
```

---

## 5. Phân tích nguyên lý hoạt động của code gốc (`nhom_06_bt_4.py`)

### 5.1. Luồng thực thi tổng thể từ đầu đến cuối
1. Khối `if __name__ == "__main__":` tạo mảng `A` gồm $10000$ số nguyên ngẫu nhiên từ $0$ đến $100000$, rồi gọi `parallel_quicksort(A)`.
2. Hàm `parallel_quicksort(A)` tính ngưỡng dừng tạo luồng dựa trên số nhân CPU (`os.cpu_count()`), sau đó cấp phát trước **4 mảng dùng chung** có cùng kích thước $n$:
   - `result = list(A)`: bản sao của mảng đầu vào (sẽ chứa kết quả cuối cùng).
   - `buf = [0] * n`: mảng đệm phụ dùng để ghi kết quả phân hoạch.
   - `scan_less = [0] * n` và `scan_eq = [0] * n`: hai mảng vừa dùng để lưu cờ (0/1), vừa bị ghi đè trực tiếp thành mảng Exclusive Prefix Sum.
3. Gọi `_parallel_quicksort_inplace(result, buf, ..., 0, n, ...)`.
4. Từ đây, chương trình chạy **đệ quy tương hỗ (ping-pong)** giữa hai hàm:
   - `_parallel_quicksort_inplace` phân hoạch dữ liệu từ `arr` $\to$ `buf`, điền các phần tử `== pivot` vào `arr`, rồi gọi song song `_parallel_quicksort_into` trên 2 đoạn con `[start, mid_left)` và `[mid_right, end)`.
   - `_parallel_quicksort_into` phân hoạch dữ liệu từ `src` (chính là `buf` ở tầng trên) $\to$ `dst` (chính là `arr` ở tầng trên), lúc này các phần tử `== pivot` đã nằm sẵn đúng vị trí trong `dst`, rồi gọi ngược lại `_parallel_quicksort_inplace` trên 2 đoạn con!
5. Khi một đoạn con có kích thước $\le$ `sort_threshold`, nó dừng tạo luồng và gọi `_sequential_quicksort` (sắp xếp tuần tự tại chỗ).
6. Khi toàn bộ các luồng đã `join()` xong, `parallel_quicksort` trả về mảng `result` đã sắp xếp, và `main` in ra `len(ketqua)`, `ketqua[0]`, `ketqua[-1]`.

### 5.2. Cách tổ chức dữ liệu và cơ chế song song
- **Mảng dùng chung theo đoạn nửa mở `[start, end)`:** Thay vì cắt mảng tạo mảng mới (`A[start:end]`), code gốc truyền nguyên mảng lớn kèm 2 chỉ số `start` (bao gồm) và `end` (không bao gồm). Vì mọi cặp luồng con đều làm việc trên 2 đoạn rời nhau (`[start, mid_left)` và `[mid_right, end)`), nên dù dùng chung 4 mảng lớn vẫn **hoàn toàn không có Data Race**.
- **Cây `ReducePairNode`:** Là cấu trúc cây nhị phân lưu đồng thời 2 tổng (`less_total`, `eq_total`) cho mỗi đoạn con, giúp chỉ cần duyệt cây **1 lần** thay vì xây 2 cây riêng biệt.
- **Mẹo `parallel_for` dùng `threading.Thread`:** Chia đôi đoạn `[start, end)` theo kiểu binary Fork-Join. Luồng con nhận nửa trái, **luồng hiện tại tự làm nửa phải** (tiết kiệm được 1 luồng!), sau đó gọi `t_left.join()`.

### 5.3. Mô phỏng chạy tay từng bước (Dry Run) trên ví dụ cụ thể
Giả sử mảng đầu vào là `A = [6, 2, 9, 4, 6, 1]` ($n = 6$), giả sử ngưỡng `threshold = 1` để thấy rõ bước song song, và lần đầu chọn được `pivot = 6`.

**Trạng thái ban đầu:**
- `arr = [6, 2, 9, 4, 6, 1]` (chỉ số `0..5`), `buf = [0, 0, 0, 0, 0, 0]`
- Gọi `_parallel_quicksort_inplace(arr, buf, ..., start=0, end=6)`

**Bên trong `parallel_partition(src=arr, dst=buf, ..., start=0, end=6, pivot=6)`:**

1. **Bước 1 (`mark_flags` song song trên `[0, 6)`):**
   - `i=0 (6 == 6)`: `scan_less[0]=0, scan_eq[0]=1`
   - `i=1 (2 < 6)`: `scan_less[1]=1, scan_eq[1]=0`
   - `i=2 (9 > 6)`: `scan_less[2]=0, scan_eq[2]=0`
   - `i=3 (4 < 6)`: `scan_less[3]=1, scan_eq[3]=0`
   - `i=4 (6 == 6)`: `scan_less[4]=0, scan_eq[4]=1`
   - `i=5 (1 < 6)`: `scan_less[5]=1, scan_eq[5]=0`
   - Kết quả:
     - `scan_less = [0, 1, 0, 1, 0, 1]`
     - `scan_eq   = [1, 0, 0, 0, 1, 0]`

2. **Bước 2a (`_reduce_pair_tree` - Up-sweep):**
   - Nửa trái `[0, 3)`: `less_sum = 0+1+0 = 1`, `eq_sum = 1+0+0 = 1` $\to$ `Node(1, 1)`
   - Nửa phải `[3, 6)`: `less_sum = 1+0+1 = 2`, `eq_sum = 0+1+0 = 1` $\to$ `Node(2, 1)`
   - Gốc `[0, 6)`: `root = Node(1+2=3, 1+1=2)`.
   - Suy ra: `total_less = 3`, `total_eq = 2`.

3. **Bước 2b (`_scan_exclusive_pair_r` - Down-sweep):**
   - Nửa trái `[0, 3)` nhận `prefix = (0, 0)` $\implies$ biến đổi thành:
     - `scan_less[0:3] = [0, 0, 1]`
     - `scan_eq[0:3]   = [0, 1, 1]`
   - Nửa phải `[3, 6)` nhận `prefix = (0+1, 0+1) = (1, 1)` $\implies$ biến đổi thành:
     - `scan_less[3:6] = [1, 2, 2]`
     - `scan_eq[3:6]   = [1, 1, 2]`
   - Toàn mảng sau Scan:
     - `scan_less = [0, 0, 1, 1, 2, 2]`
     - `scan_eq   = [0, 1, 1, 1, 1, 2]`
   - Tính mốc ranh giới:
     - `mid_left = 0 + 3 = 3`
     - `mid_right = 3 + 2 = 5`

4. **Bước 3 (`scatter` ghi song song vào `buf`):**
   - `i=0 (val=6 == 6)` $\to$ `buf[3 + scan_eq[0]] = buf[3 + 0] = 6`
   - `i=1 (val=2 < 6)`  $\to$ `buf[0 + scan_less[1]] = buf[0 + 0] = 2`
   - `i=2 (val=9 > 6)`  $\to$ `scan_gt = (2 - 0) - 1 - 1 = 0` $\to$ `buf[5 + 0] = 9`
   - `i=3 (val=4 < 6)`  $\to$ `buf[0 + scan_less[3]] = buf[0 + 1] = 4`
   - `i=4 (val=6 == 6)` $\to$ `buf[3 + scan_eq[4]] = buf[3 + 1] = 6`
   - `i=5 (val=1 < 6)`  $\to$ `buf[0 + scan_less[5]] = buf[0 + 2] = 1`
   - Kết quả `buf = [2, 4, 1, 6, 6, 9]`, trả về `(mid_left=3, mid_right=5)`.

5. **Quay lại `_parallel_quicksort_inplace`:**
   - Điền `pivot = 6` vào `arr[3:5]` $\implies$ `arr = [?, ?, ?, 6, 6, ?]`.
   - Fork-Join gọi song song:
     - Nhánh trái: `_parallel_quicksort_into(src=buf, dst=arr, ..., 0, 3)` để sắp `[2, 4, 1]` và ghi vào `arr[0:3]` $\implies$ `arr[0:3] = [1, 2, 4]`.
     - Nhánh phải: `_parallel_quicksort_into(src=buf, dst=arr, ..., 5, 6)` thấy `n == 1` nên gán thẳng `arr[5] = buf[5] = 9`.
   - **Kết quả cuối cùng:** `arr = [1, 2, 4, 6, 6, 9]`!

---

## 6. Phân tích chi tiết từng hàm và từng dòng lệnh (của code gốc)

### 6.1. `class ReducePairNode` (dòng 35–48)
- **Mục đích:** Định nghĩa một nút trên cây nhị phân Reduce, lưu đồng thời tổng phần tử `< pivot` (`less_total`) và tổng phần tử `== pivot` (`eq_total`) của một đoạn `[s, t)`, cùng con trỏ `left`, `right` tới 2 nút con.
- **Tại sao cần:** Để pha Down-sweep có thể tra cứu nhanh tổng của nửa trái (`node.left.less_total`, `node.left.eq_total`) mà không cần tính lại.
- **Chi tiết dòng lệnh:**
  - `__slots__ = ("less_total", "eq_total", "left", "right")`: Cú pháp tối ưu bộ nhớ của Python (không tạo `__dict__` cho từng đối tượng nút). Nếu bỏ dòng này, chương trình **vẫn chạy đúng hoàn toàn**, chỉ tốn thêm chút RAM.
  - `left: ReducePairNode | None = None`: Mặc định là `None` cho nút lá.

### 6.2. Hàm `parallel_for(start, end, body, threshold)` (dòng 51–68)
- **Mục đích:** Mô phỏng lệnh `parallel_for` trong slide bằng kỹ thuật Binary Fork-Join trên đoạn nửa mở `[start, end)`.
- **Đầu vào:** `start`, `end` (biên đoạn), `body` (hàm xử lý cho từng chỉ số `idx`), `threshold` (ngưỡng dừng chia luồng). **Đầu ra:** `None` (tác động trực tiếp lên mảng ngoài).
- **Nơi gọi:** Được gọi trong `parallel_partition` (cho `mark_flags`, `scatter`) và `_parallel_quicksort_inplace` (cho `fill_pivot`).
- **Chi tiết dòng lệnh:**
  - `if start >= end: return`: Chặn đoạn rỗng (tránh lỗi hoặc chia vô hạn).
  - `if end - start <= threshold: for idx in range(start, end): body(idx); return`: Khi đoạn đủ nhỏ, chạy vòng `for` tuần tự bình thường.
  - `mid = (start + end) // 2`: Chia đôi đoạn.
  - `t_left = threading.Thread(...); t_left.start()`: **Fork** — tạo luồng mới chạy nửa trái `[start, mid)`.
  - `parallel_for(mid, end, body, threshold)`: Luồng hiện tại tự chạy nửa phải `[mid, end)`.
  - `t_left.join()`: **Join** — đợi luồng trái hoàn thành rồi mới thoát hàm.
- **Lỗi sinh viên thường mắc:**
  - Đặt `t_left.join()` **trước** lời gọi đệ quy nửa phải $\implies$ luồng hiện tại đứng chờ luồng trái xong rồi mới chạy nửa phải, biến chương trình thành **chạy tuần tự 100%**!

### 6.3. Hàm `_reduce_pair_tree(flag_less, flag_eq, s, t, threshold)` (dòng 71–107)
- **Mục đích:** Pha Up-sweep của Scan — tính tổng 2 mảng cờ trên `[s, t)` song song và dựng cây `ReducePairNode`.
- **Đầu vào:** 2 mảng cờ, biên `s, t`, `threshold`. **Đầu ra:** Nút gốc `ReducePairNode` của đoạn `[s, t)`.
- **Chi tiết dòng lệnh:**
  - Nếu `t - s <= threshold`: cộng dồn tuần tự bằng `for i in range(s, t)` rồi trả về nút lá (không có `left, right`).
  - `left_holder: list[ReducePairNode | None] = [None]` và hàm lồng `compute_left()`: Vì `threading.Thread` trong Python **không trả về giá trị** (return value) khi `join()`, Agent dùng một list 1 phần tử để hứng kết quả từ luồng trái.
  - `assert left_node is not None`: Khẳng định với trình kiểm tra kiểu dữ liệu rằng luồng trái đã ghi kết quả xong.
  - Trả về nút cha có tổng bằng tổng 2 nút con.
- **Nếu bỏ `t_left.join()`:** `left_holder[0]` vẫn có thể là `None` khi đọc tới $\implies$ văng lỗi `AssertionError` hoặc `AttributeError`.

### 6.4. Hàm `_scan_exclusive_pair_r(scan_less, scan_eq, s, t, prefix_less, prefix_eq, node)` (dòng 110–150)
- **Mục đích:** Pha Down-sweep — biến đổi trực tiếp mảng cờ `scan_less[s:t]` và `scan_eq[s:t]` thành **Exclusive Prefix Sum**.
- **Đầu vào:** 2 mảng cờ (sẽ bị ghi đè thành mảng Scan), biên `s, t`, tổng tiền tố tích lũy từ bên trái `prefix_less`, `prefix_eq`, nút cây tương ứng `node`.
- **Chi tiết dòng lệnh:**
  - `if node.left is None:` (khi đến nút lá):
    - Lưu tạm `v_less = scan_less[i]`, `v_eq = scan_eq[i]` trước, rồi gán `scan_less[i] = acc_less` (giá trị Exclusive = tổng các phần tử **trước** `i`), sau đó mới cộng `acc_less += v_less`.
    - **Lỗi thường gặp:** Nếu cộng `acc_less += scan_less[i]` trước rồi mới gán `scan_less[i] = acc_less`, ta sẽ ra **Inclusive Prefix Sum** $\implies$ bước `scatter` sau đó sẽ ghi lệch đi 1 vị trí và gây lỗi `IndexError` (tràn mảng)!
  - Khi chưa phải lá: gọi đệ quy song song, nửa trái giữ nguyên `(prefix_less, prefix_eq)`, nửa phải truyền `(prefix_less + left_less, prefix_eq + left_eq)`.

### 6.5. Hàm `parallel_partition(src, dst, scan_less, scan_eq, start, end, pivot, threshold)` (dòng 153–211)
- **Mục đích:** Phân hoạch song song đoạn `src[start:end]` thành 3 vùng `< pivot`, `== pivot`, `> pivot` vào `dst[start:end]`.
- **Đầu ra:** Cặp chỉ số ranh giới `(mid_left, mid_right)`.
- **Chi tiết 3 bước bên trong:**
  - **Bước 1 (`mark_flags`):** Đánh dấu cờ 0/1 song song. Lưu ý phải gán rõ cả `0` (ví dụ `scan_eq[i] = 0`) vì hai mảng `scan_less`, `scan_eq` được **tái sử dụng nhiều lần** giữa các tầng đệ quy; nếu không gán `0`, dữ liệu cũ từ tầng trước sẽ sót lại làm sai kết quả!
  - **Bước 2 (Scan):** Gọi `_reduce_pair_tree` lấy `total_less`, `total_eq`, rồi gọi `_scan_exclusive_pair_r` với `prefix = 0, 0`. Tính `mid_left = start + total_less` và `mid_right = mid_left + total_eq`.
  - **Bước 3 (`scatter`):**
    - Nếu `val < pivot`: ghi vào `dst[start + scan_less[i]]`.
    - Nếu `val == pivot`: ghi vào `dst[mid_left + scan_eq[i]]`.
    - Nếu `val > pivot`: tính `scan_gt = (i - start) - scan_less[i] - scan_eq[i]` rồi ghi vào `dst[mid_right + scan_gt]`.
    - **Giải thích công thức `scan_gt`:** Trước vị trí `i` trong đoạn `[start, end)` có đúng `(i - start)` phần tử. Trong số đó có `scan_less[i]` phần tử nhỏ hơn `pivot` và `scan_eq[i]` phần tử bằng `pivot`. Phần còn lại chắc chắn là số lượng phần tử lớn hơn `pivot` đứng trước `i`!
- **Lỗi thường gặp:** Quên cộng `start` (viết `dst[scan_less[i]]` thay vì `dst[start + scan_less[i]]`, hoặc viết `i - scan_less[i] - scan_eq[i]` thay vì `(i - start) - ...`) $\implies$ ghi nhầm sang vùng nhớ của luồng khác, gây Data Race và sai kết quả!

### 6.6. Hàm `_sequential_quicksort(arr, start, end)` (dòng 214–245)
- **Mục đích:** Sắp xếp tuần tự đoạn con nhỏ (`n <= sort_threshold`) tại chỗ bằng thuật toán phân hoạch 3 vùng Dutch National Flag.
- **Nguyên lý:** Duy trì 3 con trỏ `lt, i, gt`:
  - `[lo, lt)` chứa `< pivot`.
  - `[lt, i)` chứa `== pivot`.
  - `[i, gt)` chưa xét.
  - `[gt, hi)` chứa `> pivot`.
- **Tối ưu khử đệ quy đuôi:** Chỉ gọi đệ quy cho đoạn nhỏ hơn, còn đoạn lớn hơn thì cập nhật `lo` hoặc `hi` và quay lại vòng `while` để giữ chiều sâu stack luôn là $O(\log n)$.

### 6.7. Cặp hàm `_parallel_quicksort_inplace` và `_parallel_quicksort_into` (dòng 248–359)
- **Mục đích:** Thực hiện đệ quy Fork-Join của Parallel Quicksort nhưng loại bỏ thao tác copy `buf -> arr` sau mỗi bước phân hoạch.
- **Cách phối hợp (Ping-pong):**
  - `_inplace` (muốn kết quả nằm trong `arr`): phân hoạch `arr -> buf`, tự chép `pivot` vào `arr[mid_left:mid_right]`, rồi gọi `_into(src=buf, dst=arr)` cho 2 nửa trái/phải.
  - `_into` (nhận `src`, muốn kết quả nằm trong `dst`): phân hoạch `src -> dst` (lúc này `== pivot` nằm sẵn trong `dst` rồi!), sau đó gọi ngược lại `_inplace(arr=dst, buf=src)` cho 2 nửa trái/phải.
- **Rủi ro khi tự viết lại bằng tay:** Rất dễ nhầm lẫn thứ tự 2 tham số `(arr, buf)` với `(buf, arr)` hoặc quên chép đoạn `== pivot` ở `_inplace`, hoặc quên copy `dst[start:end] = src[start:end]` khi rơi vào trường hợp cơ sở `n <= sort_threshold` ở `_into`!

### 6.8. Hàm `parallel_quicksort` và khối `if __name__ == "__main__"` (dòng 362–399)
- **Mục đích:** Hàm giao diện chính cho người dùng, tự chọn ngưỡng `sort_threshold = max(64, n // (num_workers * 2))`, cấp phát bộ nhớ đệm và gọi `_parallel_quicksort_inplace`.
- **Khối `main`:** Tạo $10000$ số ngẫu nhiên bằng list comprehension `[random.randint(0, 100000) for _ in range(n)]`, gọi `parallel_quicksort(A)`, in ra `len(ketqua)`, `ketqua[0]`, `ketqua[-1]`.

---

## 7. Đánh giá những điểm phức tạp, chưa hợp lý của code gốc

### 7.1. Đánh giá tổng quan theo 5 tiêu chí
1. **Độ chính xác và tính đúng đắn:** **Tốt (10/10 về mặt logic thuật toán).** Chương trình sắp xếp chính xác, xử lý an toàn trường hợp nhiều phần tử trùng nhau, không bị Data Race, đúng yêu cầu đầu ra của đề bài.
   - *Lưu ý thực tế ngoài slide:* Trong CPython, cơ chế GIL (Global Interpreter Lock) làm các `threading.Thread` chạy mã Python thuần không thật sự chạy song song đồng thời trên nhiều lõi CPU (dù mô hình lập trình Fork-Join là hoàn toàn đúng với bài giảng). Tuy nhiên ở cấp độ bài tập môn Giải thuật song song bằng Python, dùng `threading` là cách trực quan nhất để mô phỏng mô hình bộ nhớ dùng chung (Shared-Memory Fork-Join).
2. **Mức độ phù hợp với lý thuyết trong slide:** Đúng tinh thần L1–L5, nhưng **vượt xa mức độ cần thiết** vì nhồi nhét nhiều kỹ thuật tối ưu hệ thống không có trong slide.
3. **Độ phức tạp và mức độ khó hiểu:** **Rất cao (~400 dòng code).** Sinh viên năm 2–3 mới học song song gần như **không thể nhớ nổi và viết lại bằng tay trên giấy** trong 30–45 phút thi.
4. **Các cú pháp / kỹ thuật nâng cao không cần thiết:**
   - Đệ quy tương hỗ ping-pong (`_inplace` $\leftrightarrow$ `_into`) làm người đọc chóng mặt vì vai trò `src`/`dst` đảo liên tục.
   - Lớp `ReducePairNode` với `__slots__` + gộp 2 cây Prefix Sum cùng lúc.
   - Truyền hàm như tham số (`body: Callable[[int], None]`), viết hàm lồng hàm (closure), mẹo `left_holder = [None]` và `assert`.
   - Thuật toán Dutch National Flag + khử đệ quy đuôi trong `_sequential_quicksort`.
   - Type annotations phức tạp (`from __future__ import annotations`, `ReducePairNode | None`).
5. **Những phần có thể rút gọn mà KHÔNG làm thay đổi bản chất thuật toán:**
   - Thay `class ReducePairNode` bằng một mảng `tree = [0] * (4 * n)` đơn giản (chỉ số `2*node`, `2*node + 1` kinh điển).
   - Tách rõ hàm `parallel_filter(A, flag)` độc lập theo đúng Slide 19 (L4) và Slide 36 (L3), gọi cho 3 mảng cờ (`<`, `==`, `>`). Độ phức tạp tiệm cận vẫn **giữ nguyên**: Partition có $W = O(n), D = O(\log n)$; Quicksort có $W = O(n \log n), D = O(\log^2 n)$.
   - Bỏ hoàn toàn cặp đệ quy ping-pong `_inplace`/`_into`; chỉ giữ **1 hàm `parallel_quicksort(A)` duy nhất** trả về mảng mới đã sắp xếp.
   - Dùng một hằng số `THRESHOLD = 1000` dễ nhớ thay cho công thức tính theo `os.cpu_count()`.
   - Viết `sequential_quicksort(A)` bằng vòng `for` chia 3 danh sách `left, equal, right` cực kỳ ngắn gọn (12 dòng).

---

## 8. Code phiên bản đơn giản hóa dành cho sinh viên

Phiên bản dưới đây chỉ còn khoảng **110 dòng code có chú thích**, không dùng bất kỳ cú pháp nâng cao nào (`class`, `lambda`, closure, double buffering), bám sát 100% lý thuyết trong slide và có thể tự suy luận để viết tay trọn vẹn trên giấy thi.

```python
import random
import threading

# Ngưỡng kích thước đoạn: nhỏ hơn ngưỡng này thì chạy tuần tự để tránh tạo quá nhiều luồng
THRESHOLD = 1000


# ============================================================
# TẦNG 1: EXCLUSIVE PREFIX SUM (SCAN) SONG SONG (L2 - Slides 9-10)
# ============================================================

# Bước 1 (Up-sweep): Tính tổng từng đoạn và lưu vào cây Reduce (mảng tree)
def build_tree(flag, tree, node, s, t):
    if s == t:
        tree[node] = flag[s]
        return

    mid = (s + t) // 2
    if t - s >= THRESHOLD:
        # Fork: tạo luồng tính nửa trái, luồng hiện tại tính nửa phải
        t_left = threading.Thread(target=build_tree, args=(flag, tree, 2 * node, s, mid))
        t_left.start()
        build_tree(flag, tree, 2 * node + 1, mid + 1, t)
        t_left.join()  # Join: chờ luồng trái hoàn thành
    else:
        build_tree(flag, tree, 2 * node, s, mid)
        build_tree(flag, tree, 2 * node + 1, mid + 1, t)

    tree[node] = tree[2 * node] + tree[2 * node + 1]


# Bước 2 (Down-sweep): Truyền tổng tiền tố (offset) từ gốc xuống lá
def scan_down(ps, tree, node, s, t, offset):
    if s == t:
        ps[s] = offset  # Exclusive Prefix Sum: tổng các phần tử đứng trước s
        return

    mid = (s + t) // 2
    left_sum = tree[2 * node]  # Lấy tổng nửa trái đã tính ở bước Up-sweep

    if t - s >= THRESHOLD:
        t_left = threading.Thread(target=scan_down, args=(ps, tree, 2 * node, s, mid, offset))
        t_left.start()
        scan_down(ps, tree, 2 * node + 1, mid + 1, t, offset + left_sum)
        t_left.join()
    else:
        scan_down(ps, tree, 2 * node, s, mid, offset)
        scan_down(ps, tree, 2 * node + 1, mid + 1, t, offset + left_sum)


# Hàm tổng hợp gọi 2 bước Scan, trả về (mảng tiền tố ps, tổng số bit 1)
def exclusive_scan(flag):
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

# Ghi song song các phần tử được đánh dấu (flag[i] == 1) vào vị trí đích B[ps[i]]
def pack_elements(A, flag, ps, B, s, t):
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


# Lọc ra mảng con gồm các phần tử có flag[i] == 1
def parallel_filter(A, flag):
    n = len(A)
    if n == 0:
        return []

    ps, total = exclusive_scan(flag)
    B = [0] * total
    pack_elements(A, flag, ps, B, 0, n - 1)
    return B


# Đánh dấu cờ song song cho 3 nhóm: < pivot, == pivot, > pivot
def mark_flags(A, pivot, flag_less, flag_eq, flag_greater, s, t):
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

# Quicksort tuần tự cơ bản dùng khi mảng con đã nhỏ (<= THRESHOLD)
def sequential_quicksort(A):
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


# Hàm phụ để lưu kết quả trả về từ Thread vào mảng results
def sort_worker(arr, results, idx):
    results[idx] = parallel_quicksort(arr)


# Hàm Quick Sort song song chính
def parallel_quicksort(A):
    n = len(A)
    if n <= 1:
        return A
    if n <= THRESHOLD:
        return sequential_quicksort(A)

    # Bước 1: Chọn chốt ngẫu nhiên đều
    pivot = A[random.randint(0, n - 1)]

    # Bước 2: Đánh dấu cờ song song cho 3 vùng
    flag_less = [0] * n
    flag_eq = [0] * n
    flag_greater = [0] * n
    mark_flags(A, pivot, flag_less, flag_eq, flag_greater, 0, n - 1)

    # Bước 3: Phân hoạch song song bằng thuật toán Filter / Packing
    left = parallel_filter(A, flag_less)
    equal = parallel_filter(A, flag_eq)
    right = parallel_filter(A, flag_greater)

    # Bước 4: Đệ quy sắp xếp song song 2 mảng con (Fork-Join)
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
```

---

## 9. Giải thích chi tiết code phiên bản mới

### 9.1. Cấu trúc tổng thể 3 tầng ("Khối Lego")
Phiên bản mới được chia thành 3 tầng độc lập, tầng trên gọi tầng dưới theo đúng trình tự giảng dạy từ L2 $\to$ L3 $\to$ L4:
1. **Tầng 1 – `exclusive_scan` (gồm `build_tree` + `scan_down`):** Tính mảng tổng tiền tố song song.
2. **Tầng 2 – `parallel_filter` (dùng `exclusive_scan` + `pack_elements`):** Lọc các phần tử có cờ bằng `1` thành mảng mới.
3. **Tầng 3 – `parallel_quicksort` (dùng `mark_flags` + `parallel_filter` + Fork-Join đệ quy):** Sắp xếp toàn bộ mảng.

### 9.2. Giải thích từng hàm và chi tiết quan trọng
- **Quy ước đoạn đóng `[s, t]` thống nhất ở mọi hàm:**
  - Thay vì nửa mở `[s, t)` dễ bị nhầm biên, phiên bản mới dùng đoạn đóng `[s, t]` (từ `0` đến `n - 1`) ở cả `build_tree`, `scan_down`, `pack_elements`, `mark_flags`.
  - Khi chia đôi: nửa trái luôn là `[s, mid]`, nửa phải luôn là `[mid + 1, t]`. Khi lặp tuần tự luôn là `for i in range(s, t + 1):`. Cách thống nhất này giúp bạn **không bao giờ bị lệch chỉ số (off-by-one)** khi viết tay!
- **Cây Reduce lưu bằng mảng `tree = [0] * (4 * n)`:**
  - Nút gốc là chỉ số `1`.
  - Với mọi nút `node`: con trái là `2 * node`, con phải là `2 * node + 1`.
  - Kích thước `4 * n` là kích thước chuẩn an toàn của cây phân đoạn (Segment Tree / Reduce Tree) để không bao giờ bị tràn chỉ số với mọi $n \ge 1$.
  - Hai nhánh `2 * node` và `2 * node + 1` ghi vào hai nhánh hoàn toàn tách biệt của mảng `tree` $\implies$ **race-free**.
- **Hàm `sort_worker(arr, results, idx)`:**
  - Vì `threading.Thread` không thể làm `x = thread.join()`, ta dùng một mảng 2 ô `results = [None, None]`. Luồng con gọi `sort_worker` để ghi kết quả nửa trái vào `results[0]`, còn luồng hiện tại tự tính nửa phải và gán vào `results[1]`. Không có tranh chấp vì 2 luồng ghi vào 2 ô khác nhau (`0` và `1`).
- **Hàm `sequential_quicksort(A)`:**
  - Chỉ là một vòng `for` đơn giản tách 3 danh sách `left`, `equal`, `right` rồi đệ quy. Ai học lập trình cơ bản cũng viết được trong 30 giây!

### 9.3. So sánh điểm khác biệt với code gốc của AI Agent

| Tiêu chí | Code gốc (AI Agent) | Code đơn giản hóa (Sinh viên) |
| :--- | :--- | :--- |
| **Độ dài & độ khó** | ~400 dòng, nhiều kỹ thuật nâng cao | ~110 dòng, thuần cú pháp cơ bản |
| **Cấu trúc cây Scan** | Tạo `class ReducePairNode` + `__slots__` + `left_holder` + `assert` | Mảng `tree = [0] * (4 * n)` với công thức `2*node`, `2*node+1` |
| **Quản lý bộ nhớ Quicksort** | Đệ quy tương hỗ ping-pong (`_inplace` $\leftrightarrow$ `_into`) | 1 hàm `parallel_quicksort(A)` duy nhất, trả về `results[0] + equal + results[1]` |
| **Thuật toán Filter** | Gộp cứng vào `parallel_partition` (1 lượt scan cho 2 cờ) | Tách hàm `parallel_filter(A, flag)` độc lập theo đúng Slide 19 (L4) |
| **Quicksort tuần tự** | Dutch National Flag 3 con trỏ + khử đệ quy đuôi | Vòng `for` cơ bản chia 3 danh sách `left, equal, right` |
| **Độ phức tạp Work / Depth** | Work $O(n \log n)$, Depth $O(\log^2 n)$ | **Giữ nguyên:** Work $O(n \log n)$, Depth $O(\log^2 n)$ |
| **Tính Race-Free** | Race-free | Race-free |

> **Ghi chú mở rộng nếu đề thi hỏi thêm câu tối ưu "1 lượt scan" (L4 - Slide 21):**
> Nếu mảng không có phần tử trùng (hoặc chỉ xét phân hoạch 2 vùng `< pivot` và `>= pivot`), bạn chỉ cần gọi `ps1, total1 = exclusive_scan(flag_less)` một lần. Khi đó vị trí của phần tử ở nhóm còn lại tại chỉ số `i` chính là `ps2 = i - ps1[i]` (vì trước `i` có `i` phần tử, trừ đi `ps1[i]` phần tử có cờ 1 sẽ ra số phần tử có cờ 0). Bạn không cần chạy `exclusive_scan` lần hai!

### 9.4. Cách ghi nhớ logic và thứ tự triển khai khi làm bài thi
Hãy nhớ câu thần chú **3 bước của Quicksort song song** và **2 pha của Scan**:
1. **Scan = Lên (`build_tree`) rồi Xuống (`scan_down`)**:
   - Lên: `tree[node] = tree[2*node] + tree[2*node+1]`.
   - Xuống: Trái giữ `offset`, Phải nhận `offset + tree[2*node]`.
2. **Filter = Scan rồi Pack**:
   - `ps, total = exclusive_scan(flag)` $\to$ `B = [0] * total` $\to$ nếu `flag[i] == 1` thì `B[ps[i]] = A[i]`.
3. **Quicksort = Chọn Pivot $\to$ Đánh cờ $\to$ Filter $\to$ Fork-Join 2 nhánh $\to$ Ghép lại**.

---

## 10. Hướng dẫn cách tự viết lại code bằng giấy trong phòng thi

Khi ngồi trong phòng thi không có máy tính hay code mẫu, hãy làm đúng theo **7 bước tư duy** sau:

### Bước 1: Đọc đề bài cần xác định thông tin gì?
- Thuật toán chính là gì? (Ở đây: Quick Sort song song).
- Có yêu cầu dùng mô hình / kỹ thuật cụ thể nào không? (Ở đây: "theo cách đã học" $\implies$ Fork-Join + Parallel Partition bằng Filter & Prefix Sum).
- Kích thước dữ liệu mẫu và định dạng in kết quả? ($n = 10000$ số ngẫu nhiên; in `len`, phần tử đầu, phần tử cuối).

### Bước 2: Xác định Đầu vào (Input) và Đầu ra (Output)
- Input: Danh sách `A` gồm $n$ số nguyên.
- Output: Danh sách `ketqua` gồm $n$ số nguyên sắp tăng dần (không làm mất phần tử trùng).

### Bước 3: Nhận diện kiến thức lý thuyết từ slide
Thấy từ khóa trong đề $\to$ ánh xạ ngay sang bài giảng:
- *"Quick sort song song"* $\to$ L4: chọn `pivot` ngẫu nhiên + Partition song song bằng Filter + Fork-Join đệ quy.
- *"Filter / Packing"* $\to$ L3 & L4: mảng cờ 0/1 + Exclusive Prefix Sum.
- *"Prefix Sum song song"* $\to$ L2: chia để trị 2 pha (Up-sweep + Down-sweep).
- *"Tránh lỗi song song"* $\to$ L5: đảm bảo mỗi luồng ghi vào một vùng nhớ riêng biệt.

### Bước 4: Chia bài toán thành các khối nhỏ (Top-Down)
Đừng viết ngay một hàm khổng lồ! Vẽ sơ đồ 3 hộp trên nháp:
1. Hộp 1: `exclusive_scan(flag)` $\leftarrow$ gồm `build_tree` và `scan_down`.
2. Hộp 2: `parallel_filter(A, flag)` $\leftarrow$ gọi Hộp 1 + `pack_elements`.
3. Hộp 3: `parallel_quicksort(A)` $\leftarrow$ gọi `mark_flags` + Hộp 2 + Fork-Join đệ quy.

### Bước 5: Phác thảo mã giả ngắn trên nháp (mỗi hàm 3–4 gạch đầu dòng)
- `build_tree`: nếu `s == t` thì gán `tree[node] = flag[s]`; ngược lại chia đôi `mid`, Fork-Join 2 con, cộng lại.
- `scan_down`: nếu `s == t` thì gán `ps[s] = offset`; ngược lại trái nhận `offset`, phải nhận `offset + tree[2*node]`.
- `parallel_filter`: lấy `ps, total`, tạo `B` dài `total`, duyệt ghi `B[ps[i]] = A[i]`.
- `parallel_quicksort`: chặn `n <= 1` và `n <= THRESHOLD`; chọn `pivot`; đánh cờ; lọc `left, equal, right`; Fork-Join sắp `left, right`; ghép lại.

### Bước 6: Chuyển mã giả thành code theo **Mẫu khung (Template) dễ nhớ**
Mọi hàm chạy song song theo Binary Fork-Join trong môn học này đều tuân theo đúng **1 khuôn mẫu duy nhất** — bạn chỉ cần thuộc khung này là viết được hết:

```python
# KHUNG MẪU FORK-JOIN CHO MỌI HÀM CHIA ĐỂ TRỊ (ÁP DỤNG CHO REDUCE, SCAN, PACK, MARK_FLAGS)
def ten_ham(..., s, t):
    if t - s >= THRESHOLD:
        mid = (s + t) // 2
        t_left = threading.Thread(target=ten_ham, args=(..., s, mid))
        t_left.start()              # 1. Fork luồng trái
        ten_ham(..., mid + 1, t)    # 2. Luồng chính tự làm nhánh phải
        t_left.join()               # 3. Join chờ luồng trái xong
    else:
        for i in range(s, t + 1):   # 4. Xử lý tuần tự đoạn nhỏ
            ...
```

### Bước 7: Tự kiểm tra và phát hiện lỗi trên giấy (Checklist 5 điểm)
Sau khi viết xong code trên giấy, hãy tự rà soát 5 lỗi kinh điển sau trong 2 phút:
1. **Thứ tự Fork-Join:** Có chắc chắn là `t.start()` $\to$ chạy nhánh phải $\to$ `t.join()` không? (Tuyệt đối không để `join()` trước nhánh phải!).
2. **Điều kiện dừng đệ quy:** `build_tree`/`scan_down` có `if s == t: ... return` chưa? `parallel_quicksort` có `if n <= 1: return A` chưa?
3. **Biên chỉ số:** Đã thống nhất đoạn đóng `[s, t]` với `range(s, t + 1)` và gọi ban đầu `0, n - 1` chưa?
4. **Exclusive vs Inclusive Scan:** Ở lá `scan_down`, có viết đúng `ps[s] = offset` (KHÔNG cộng `flag[s]`) chưa?
5. **Chạy thử tay trên mảng 4 phần tử:** Thử nhẩm với `A = [5, 2, 5, 1]`, `pivot = 5` xem `left = [2, 1]`, `equal = [5, 5]`, `right = []` có hoạt động đúng mà không bị lỗi rỗng `len(right) == 0` không!

---

## 11. Tổng hợp kiến thức, cú pháp và logic quan trọng cần ghi nhớ

### 11.1. Bảng độ phức tạp Work – Depth cần thuộc cho môn học

| Thuật toán | Hệ thức truy hồi (Minh họa) | Work $W(n)$ | Depth $D(n)$ |
| :--- | :--- | :--- | :--- |
| **Parallel Reduce** | $W(n) = 2W(n/2) + O(1)$; $D(n) = D(n/2) + O(1)$ | $O(n)$ | $O(\log n)$ |
| **Parallel Prefix Sum (Scan)** | $W(n) = 2W(n/2) + O(1)$; $D(n) = D(n/2) + O(1)$ | $O(n)$ | $O(\log n)$ |
| **Parallel Filter / Packing** | $1 \times \text{Scan} + 1 \times \text{parallel\_for}$ | $O(n)$ | $O(\log n)$ |
| **Parallel Partition** | Dùng Parallel Filter | $O(n)$ | $O(\log n)$ |
| **Parallel Quicksort** | $O(\log n)$ tầng kỳ vọng $\times$ Partition | $O(n \log n)$ (kỳ vọng) | $O(\log^2 n)$ (kỳ vọng) |

- **Định lý lịch biểu tham lam (Greedy Scheduler, L1 Slide 25):**
  $$T_p = O\left(\frac{W}{p} + D\right)$$
- **Master Theorem (L3 Slide 17):** Với $T(n) = aT(n/b) + f(n)$ và $y = \log_b a$:
  - Trường hợp 1 (lá chiếm ưu thế): $f(n) = O(n^{y - \epsilon}) \implies T(n) = \Theta(n^y)$.
  - Trường hợp 2 (cân bằng): $f(n) = \Theta(n^y \log^k n) \implies T(n) = \Theta(n^y \log^{k+1} n)$.
  - Trường hợp 3 (gốc chiếm ưu thế + điều kiện chính quy): $f(n) = \Omega(n^{y + \epsilon}) \implies T(n) = \Theta(f(n))$.

### 11.2. Quy tắc vàng tránh Data Race (L5)
- Data Race xảy ra khi **2 lệnh chạy song song cùng truy cập 1 ô nhớ** và **có ít nhất 1 lệnh ghi**.
- Quy tắc viết code an toàn:
  1. Các luồng chỉ cùng **đọc** (Read-Read) $\implies$ An toàn.
  2. Mỗi luồng chỉ **ghi** vào tập chỉ số riêng biệt không chồng lấn (ví dụ `[s, mid]` và `[mid+1, t]`, hoặc `B[ps[i]]` với `ps[i]` duy nhất) $\implies$ An toàn.

### 11.3. Cú pháp Python cốt lõi cần nhớ
- Tạo luồng: `t = threading.Thread(target=ten_ham, args=(tham_so_1, tham_so_2))` *(Lưu ý: nếu chỉ có 1 tham số thì phải có dấu phẩy `args=(x,)`).*
- Bắt đầu luồng: `t.start()`
- Chờ luồng kết thúc: `t.join()`
- Sinh số nguyên ngẫu nhiên trong đoạn $[a, b]$: `random.randint(a, b)`
- Khởi tạo mảng kích thước $k$ toàn số 0: `[0] * k`

---

## 12. Câu hỏi tự kiểm tra để đánh giá khả năng hiểu và vận dụng

Hãy thử tự trả lời các câu hỏi sau trước khi xem gợi ý:

1. **Câu 1 (Hiểu bản chất):** Trong thuật toán Parallel Quicksort, nếu ta chỉ tạo 2 luồng chạy song song cho 2 lời gọi đệ quy `left` và `right`, còn bước phân hoạch (Partition) vẫn giữ nguyên vòng lặp `while` tuần tự như Quicksort cổ điển thì độ sâu $D(n)$ là bao nhiêu? Giải thích bằng Master Theorem.
   - *Gợi ý:* $D(n) = D(n/2) + \Theta(n)$. Có $a = 1, b = 2 \implies y = \log_2 1 = 0$, $f(n) = n = \Omega(n^{0+1})$ (Trường hợp 3) $\implies D(n) = \Theta(n)$ (không đạt polylog depth).

2. **Câu 2 (Scan):** Tại sao trong thuật toán `parallel_filter`, ta phải dùng **Exclusive Prefix Sum** (tổng các phần tử đứng *trước* `i`) thay vì **Inclusive Prefix Sum** (tổng tính *cả* `i`)? Nếu lỡ dùng Inclusive Prefix Sum thì câu lệnh ghi vào mảng `B` phải sửa thành gì?
   - *Gợi ý:* Chỉ số mảng trong Python bắt đầu từ `0`. Với Exclusive Scan, phần tử `flag == 1` đầu tiên có `ps[i] = 0` nên ghi thẳng vào `B[0]`. Nếu dùng Inclusive Scan, phần tử đầu tiên có `ps[i] = 1`, ta phải sửa thành `B[ps[i] - 1] = A[i]`.

3. **Câu 3 (Data Race):** Trong hàm `pack_elements`, nhiều luồng cùng ghi vào chung một mảng `B`. Tại sao vẫn khẳng định đoạn code này **không có Data Race**?
   - *Gợi ý:* Chỉ khi `flag[i] == 1` luồng mới ghi vào `B[ps[i]]`. Với hai chỉ số khác nhau $i < j$ cùng có `flag[i] = flag[j] = 1`, ta luôn có `ps[j] >= ps[i] + 1 > ps[i]`. Do đó không bao giờ có 2 luồng cùng ghi vào một vị trí trong `B`.

4. **Câu 4 (Tìm lỗi bug):** Giả sử một sinh viên viết hàm `build_tree` như sau:
   ```python
   t_left = threading.Thread(target=build_tree, args=(flag, tree, 2 * node, s, mid))
   t_left.start()
   t_left.join()
   build_tree(flag, tree, 2 * node + 1, mid + 1, t)
   ```
   Chương trình có ra kết quả đúng không? Có vấn đề gì xảy ra?
   - *Gợi ý:* Kết quả vẫn đúng, nhưng **mất hoàn toàn tính song song** vì `t_left.join()` ép luồng hiện tại đứng chờ luồng trái chạy xong hết rồi mới bắt đầu chạy nửa phải.

5. **Câu 5 (Xử lý trường hợp biên):** Điều gì sẽ xảy ra với hàm `parallel_quicksort` ở Mục 8 nếu ta truyền vào một mảng toàn các số giống hệt nhau: `A = [7, 7, 7, ..., 7]` ($10000$ số 7)? Hàm sẽ dừng sau bao nhiêu tầng đệ quy?
   - *Gợi ý:* Dừng ngay sau **1 tầng**! Vì `pivot = 7` nên `left = []`, `equal = [7]*10000`, `right = []`. Hai lời gọi đệ quy cho `left` và `right` đều gặp `n == 0 <= 1` nên trả về `[]` ngay lập tức.

6. **Câu 6 (Vận dụng thực hành):** Hãy tự gấp tài liệu lại, lấy giấy bút và viết bằng tay hàm `exclusive_scan(flag)` (gồm `build_tree` và `scan_down`) rồi chạy tay thử với mảng `flag = [1, 0, 1, 1, 0]` xem mảng `ps` có ra `[0, 1, 1, 2, 3]` và `total = 3` hay không!