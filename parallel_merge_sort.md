# PHÂN TÍCH CHUYÊN SÂU & ĐƠN GIẢN HÓA THUẬT TOÁN PARALLEL MERGE SORT

---

## 1. Tổng quan bài toán và mục tiêu của code

### Đề bài (Bài tập quá trình 03)
* **Yêu cầu cốt lõi:** Hiện thực lại thuật toán **Merge Sort song song** (theo đúng phương pháp đã học trên lớp) cho một mảng gồm **$10000$ phần tử ngẫu nhiên**.
* **Đầu vào (Input):** Mảng $A$ gồm $n = 10000$ số nguyên ngẫu nhiên.
* **Đầu ra (Output):** Mảng `ketqua` đã được sắp xếp tăng dần ($B[0] \le B[1] \le \dots \le B[n-1]$) và in ra màn hình 3 giá trị:
  1. Kích thước của mảng kết quả: `len(ketqua)`
  2. Phần tử đầu tiên (nhỏ nhất): `ketqua[0]`
  3. Phần tử cuối cùng (lớn nhất): `ketqua[-1]`

### Mục tiêu của đoạn code gốc (`nhom_06_bt_3.py`)
Đoạn code do AI Agent tạo ra giải quyết bài toán trên bằng ngôn ngữ Python, cài đặt đầy đủ hai phần trọng tâm của bài giảng:
1. **Sắp xếp trộn song song (Parallel Merge Sort):** Chia đôi mảng và tạo luồng (thread) để sắp xếp đồng thời hai nửa.
2. **Trộn song song (Parallel Merge):** Thay vì trộn tuần tự từng phần tử như Merge Sort cổ điển, code dùng kỹ thuật **tìm phần tử trung vị (median) kết hợp tìm kiếm nhị phân (binary search)** để tách bài toán trộn thành hai bài toán con độc lập và chạy song song.

---

## 2. Kiến thức lý thuyết trong slide được áp dụng

### 2.1. Bảng đối chiếu lý thuyết trong slide với code gốc

| Slide bài giảng | Kiến thức / Nguyên lý lý thuyết | Đoạn code tương ứng trong `nhom_06_bt_3.py` |
| :--- | :--- | :--- |
| **Lecture 1** (trang 17--29) | **Mô hình Work-Depth** ($W, D$) và **Scheduler** (bộ lập lịch ánh xạ các luồng vào các nhân CPU trên hệ thống bộ nhớ dùng chung). | Chương trình chỉ tạo luồng bằng `threading.Thread` và giao việc phân bổ CPU cho hệ điều hành (scheduler). |
| **L2** (trang 22--28, 38) | **Mô hình Fork-Join (Binary Forking):** Một luồng tách (fork / `cilk_spawn`) thành 2 nhánh chạy song song, sau đó chờ nhau nhập lại (join / `cilk_sync`). | Cặp lệnh `t_left = threading.Thread(...)`, `t_left.start()` (tương ứng **Fork**) và `t_left.join()` (tương ứng **Join**) trong `parallel_merge` và `_parallel_mergesort_into`. |
| **L3** (trang 10--20) | **Định lý thợ (Master Theorem)** và quy tắc tính Work, Depth cho tác vụ tuần tự / song song. | Cơ sở lý thuyết cho đánh giá độ phức tạp ở phần chú thích đầu file: Parallel Merge có $W = O(n), D = O(\log^2 n)$; Parallel Mergesort có $W = O(n \log n), D = O(\log^3 n)$. |
| **L4** (trang 8--10) | **Merge Sort tuần tự & Merge tuần tự:** Chia đôi mảng, đệ quy sắp xếp 2 nửa, dùng 2 con trỏ `p1`, `p2` và chỉ số đích `p3` để trộn hai mảng đã sắp xếp. | Hàm `sequential_merge` (dùng đúng tên biến `p1, p2, p3`) và `_sequential_mergesort_into`. |
| **L4** (trang 23--31) | **Parallel Mergesort & Parallel Merge:** Chọn phần tử trung vị $m = \lfloor n_1 / 2 \rfloor$, dùng `binary_search` tìm vị trí `m2` trong mảng kia, đặt trung vị vào mảng kết quả $C$, sau đó đệ quy song song trộn hai nửa trái và hai nửa phải. | Các hàm `binary_search`, `parallel_merge` và `_parallel_mergesort_into`. |
| **L5** (trang 7--15) | **Determinacy Race (Data Race) & Race-free:** Hai luồng chạy song song không được cùng ghi vào một vùng nhớ; phải thao tác trên các vùng chỉ số tách biệt để đảm bảo kết quả xác định (deterministic). | Trong `parallel_merge`, luồng trái chỉ ghi vào `C[c_start : c_mid]`, trung vị ở `C[c_mid]`, luồng phải chỉ ghi vào `C[c_mid + 1 : ...]` $\rightarrow$ hoàn toàn **race-free**. |

### 2.2. Tại sao Agent lại chọn cách tiếp cận này thay vì cách khác?
* **Tại sao không chỉ song song hóa bước đệ quy Merge Sort mà còn phải viết thêm `parallel_merge`?**
  Theo **slide L4 (trang 25)**, nếu chỉ sắp xếp song song 2 nửa nhưng vẫn trộn tuần tự mất $O(n)$, thì hệ thức độ sâu sẽ là:
  $$D(n) = D\left(\frac{n}{2}\right) + O(n) \implies D(n) = O(n)$$
  Khi độ sâu là $O(n)$, dù có bao nhiêu nhân CPU đi nữa thì tốc độ tăng tốc cũng rất kém (bị nghẽn cổ chai ở bước trộn cuối cùng). Vì vậy bắt buộc phải song song hóa luôn cả hàm `merge` để kéo độ sâu xuống $O(\log^3 n)$.
* **Tại sao Agent dùng `threading.Thread` thay vì `multiprocessing`?**
  Theo **Lecture 1 (trang 11)** và **L2 (trang 23)**, môn học sử dụng mô hình **Shared-memory (bộ nhớ dùng chung)** và **Fork-Join**. Trong Python, các luồng (`threading.Thread`) dùng chung một vùng bộ nhớ mảng `C` (hoặc `src`, `dst`), nên các luồng có thể ghi trực tiếp vào các vùng chỉ số khác nhau của cùng một mảng giống hệt cơ chế của Cilk/PBBS trong slide. *(Lưu ý thực tế: Python có cơ chế GIL khiến đa luồng không tăng tốc tối đa cho tác vụ tính toán thuần CPU như C++, nhưng về mặt mô phỏng đúng mô hình thuật toán Fork-Join bộ nhớ dùng chung trên lớp thì `threading` là lựa chọn trực quan nhất).*

### 2.3. Đánh giá mức độ bám sát slide & những kiến thức NGOÀI SLIDE
Code gốc **bám rất sát ý tưởng thuật toán trong slide L4**, tuy nhiên AI Agent đã đưa vào **5 kỹ thuật/kiến thức nằm ngoài slide**:

1. **Ngưỡng hạt mịn (Granularity Threshold — `sort_threshold`, `merge_threshold`):**
   * *Ngoài slide:* Slide L4 chỉ đệ quy đến khi $n = 1$ (hoặc mảng rỗng).
   * *Lý do Agent thêm vào:* Với $n = 10000$, nếu tạo luồng cho tới tận $n = 1$, hệ thống sẽ phải sinh ra hàng chục nghìn luồng, làm máy cực chậm hoặc văng lỗi quá tải luồng của hệ điều hành. Vì vậy, khi kích thước đoạn nhỏ hơn ngưỡng, Agent chuyển về chạy tuần tự. *(Đây là kỹ thuật tối ưu thực thi — implementation-level optimization, có nhắc thoáng qua ở Lecture 1 trang 2).*
2. **Kỹ thuật bộ đệm kép (Double Buffering — hoán đổi `src` và `dst`):**
   * *Ngoài slide:* Slide L4 trang 8 chỉ cấp phát một mảng phụ `C` ở mỗi lần gọi đệ quy.
   * *Lý do Agent thêm vào:* Tránh cấp phát bộ nhớ nhiều lần và tránh phải copy mảng kết quả ngược lại mảng cũ.
3. **Truyền chỉ số đoạn `[start, end)` thay vì cắt mảng:**
   * *Ngoài slide:* Dùng 8--9 tham số (`a_start, a_end, b_start, b_end, c_start...`) để mô phỏng con trỏ như ngôn ngữ C/C++ nhằm tiết kiệm bộ nhớ.
4. **Hoán đổi mảng để luôn chia mảng lớn hơn (`if n1 < n2`):**
   * *Ngoài slide:* Slide L4 trang 27--28 luôn lấy trung vị của mảng $A'$. Agent thêm bước đổi chỗ để đảm bảo luôn chia đôi mảng dài hơn, tránh trường hợp một mảng quá ngắn còn mảng kia quá dài.
5. **Cú pháp Python hiện đại (`from __future__ import annotations`, Type Hints `list[int]`, `os.cpu_count()`):**
   * *Ngoài slide:* Không ảnh hưởng đến thuật toán nhưng làm code dài và khó nhớ hơn khi viết tay.

> **Lưu ý cực kỳ quan trọng về lỗi in ấn (typo) trong Slide L4 trang 27:**
> Trong slide L4 trang 27, mã giả có ghi:
> `C[m+m2+1] = A'[m];`
> `merge(A'+m+1, n1-m-1, B'+m2+1, n2-m2-1, C+m+m2);`
> Với chỉ số mảng bắt đầu từ $0$ (như trong Python và C/C++), đoạn mã giả trên slide bị **nhầm chỉ số**:
> * Bên trái `A'[m]` có đúng $m$ phần tử của $A'$ (từ $0$ đến $m-1$) và $m_2$ phần tử nhỏ hơn nó của $B'$ (từ $0$ đến $m_2-1$). Tổng cộng có $m + m_2$ phần tử đứng trước, nên `A'[m]` phải nằm ở chỉ số **`m + m2`** (không phải `m + m2 + 1`).
> * Ở mảng $B'$, vì ta không lấy ra phần tử nào ở vị trí $m_2$ (ta chỉ lấy `A'[m]`), nên nửa phải của $B'$ phải bắt đầu từ **`m2`** (không phải `m2 + 1`, nếu không sẽ làm mất phần tử `B'[m2]`).
> * Vùng ghi của nửa phải trong $C$ phải bắt đầu ngay sau vị trí trung vị, tức là **`m + m2 + 1`** (không phải `m + m2`).
>
> **Điểm cộng lớn:** Code của AI Agent đã phát hiện và viết **đúng chuẩn xác** các chỉ số 0-based này!

---

## 3. Phân tích ý tưởng và tư duy xây dựng thuật toán

### 3.1. Bài toán cần giải quyết
Cho mảng $A$ chưa có thứ tự gồm $n$ số. Cần sắp xếp mảng $A$ theo thứ tự tăng dần sao cho có thể tận dụng nhiều luồng xử lý cùng lúc, đạt tổng khối lượng công việc tối ưu ($W = O(n \log n)$) và thời gian chờ phụ thuộc ngắn ($D = O(\log^3 n)$).

### 3.2. Quá trình tư duy từ đề bài đến ý tưởng thuật toán

* **Bước tư duy 1 — Áp dụng Chia để trị (Divide-and-Conquer) cho việc sắp xếp:**
  Muốn nhiều luồng cùng sắp xếp một mảng mà không giẫm chân lên nhau (không gây Data Race), cách tự nhiên nhất là **cắt đôi mảng** thành nửa trái và nửa phải.
  * Luồng 1 sắp xếp nửa trái.
  * Luồng 2 sắp xếp nửa phải.
  * Vì hai nửa nằm ở hai vùng riêng biệt, hai luồng chạy **hoàn toàn song song**.

* **Bước tư duy 2 — Nhận ra nút thắt cổ chai ở bước Trộn (Merge):**
  Sau khi hai nửa đã được sắp xếp, ta phải gộp (trộn) chúng thành một mảng chung.
  * Nếu trộn theo kiểu cổ điển (dùng 2 con trỏ đi từ đầu đến cuối), phần tử sau phải chờ so sánh xong phần tử trước $\rightarrow$ hoàn toàn tuần tự, mất $O(n)$ thời gian nối tiếp.
  * Câu hỏi đặt ra: *Làm sao để hai luồng có thể cùng trộn hai mảng đã sắp xếp $A$ và $B$ vào mảng $C$ mà không cần chờ nhau?*

* **Bước tư duy 3 — Ý tưởng thiên tài của Parallel Merge (Tìm điểm chia chung):**
  Muốn chia việc trộn thành 2 phần độc lập (một phần chứa toàn các số "nhỏ", một phần chứa toàn các số "lớn"), ta cần một **giá trị làm mốc**:
  1. Lấy ngay phần tử nằm chính giữa của mảng $A$: gọi là `median = A[m]` (với $m = \lfloor n_1 / 2 \rfloor$).
     * Vì $A$ đã sắp xếp, mọi phần tử bên trái $m$ trong $A$ (gồm $m$ phần tử) đều $\le \text{median}$, mọi phần tử bên phải $m$ đều $\ge \text{median}$.
  2. Tìm vị trí của `median` trong mảng $B$ bằng **Tìm kiếm nhị phân (Binary Search)**: tìm chỉ số `m2` sao cho:
     * Mọi phần tử đứng trước `m2` trong $B$ (gồm $m_2$ phần tử) đều $< \text{median}$.
     * Mọi phần tử từ `m2` trở đi trong $B$ đều $\ge \text{median}$.
  3. **Xác định chính xác vị trí cuối cùng của `median` trong mảng kết quả $C$:**
     Có đúng $m$ phần tử của $A$ và $m_2$ phần tử của $B$ chắc chắn đứng trước `median`. Vậy `median` **chắc chắn** phải nằm tại ô chỉ số `m + m2` trong mảng kết quả $C$!
  4. **Tách làm 2 bài toán trộn con độc lập:**
     * Bài toán con trái: Trộn phần bên trái của $A$ và phần bên trái của $B$ $\rightarrow$ ghi vào phần bên trái của $C$ (từ đầu đến trước ô `m + m2`).
     * Bài toán con phải: Trộn phần bên phải của $A$ và phần bên phải của $B$ $\rightarrow$ ghi vào phần bên phải của $C$ (từ sau ô `m + m2` đến hết).
     * Hai bài toán con này dùng dữ liệu tách biệt và ghi vào hai nửa tách biệt của $C$ $\rightarrow$ **chạy song song hoàn toàn an toàn!**

### 3.3. Chuyện gì xảy ra nếu bỏ qua từng bước?
* **Nếu bỏ điều kiện dừng (Base case: $n \le 1$ hoặc mảng rỗng):** Hàm đệ quy sẽ gọi chính nó mãi mãi và gây lỗi tràn ngăn xếp (`RecursionError`).
* **Nếu bỏ bước `join()` (đồng bộ luồng):** Luồng chính sẽ nhảy sang bước trộn (`merge`) trong khi luồng con chưa sắp xếp xong nửa trái $\rightarrow$ dữ liệu bị trộn lộn xộn, kết quả sai (Data Race).
* **Nếu bỏ bước tìm kiếm nhị phân (dùng tìm kiếm tuyến tính $O(n)$):** Độ sâu của một lần trộn sẽ tăng từ $O(\log^2 n)$ lên $O(n)$, phá vỡ hoàn toàn hiệu quả song song.
* **Nếu bỏ giới hạn tạo luồng (trong Python thực tế với $n = 10000$):** Chương trình sẽ tạo ra hàng chục nghìn luồng hệ điều hành cùng lúc, gây chậm nghiêm trọng hoặc lỗi hết tài nguyên luồng.

### 3.4. Mối liên hệ Đầu vào $\rightarrow$ Xử lý $\rightarrow$ Đầu ra
* **Đầu vào:** Mảng $A$ có $n$ phần tử lộn xộn.
* **Quá trình xử lý:** Đi xuống (chia đôi liên tục theo cây nhị phân $\log_2 n$ tầng) $\rightarrow$ Đụng đáy (mảng 1 phần tử đã tự sắp xếp) $\rightarrow$ Đi ngược lên (ở mỗi tầng, trộn song song các cặp mảng con bằng Binary Search + Fork-Join).
* **Đầu ra:** Mảng kết quả $C$ có cùng kích thước $n$, chứa đúng các phần tử ban đầu nhưng đã sắp xếp không giảm.

---

## 4. Mã giả và giải thích mã giả

Dưới đây là mã giả độc lập với ngôn ngữ lập trình, thể hiện trọn vẹn bản chất của thuật toán:

### Thuật toán 1: Tìm kiếm nhị phân (`TimViTriChen`)
*Mục đích:* Tìm xem trong mảng đã sắp xếp $B$ có bao nhiêu phần tử nhỏ hơn hẳn giá trị `x`.

```text
Hàm TimViTriChen(B, x):
    lo = 0
    hi = độ_dài(B)
    Trong khi lo < hi:
        mid = phần_nguyên((lo + hi) / 2)
        Nếu B[mid] < x thì:
            lo = mid + 1
        Ngược lại:
            hi = mid
    Trả về lo
```

### Thuật toán 2: Trộn song song (`TronSongSong`)
*Mục đích:* Trộn hai mảng đã sắp xếp $A$ và $B$ vào mảng kết quả $C$, bắt đầu từ vị trí `vi_tri`.

```text
Hàm TronSongSong(A, B, C, vi_tri):
    // Trường hợp cơ sở: một trong hai mảng rỗng thì chép mảng còn lại vào C
    Nếu A rỗng thì:
        Chép toàn bộ B vào C bắt đầu từ vi_tri
        Kết thúc hàm
    Nếu B rỗng thì:
        Chép toàn bộ A vào C bắt đầu từ vi_tri
        Kết thúc hàm

    // Bước 1: Chọn phần tử trung vị của A
    m = phần_nguyên(độ_dài(A) / 2)
    trung_vi = A[m]

    // Bước 2: Tìm số phần tử nhỏ hơn trung_vi trong B bằng tìm kiếm nhị phân
    m2 = TimViTriChen(B, trung_vi)

    // Bước 3: Đặt phần tử trung vị vào đúng vị trí trong C
    vi_tri_giua = vi_tri + m + m2
    C[vi_tri_giua] = trung_vi

    // Bước 4: Đệ quy SONG SONG (Fork - Join) cho hai nửa trái và phải
    Chạy song song hai việc sau:
        Việc 1: TronSongSong(A[0 .. m-1], B[0 .. m2-1], C, vi_tri)
        Việc 2: TronSongSong(A[m+1 .. hết], B[m2 .. hết], C, vi_tri_giua + 1)
    Chờ cả hai việc cùng hoàn thành (Join)
```

### Thuật toán 3: Sắp xếp trộn song song (`SapXepTronSongSong`)
*Mục đích:* Trả về một mảng mới chứa các phần tử của $A$ đã được sắp xếp tăng dần.

```text
Hàm SapXepTronSongSong(A):
    n = độ_dài(A)
    // Trường hợp cơ sở: mảng có 0 hoặc 1 phần tử đã tự sắp xếp
    Nếu n <= 1 thì:
        Trả về A

    // Bước 1: Chia đôi mảng
    mid = phần_nguyên(n / 2)
    nua_trai = A[0 .. mid-1]
    nua_phai = A[mid .. n-1]

    // Bước 2: Đệ quy SONG SONG sắp xếp hai nửa (Fork - Join)
    Chạy song song hai việc sau:
        Việc 1: KQ_trai = SapXepTronSongSong(nua_trai)
        Việc 2: KQ_phai = SapXepTronSongSong(nua_phai)
    Chờ cả hai việc cùng hoàn thành (Join)

    // Bước 3: Trộn song song hai nửa đã sắp xếp vào mảng kết quả C
    Tạo mảng C có kích thước n
    TronSongSong(KQ_trai, KQ_phai, C, 0)
    Trả về C
```

---

## 5. Phân tích nguyên lý hoạt động của code gốc (`nhom_06_bt_3.py`)

### 5.1. Luồng thực thi tổng thể từ đầu đến cuối
1. **Khối `if __name__ == "__main__":`** sinh mảng ngẫu nhiên `A` gồm $10000$ phần tử, rồi gọi `parallel_mergesort(A)`.
2. **Hàm `parallel_mergesort(A)`**:
   * Đếm số nhân CPU bằng `os.cpu_count()` để tính hai ngưỡng dừng tạo luồng: `sort_threshold` và `merge_threshold`.
   * Tạo **hai bản sao giống hệt nhau** của `A`: `src = list(A)` và `dst = list(A)` (kỹ thuật *Double Buffering*).
   * Gọi `_parallel_mergesort_into(src, dst, 0, n, ...)` với cam kết: *sau khi chạy xong, kết quả đã sắp xếp sẽ nằm gọn trong mảng tham số thứ 2 (`dst`)*.
   * Trả về `dst`.
3. **Hàm `_parallel_mergesort_into(src, dst, start, end, ...)`**:
   * Nếu đoạn nhỏ hơn hoặc bằng `sort_threshold` $\rightarrow$ giao cho hàm tuần tự `_sequential_mergesort_into`.
   * Ngược lại, chia đôi `[start, end)` tại `mid`.
   * **Mẹo đảo vai trò bộ đệm:** Khi gọi đệ quy cho 2 nửa, nó truyền `(dst, src)` thay vì `(src, dst)`! Nhờ đó, sau khi 2 nửa chạy xong song song, kết quả đã sắp xếp của 2 nửa sẽ nằm sẵn trong `src[start:mid]` và `src[mid:end]`.
   * Chờ luồng trái xong (`t_left.join()`).
   * Gọi `parallel_merge` để trộn `src[start:mid]` và `src[mid:end]` ghi thẳng vào `dst[start:end]`.
4. **Hàm `parallel_merge(...)`**:
   * Nếu mảng 1 ngắn hơn mảng 2 (`n1 < n2`) $\rightarrow$ đổi chỗ 2 mảng để luôn chia đôi mảng dài hơn.
   * Nếu mảng 2 rỗng $\rightarrow$ chép mảng 1 vào `C`.
   * Nếu tổng kích thước `n1 + n2 <= threshold` $\rightarrow$ dùng `sequential_merge`.
   * Ngược lại, tìm trung vị `median = A[a_start + m]`, tìm `m2` trong `B` bằng `binary_search`, ghi `median` vào `C[c_start + m + m2]`, rồi tạo luồng chạy song song 2 nhánh trái và phải.
5. **Quay về `main`:** Nhận `ketqua` và in ra `len(ketqua)`, `ketqua[0]`, `ketqua[-1]`.

### 5.2. Mô phỏng từng bước chạy (Dry Run)

#### Ví dụ A: Mô phỏng cơ chế Double Buffering (`src`/`dst`) của `_parallel_mergesort_into`
Giả sử $A = [9, 2, 7, 1]$, `sort_threshold = 1`.
* **Khởi tạo:** `src = [9, 2, 7, 1]`, `dst = [9, 2, 7, 1]`.
* **Tầng 0:** Gọi `_parallel_mergesort_into(src, dst, 0, 4)` (muốn kết quả cuối nằm ở `dst[0:4]`):
  * `mid = 2`. Đảo tham số `(dst, src)` cho 2 nhánh con:
    * **Nhánh trái (Tầng 1):** `_parallel_mergesort_into(dst, src, 0, 2)` (muốn kết quả nằm ở `src[0:2]`):
      * `mid = 1`. Đảo lại `(src, dst)` cho 2 lá:
        * Lá `[0:1]`: `n = 1` $\rightarrow$ dừng (giá trị `9` đã có sẵn ở `dst[0]`).
        * Lá `[1:2]`: `n = 1` $\rightarrow$ dừng (giá trị `2` đã có sẵn ở `dst[1]`).
      * Trộn `dst[0:1]` (`[9]`) và `dst[1:2]` (`[2]`) vào `src[0:2]` $\Rightarrow$ `src[0:2] = [2, 9]`.
    * **Nhánh phải (Tầng 1, chạy song song):** `_parallel_mergesort_into(dst, src, 2, 4)` (muốn kết quả nằm ở `src[2:4]`):
      * Lá `[2:3]` (`[7]`) và `[3:4]` (`[1]`) đã có sẵn ở `dst[2]` và `dst[3]`.
      * Trộn `dst[2:3]` và `dst[3:4]` vào `src[2:4]` $\Rightarrow$ `src[2:4] = [1, 7]`.
  * Sau `join()`, `src` hiện là `[2, 9, 1, 7]`.
  * **Bước trộn tầng 0:** Trộn `src[0:2]` (`[2, 9]`) và `src[2:4]` (`[1, 7]`) vào `dst[0:4]`.
  * Kết quả: `dst = [1, 2, 7, 9]`.

#### Ví dụ B: Mô phỏng từng bước `parallel_merge` (ví dụ giống Slide L4 trang 26)
Trộn $A = [2, 3, 4, 6, 9]$ (`a_start=0, a_end=5`) và $B = [0, 1, 5, 7, 8]$ (`b_start=0, b_end=5`) vào `C` kích thước $10$ tại `c_start = 0`, giả sử `threshold = 2`:

1. **Lần gọi gốc:** $n_1 = 5, n_2 = 5$.
   * $m = 5 // 2 = 2 \implies \text{median} = A[2] = 4$.
   * `binary_search(B, 0, 5, 4)`:
     * `lo=0, hi=5` $\rightarrow$ `mid=2`, `B[2]=5 >= 4` $\rightarrow$ `hi=2`.
     * `lo=0, hi=2` $\rightarrow$ `mid=1`, `B[1]=1 < 4` $\rightarrow$ `lo=2`.
     * Kết thúc: trả về `m2 = 2 - 0 = 2`.
   * Đặt trung vị: `c_mid = 0 + 2 + 2 = 4` $\implies$ **`C[4] = 4`**.
   * **Fork-Join:**
     * **Luồng trái:** Trộn $A[0:2] = [2, 3]$ và $B[0:2] = [0, 1]$ vào $C$ bắt đầu từ `0`.
     * **Luồng phải:** Trộn $A[3:5] = [6, 9]$ và $B[2:5] = [5, 7, 8]$ vào $C$ bắt đầu từ `5`.
2. **Bên trong Luồng trái:** $A' = [2, 3], B' = [0, 1]$, `c_start = 0`.
   * $m = 2 // 2 = 1 \implies \text{median} = 3$.
   * `binary_search([0, 1], 3)` $\rightarrow$ `m2 = 2`.
   * Đặt `C[0 + 1 + 2] = C[3] = 3`.
   * Nhánh trái con: trộn `[2]` và `[0, 1]` vào `C[0:3]` $\Rightarrow$ `C[0]=0, C[1]=1, C[2]=2`.
   * Nhánh phải con: trộn `[]` và `[]` $\Rightarrow$ dừng.
   * **Kết quả vùng trái:** `C[0..3] = [0, 1, 2, 3]`.
3. **Bên trong Luồng phải:** $A' = [6, 9]$ ($n_1=2$), $B' = [5, 7, 8]$ ($n_2=3$), `c_start = 5`.
   * Vì $n_1 < n_2$, code gốc hoán đổi vai trò: mảng dài là $[5, 7, 8]$, mảng ngắn là $[6, 9]$.
   * $m = 3 // 2 = 1 \implies \text{median} = 7$.
   * `binary_search([6, 9], 7)` $\rightarrow$ `m2 = 1` (vì $6 < 7 \le 9$).
   * Đặt `C[5 + 1 + 1] = C[7] = 7`.
   * Nhánh trái con: trộn `[5]` và `[6]` vào `C[5:7]` $\Rightarrow$ `C[5]=5, C[6]=6`.
   * Nhánh phải con: trộn `[8]` và `[9]` vào `C[8:10]` $\Rightarrow$ `C[8]=8, C[9]=9`.
   * **Kết quả vùng phải:** `C[5..9] = [5, 6, 7, 8, 9]`.
4. **Sau khi `join()`:** Toàn bộ mảng `C = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]`.

---

## 6. Phân tích chi tiết từng hàm và từng dòng lệnh (code gốc)

### 6.1. Phần khai báo đầu file
```python
from __future__ import annotations
import os
import random
import threading
```
* `from __future__ import annotations`: Cho phép dùng cú pháp chú thích kiểu hiện đại như `list[int]` hay `int | None` trên các phiên bản Python cũ hơn (Python 3.7--3.9). *Không cần thiết với sinh viên.*
* `import os`: Chỉ dùng để gọi `os.cpu_count()` lấy số nhân CPU.
* `import random`: Dùng `random.randint(...)` để sinh $10000$ số ngẫu nhiên theo đề bài.
* `import threading`: Thư viện đa luồng chuẩn của Python, dùng để cài đặt mô hình Fork-Join.

### 6.2. Hàm `binary_search(arr, start, end, target)`
* **Mục đích:** Tìm số lượng phần tử nhỏ hơn hẳn `target` trong đoạn `arr[start:end]`.
* **Đầu vào:** Mảng đã sắp xếp `arr`, phạm vi `[start, end)` (nửa mở: gồm `start`, không gồm `end`), giá trị cần tìm `target`.
* **Đầu ra:** Số nguyên `m2` nằm trong đoạn $[0, \text{end} - \text{start}]$.
* **Nơi gọi:** Được gọi bên trong `parallel_merge`.
* **Phân tích từng dòng:**
  * `lo = start`, `hi = end`: Khởi tạo hai đầu khoảng tìm kiếm. Lưu ý `hi = end` (không phải `end - 1`) vì vị trí chèn có thể nằm sau cả phần tử cuối cùng.
  * `while lo < hi:`: Lặp cho tới khi khoảng thu hẹp về đúng 1 điểm duy nhất (`lo == hi`).
  * `mid = (lo + hi) // 2`: Lấy chỉ số giữa (chia lấy nguyên).
  * `if arr[mid] < target: lo = mid + 1`: Nếu phần tử giữa nhỏ hơn `target`, chắc chắn vị trí cần tìm nằm bên phải `mid` (từ `mid + 1` trở đi).
  * `else: hi = mid`: Ngược lại (`arr[mid] >= target`), vị trí chèn có thể là chính `mid` hoặc bên trái `mid`, nên thu hẹp `hi = mid`.
  * `return lo - start`: Trả về **độ lệch tương đối** (số lượng phần tử `< target` tính từ `start`), chứ không trả về chỉ số tuyệt đối `lo`.
* **Nếu sửa/bỏ lệnh:**
  * Nếu viết `return lo` thay vì `return lo - start`: Sai nghiêm trọng khi `start > 0` vì `c_mid = c_start + m + m2` sẽ bị cộng dư `start`!
  * Nếu viết `hi = mid - 1` thay vì `hi = mid`: Có thể bỏ sót vị trí `mid` đúng.
* **Lỗi sinh viên hay mắc:** Nhầm lẫn giữa tìm kiếm phần tử có tồn tại hay không (`while lo <= hi`) với tìm vị trí chèn (`while lo < hi`), dẫn đến vòng lặp vô hạn hoặc trả về `-1`.

### 6.3. Hàm `sequential_merge(A, a_start, a_end, B, b_start, b_end, C, c_start)`
* **Mục đích:** Trộn tuần tự hai đoạn đã sắp xếp `A[a_start:a_end]` và `B[b_start:b_end]` vào `C` từ `c_start`.
* **Nơi gọi:** Gọi trong `parallel_merge` (khi đoạn nhỏ hơn ngưỡng) và trong `_sequential_mergesort_into`.
* **Phân tích từng nhóm dòng:**
  * `p1 = a_start; p2 = b_start; p3 = c_start`: 3 chỉ số chạy trên `A`, `B`, `C` (giống slide L4 trang 9).
  * Vòng `while p1 < a_end and p2 < b_end`: So sánh `A[p1] <= B[p2]`, chọn phần tử nhỏ hơn đưa vào `C[p3]` rồi tăng chỉ số tương ứng và tăng `p3`. *(Dùng `<=` giúp thuật toán ổn định — giữ nguyên thứ tự tương đối của các phần tử bằng nhau).*
  * Hai vòng `while` sau: Một trong hai mảng sẽ cạn trước; hai vòng này chép nốt các phần tử còn thừa của mảng kia sang `C`.
* **Lỗi sinh viên hay mắc:** Quên hai vòng `while` chép phần còn lại, hoặc quên tăng `p3 += 1` làm các phần tử bị ghi đè lên cùng một ô.

### 6.4. Hàm `parallel_merge(A, a_start, a_end, B, b_start, b_end, C, c_start, threshold)`
* **Mục đích:** Trộn song song hai đoạn đã sắp xếp vào `C` theo thuật toán slide L4 trang 27.
* **Phân tích từng nhóm dòng:**
  * `n1 = a_end - a_start; n2 = b_end - b_start`: Tính độ dài 2 đoạn.
  * `if n1 < n2: ...`: Đổi chỗ vai trò 2 đoạn để đoạn `A` luôn dài hơn hoặc bằng `B`. Nếu bỏ khối này thuật toán vẫn đúng, nhưng nếu giữ thì cân bằng cây đệ quy tốt hơn.
  * `if n1 == 0: return` và `if n2 == 0: C[c_start : c_start + n1] = A[a_start:a_end]; return`: Trường hợp cơ sở. Nếu bỏ sẽ gây lỗi truy cập chỉ số ngoài mảng (`IndexError`) khi lấy `A[a_start + m]`.
  * `if n1 + n2 <= threshold: sequential_merge(...); return`: Điểm chuyển sang tuần tự để tránh tạo quá nhiều luồng.
  * `m = n1 // 2; median = A[a_start + m]`: Lấy trung vị của đoạn `A`.
  * `m2 = binary_search(B, b_start, b_end, median)`: Tìm số phần tử `< median` trong đoạn `B`.
  * `c_mid = c_start + m + m2; C[c_mid] = median`: Ghi trung vị vào đúng vị trí trong `C`.
  * `t_left = threading.Thread(...); t_left.start()`: **Fork** — giao nửa trái cho luồng con chạy.
  * `parallel_merge(A, a_start + m + 1, a_end, B, b_start + m2, b_end, C, c_mid + 1, threshold)`: Luồng hiện tại tự chạy nửa phải (tiết kiệm được 1 luồng thay vì tạo 2 luồng con mà luồng cha ngồi chơi).
  * `t_left.join()`: **Join** — đợi luồng con hoàn thành rồi mới thoát hàm.
* **Lỗi sinh viên hay mắc:**
  * Quên `+ 1` ở `a_start + m + 1` hoặc `c_mid + 1` $\rightarrow$ lặp vô hạn hoặc ghi đè lên `median`.
  * Nhầm thành `b_start + m2 + 1` (do chép nguyên lỗi typo trên slide) $\rightarrow$ bị mất phần tử `B[b_start + m2]`!

### 6.5. Các hàm `_sequential_mergesort_into` và `_parallel_mergesort_into`
* **Mục đích:** Thực hiện chia đôi và sắp xếp đệ quy dùng kỹ thuật bộ đệm kép (`src`, `dst`).
* **Điểm mấu chốt cần hiểu:**
  * Điều kiện `if end - start <= 1: return`: Tại sao không cần copy `src` sang `dst` ở đây? Vì lúc khởi tạo ở hàm ngoài, cả `src` và `dst` đã được copy giống hệt `A` ngay từ đầu!
  * Dòng gọi đệ quy truyền đảo ngược `(dst, src)`: Vì bước trộn ở cuối hàm cần đọc từ `src` và ghi ra `dst`, nên hai lời gọi đệ quy bên trong phải có nhiệm vụ sắp xếp xong và đặt kết quả vào `src` (tức tham số thứ 2 phải là `src`).
* **Nếu bỏ hoặc viết sai thứ tự `(src, dst)`:** Hàm trộn sẽ trộn trên dữ liệu chưa được sắp xếp $\rightarrow$ kết quả sai hoàn toàn!

### 6.6. Hàm `parallel_mergesort(A, ...)` và khối `if __name__ == "__main__":`
* Tạo `sort_threshold` và `merge_threshold` tự động theo số nhân CPU (tối thiểu 64).
* Khởi tạo `src = list(A)` và `dst = list(A)` rồi kích hoạt `_parallel_mergesort_into`.
* Trong `main`: Sinh mảng 10000 số nguyên từ $0$ đến $100000$, gọi sắp xếp, rồi in kích thước, phần tử đầu `ketqua[0]` và phần tử cuối `ketqua[-1]`.

---

## 7. Đánh giá những điểm phức tạp, chưa hợp lý của code gốc

| Tiêu chí | Đánh giá code gốc của AI Agent (`nhom_06_bt_3.py`) |
| :--- | :--- |
| **1. Độ chính xác** | **Rất tốt (100% chính xác).** Xử lý tốt các trường hợp biên, phần tử trùng lặp, tránh được Data Race và sửa đúng lỗi chỉ số của slide. |
| **2. Mức độ phù hợp với slide** | **Khá sát về thuật toán cốt lõi**, nhưng cấu trúc cài đặt khác xa mã giả trong slide do chèn thêm nhiều kỹ thuật tối ưu hóa nâng cao. |
| **3. Độ phức tạp & khó hiểu** | **Quá phức tạp để viết tay trên giấy thi:** Có tới **6 hàm**, hàm `parallel_merge` nhận **9 tham số**, có kỹ thuật hoán đổi bộ đệm kép `(dst, src)` cực kỳ dễ gây nhầm lẫn logic. |
| **4. Kỹ thuật nâng cao không cần thiết** | • `from __future__ import annotations` và Type Hints (`list[int]`, `int | None`).<br>• Kỹ thuật Double Buffering (`src`/`dst` đảo nhau ở mỗi tầng đệ quy).<br>• Tách riêng hẳn hàm `_sequential_mergesort_into` lặp lại cấu trúc đệ quy.<br>• Tính toán `os.cpu_count()` và 2 loại ngưỡng riêng biệt (`sort_threshold`, `merge_threshold`).<br>• Bước hoán đổi 6 biến cùng lúc `A, a_start, a_end, B, b_start, b_end = ...`. |
| **5. Những phần có thể rút gọn** | • Bỏ Double Buffering, dùng cắt mảng Python (`A[:mid]`, `A[mid:]`) kết hợp với 1 mảng kết quả `C` giống hệt mã giả slide L4.<br>• Thay 2 ngưỡng phức tạp bằng **1 biến `depth` (độ sâu tối đa được phép tạo luồng)**, ví dụ `depth = 3` (tối đa $2^3 = 8$ luồng chạy song song).<br>• Gộp phần song song và tuần tự của Merge Sort vào cùng 1 hàm `parallel_mergesort` $\rightarrow$ rút từ 6 hàm xuống chỉ còn **4 hàm ngắn gọn**. |

---

## 8. Code phiên bản đơn giản hóa dành cho sinh viên

Phiên bản dưới đây (cũng được lưu ở tệp `nhom_06_bt_3_simple.py`) giữ nguyên **100% bản chất thuật toán Parallel Merge Sort + Parallel Merge** trong slide L4, chạy nhanh và chính xác với $n = 10000$, nhưng ngắn gọn hơn một nửa và bạn hoàn toàn có thể tự suy luận để viết lại bằng tay trong phòng thi.

```python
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


# Chương trình chính
if __name__ == "__main__":
    n = 10000
    A = [random.randint(0, 100000) for _ in range(n)]

    ketqua = parallel_mergesort(A, depth=3)

    print(len(ketqua))
    print(ketqua[0])
    print(ketqua[-1])
```

---

## 9. Giải thích chi tiết code phiên bản mới

### 9.1. Cấu trúc tổng thể
Chương trình chỉ còn đúng **4 hàm** theo thứ tự từ cơ bản đến hoàn chỉnh (dễ đọc từ trên xuống dưới):
1. `binary_search(B, target)`: Công cụ hỗ trợ tìm vị trí chèn.
2. `sequential_merge(A, B, C, pos)`: Trộn tuần tự (chạy khi dừng tách luồng).
3. `parallel_merge(A, B, C, pos, depth)`: Thuật toán trộn song song của slide L4.
4. `parallel_mergesort(A, depth)`: Thuật toán sắp xếp trộn song song chính.

### 9.2. Phân tích từng điểm nổi bật trong phiên bản mới
* **Trong `binary_search(B, target)`:** Chỉ cần 2 tham số thay vì 4 tham số. Không còn phép trừ `lo - start` dễ nhầm lẫn.
* **Trong `parallel_merge(A, B, C, pos, depth)`:**
  * Tham số chỉ còn 5 (so với 9 ở code gốc).
  * Hai đoạn base case dùng vòng `for` đơn giản chép từng phần tử vào `C[pos + i]` — rất tự nhiên với sinh viên mới học.
  * Khi tách nhánh trái: `A[:m]` (các phần tử trước `m`) và `B[:m2]` (các phần tử nhỏ hơn `median`), ghi vào `C` bắt đầu từ `pos`.
  * Khi tách nhánh phải: `A[m + 1:]` (các phần tử sau `m`, bỏ qua `A[m]` vì đã đặt vào `C[c_mid]`) và `B[m2:]` (các phần tử từ `m2` trở đi), ghi vào `C` bắt đầu từ `c_mid + 1`.
  * **Tại sao không cần hoán đổi `A` và `B` khi `len(A) < len(B)`?** Đúng như slide L4 trang 28 phân tích: mỗi bước đệ quy, mảng $A$ luôn giảm đi một nửa; ngay khi $A$ rỗng là gặp base case và kết thúc ngay, nên số tầng đệ quy luôn là $O(\log n)$ mà không cần viết thêm khối hoán đổi phức tạp.
* **Trong `parallel_mergesort(A, depth=3)`:**
  * **Tại sao có biến `left_res = [None]` và hàm nhỏ `run_left()`?** Trong Python, `threading.Thread` không thể trực tiếp lấy giá trị `return` của hàm. Ta tạo một chiếc "hộp" (list 1 phần tử `left_res = [None]`) để luồng con đặt kết quả vào `left_res[0]`, rồi sau khi `t.join()`, luồng chính lấy ra dùng.
  * **Tại sao chọn `depth = 3`?** Ở tầng gốc (`depth = 3`), chương trình tách thành 2 luồng; mỗi luồng lại tách tiếp ở `depth = 2` (4 luồng) và `depth = 1` (8 luồng). Khi `depth == 0`, thuật toán ngừng tạo luồng mới và chạy tuần tự. Nhờ vậy, kể cả với $n = 10000$ (hay $100000$), tổng số luồng chạy song song luôn ổn định ở mức tối đa 8 luồng — rất nhẹ cho máy tính!
  * Lưu ý ở bước 3: Khi `depth == 0`, lệnh `parallel_merge(..., depth=0)` sẽ lập tức chạy vào nhánh `if depth <= 0: sequential_merge(...)`, giúp code ngắn gọn mà không cần lặp lại nhánh `if/else` lần nữa!

### 9.3. So sánh nhanh giữa Code gốc và Code phiên bản mới

| Điểm so sánh | Code gốc của AI Agent | Code phiên bản đơn giản hóa |
| :--- | :--- | :--- |
| Số lượng hàm | 6 hàm | **4 hàm** |
| Số tham số của `parallel_merge` | 9 tham số | **5 tham số** |
| Cơ chế quản lý bộ nhớ | Double Buffering (`src`, `dst` đảo liên tục) | Cắt mảng trực quan (`A[:mid]`, `A[mid:]`) + 1 mảng đích `C` |
| Kiểm soát số lượng luồng | Dùng `os.cpu_count()` + 2 biến threshold | Dùng đúng **1 biến `depth`** giảm dần (`depth - 1`) |
| Thư viện cần nhớ | `annotations`, `os`, `random`, `threading` | Chỉ cần `random`, `threading` |
| Khả năng viết tay trên giấy thi | Rất khó nhớ, dễ sai chỉ số | **Dễ suy luận, viết trôi chảy từng bước** |

### 9.4. Mẹo ghi nhớ thứ tự triển khai khi làm bài thi
Hãy nhớ theo trình tự **4 viên gạch từ nhỏ đến lớn**:
1. **Tìm vị trí** (`binary_search`) $\rightarrow$ 2. **Trộn thường** (`sequential_merge`) $\rightarrow$ 3. **Trộn song song** (`parallel_merge`) $\rightarrow$ 4. **Sắp xếp song song** (`parallel_mergesort`).

---

## 10. Hướng dẫn tư duy để tự viết code bằng giấy trong phòng thi

Khi đi thi (không có máy tính, không có code mẫu), hãy làm đúng theo quy trình **7 bước** sau:

### Bước 1: Đọc đề bài cần gạch chân những thông tin gì?
* Tên thuật toán yêu cầu: *Merge Sort song song (theo cách đã học)* $\rightarrow$ bắt buộc phải có **Parallel Merge** dùng Binary Search, không chỉ song song hóa phần chia mảng!
* Kích thước dữ liệu: *$10000$ phần tử ngẫu nhiên* $\rightarrow$ cần `random.randint` và cần giới hạn số luồng (`depth`) để chạy thực tế không bị treo.
* Yêu cầu in kết quả: kích thước, phần tử đầu, phần tử cuối.

### Bước 2: Xác định Đầu vào (Input) và Đầu ra (Output)
* Input: Mảng `A` gồm `n` số nguyên.
* Output: Mảng `ketqua` đã sắp xếp tăng dần; in 3 dòng `len(ketqua)`, `ketqua[0]`, `ketqua[-1]`.

### Bước 3: Nhận diện kiến thức lý thuyết cần dùng
* Thấy "Merge Sort song song" $\rightarrow$ nhớ ngay 2 từ khóa của môn học: **Divide-and-Conquer (Chia để trị)** + **Fork-Join (Tạo nhánh - Đồng bộ)**.
* Thấy "Trộn song song" $\rightarrow$ nhớ ngay bộ ba: **Trung vị (`m`) + Tìm kiếm nhị phân (`m2`) + Đặt vào vị trí `pos + m + m2`**.

### Bước 4: Chia bài toán thành các việc nhỏ (Top-Down)
Đừng cố viết ngay từ dòng 1! Hãy vẽ nhanh ra nháp 4 hộp:
* Hộp 1: Chia đôi mảng `A`, sắp xếp song song 2 nửa, rồi trộn lại $\rightarrow$ hàm `parallel_mergesort`.
* Hộp 2: Trộn 2 mảng đã sắp xếp song song $\rightarrow$ hàm `parallel_merge`.
* Hộp 3: Tìm vị trí chèn trong mảng đã sắp xếp $\rightarrow$ hàm `binary_search`.
* Hộp 4: Trộn tuần tự khi hết `depth` $\rightarrow$ hàm `sequential_merge`.

### Bước 5: Viết nháp mã giả & kiểm tra công thức chỉ số trên 1 ví dụ siêu nhỏ
Trên giấy nháp, hãy tự vẽ ví dụ $A = [2, 5, 8]$ và $B = [1, 6]$:
* $m = 3 // 2 = 1 \implies \text{median} = A[1] = 5$.
* Trong $B = [1, 6]$, có $1$ số nhỏ hơn $5$ (là số $1$) $\implies m_2 = 1$.
* Vị trí của số $5$ trong kết quả: `pos + 1 + 1 = pos + 2` (đúng là ô thứ 3, sau số $1$ và $2$!).
* Nửa trái cần trộn: `A[:1]` (`[2]`) và `B[:1]` (`[1]`) $\rightarrow$ ghi vào `pos`.
* Nửa phải cần trộn: `A[2:]` (`[8]`) và `B[1:]` (`[6]`) $\rightarrow$ ghi vào `pos + 2 + 1`.
Chỉ mất 30 giây vẽ nháp như vậy, bạn **không bao giờ** sợ nhầm `+1` hay `-1`!

### Bước 6: Chuyển mã giả thành code theo khung mẫu (Template)
Hầu hết các bài Chia để trị song song trong môn học này (như Reduce, Prefix Sum, Parallel Merge, Parallel Mergesort, Parallel Quicksort) đều tuân theo chung **1 khung mẫu Fork-Join** sau:

```python
def ham_song_song(du_lieu, ..., depth):
    # 1. Trường hợp cơ sở (Base case)
    if dieu_kien_dung:
        return ket_qua_co_so

    # 2. Nếu hết độ sâu song song -> xử lý tuần tự (nếu cần)
    if depth <= 0:
        return ham_tuan_tu(du_lieu, ...)

    # 3. Chia bài toán thành 2 phần độc lập (trái & phải)
    phan_trai, phan_phai = chia_doi(du_lieu)

    # 4. Fork-Join: luồng phụ làm nhánh trái, luồng chính làm nhánh phải
    t = threading.Thread(target=ham_song_song, args=(phan_trai, ..., depth - 1))
    t.start()                                    # Fork
    ham_song_song(phan_phai, ..., depth - 1)     # Luồng chính tự làm nhánh phải
    t.join()                                     # Join (BẮT BUỘC!)

    # 5. Kết hợp kết quả (nếu cần)
```

### Bước 7: Tự kiểm tra lỗi trên giấy trước khi nộp bài (Checklist 5 điểm)
1. **Kiểm tra Base case:** Đã xử lý mảng rỗng (`len == 0`) và mảng 1 phần tử (`len <= 1`) chưa?
2. **Kiểm tra `join()`:** Mỗi lệnh `t.start()` đã có đúng một lệnh `t.join()` đi kèm trước khi dùng kết quả của luồng đó chưa?
3. **Kiểm tra Race-free:** Nhánh trái và nhánh phải có ghi đè lên cùng một vị trí trong mảng `C` không? (Nhánh trái ghi từ `pos` đến `c_mid - 1`, trung vị ở `c_mid`, nhánh phải từ `c_mid + 1` $\rightarrow$ không trùng!).
4. **Kiểm tra dừng đệ quy của `parallel_merge`:** Mảng `A` trong hai lời gọi đệ quy (`A[:m]` và `A[m+1:]`) có chắc chắn ngắn hơn `A` ban đầu không? (Có, vì bỏ đi ít nhất 1 phần tử là `A[m]`).
5. **Kiểm tra đúng yêu cầu đề:** Đã sinh đủ `10000` phần tử và in đủ 3 dòng theo đề chưa?

---

## 11. Tổng hợp kiến thức, cú pháp và logic quan trọng cần ghi nhớ

### 11.1. Bảng công thức độ phức tạp (Thường hỏi trong đề thi lý thuyết)

| Thuật toán | Công thức truy hồi Work $W(n)$ | Kết quả Work | Công thức truy hồi Depth $D(n)$ | Kết quả Depth |
| :--- | :--- | :--- | :--- | :--- |
| Merge Sort tuần tự | $T(n) = 2T(n/2) + \Theta(n)$ | $\Theta(n \log n)$ | — | — |
| Parallel Mergesort (dùng Merge tuần tự) | $W(n) = 2W(n/2) + O(n)$ | $O(n \log n)$ | $D(n) = D(n/2) + O(n)$ | $O(n)$ *(kém)* |
| **Parallel Merge** | $W(n) = W(n_1) + W(n-n_1) + O(\log n)$ | **$O(n)$** | $D(n) = D(n/2) + O(\log n)$ | **$O(\log^2 n)$** |
| **Parallel Mergesort (dùng Parallel Merge)** | $W(n) = 2W(n/2) + O(n)$ | **$O(n \log n)$** | $D(n) = D(n/2) + O(\log^2 n)$ | **$O(\log^3 n)$** |

*(Lưu ý theo slide L4 trang 31: Độ sâu Parallel Merge có thể cải tiến xuống $O(\log n)$, khi đó Parallel Mergesort đạt $O(\log^2 n)$, nhưng với bản cài đặt chuẩn trong bài giảng thì là $O(\log^2 n)$ cho Merge và $O(\log^3 n)$ cho Mergesort).*

### 11.2. Các công thức chỉ số "Vàng" trong Parallel Merge (0-based)
* Trung vị của $A$: `m = len(A) // 2`, giá trị `median = A[m]`.
* Tìm kiếm nhị phân trên $B$: `m2 = binary_search(B, median)` (trả về số lượng phần tử $< \text{median}$).
* Vị trí đặt trung vị trong $C$: `c_mid = pos + m + m2`.
* Nhánh trái: `A[:m]`, `B[:m2]`, ghi vào `pos`.
* Nhánh phải: `A[m + 1:]`, `B[m2:]`, ghi vào `c_mid + 1`.

### 11.3. Cú pháp Python cốt lõi cần thuộc
* Tạo luồng (Fork): `t = threading.Thread(target=ten_ham, args=(tham_so_1, tham_so_2))` rồi gọi `t.start()`.
* Đợi luồng (Join): `t.join()`.
* Tạo mảng rỗng kích thước `n`: `C = [0] * n`.
* Cắt mảng (Slicing): `A[:m]` (từ $0$ đến $m-1$), `A[m+1:]` (từ $m+1$ đến hết).
* Chia lấy phần nguyên: `mid = n // 2`.
* Sinh mảng $10000$ số ngẫu nhiên: `A = [random.randint(0, 100000) for _ in range(10000)]`.

---

## 12. Câu hỏi tự kiểm tra khả năng hiểu và vận dụng

Hãy tự trả lời các câu hỏi sau (không nhìn lại tài liệu phía trên) để kiểm tra mức độ nắm bài của bạn:

1. **Hiểu bản chất lý thuyết:**
   Tại sao trong Parallel Mergesort, nếu ta đã chạy đệ quy song song hai nửa trái/phải rồi mà vẫn dùng hàm `sequential_merge` thì thuật toán vẫn chưa đạt khả năng mở rộng (scalability) tốt? Hãy viết hệ thức độ sâu $D(n)$ để chứng minh.

2. **Kiểm tra hiểu về Data Race (Slide L5):**
   Trong hàm `parallel_merge`, hai luồng cùng ghi vào một mảng dùng chung `C`. Tại sao chương trình lại **không bị Data Race** (race-free)? Điều gì xảy ra nếu ta vô tình viết nhầm tham số vị trí của nhánh phải từ `c_mid + 1` thành `c_mid`?

3. **Thực hành chạy tay (Dry Run):**
   Cho hai mảng đã sắp xếp $A = [3, 7, 10, 14]$ và $B = [1, 5, 10, 12, 20]$, cần trộn vào mảng `C` bắt đầu từ `pos = 0`.
   * Giá trị `m`, `median`, `m2`, và `c_mid` ở bước đầu tiên là bao nhiêu?
   * Hai mảng con truyền cho nhánh trái và nhánh phải là gì?

4. **Phát hiện lỗi code (Debugging):**
   Một sinh viên viết hàm `binary_search` như sau:
   ```python
   def binary_search(B, target):
       lo = 0
       hi = len(B) - 1
       while lo < hi:
           mid = (lo + hi) // 2
           if B[mid] < target:
               lo = mid + 1
           else:
               hi = mid
       return lo
   ```
   Hãy thử chạy với `B = [1, 2, 3]` và `target = 10`. Kết quả bị sai như thế nào và cần sửa dòng nào?

5. **Phát hiện lỗi đồng bộ:**
   Trong hàm `parallel_mergesort`, nếu ta lỡ đặt dòng `t.join()` xuống **sau** lệnh `parallel_merge(left_sorted, right_sorted, C, 0, depth)` thì lỗi gì sẽ xảy ra?

6. **Tư duy cải tiến / vận dụng:**
   Nếu đề bài thay đổi thành yêu cầu **sắp xếp giảm dần** thay vì tăng dần, bạn cần thay đổi chính xác những dấu so sánh nào trong 4 hàm của phiên bản code đơn giản hóa?