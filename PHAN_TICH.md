# Phân tích và thiết kế: gợi ý combo dùng hết voucher

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `find_combo_brute` | `prices: list[int]`, `voucher: int` | `tuple[int, int]` — cặp `(i, j)` đầu tiên theo hai vòng lặp (`i < j`), `prices[i] > 0`, `prices[j] > 0`, `prices[i] + prices[j] == voucher` | - Bẫy 1 (1 dịch vụ giá `voucher/2`): `None`; 2 dịch vụ khác vị trí cùng giá: trả `(i, j)` với `i < j`<br>- Bẫy 2 (giá `<= 0`): bỏ qua, không ghép (`None` nếu chỉ ghép được với phần tử `<= 0`)<br>- Bẫy 3 (`prices` rỗng hoặc `< 2` phần tử): `None`<br>- Bẫy 4: trả `None` đúng khi `find_combo_hash` trả `None` |
| `find_combo_hash` | `prices: list[int]`, `voucher: int` | `tuple[int, int]` — một cặp `(i, j)` hợp lệ (`i < j`), gặp sớm nhất theo chỉ số `j` duyệt một lượt; khi trùng giá giữ vị trí đầu tiên | - Bẫy 1: tra trước ghi sau nên không tự ghép (`None` nếu chỉ có một dịch vụ 480 với voucher 960); có 2 dịch vụ 250 thì trả `(i, j)`<br>- Bẫy 2 (giá `<= 0`): bỏ qua ngay, không tra và không ghi vào `seen`<br>- Bẫy 3 (`prices` rỗng): `None`<br>- Bẫy 4 & 5: cùng kết luận có/không với vét cạn; chạy 100.000 dịch vụ × 30 voucher trong < 2 giây |
| `suggest` | `services: list[tuple[str, int]]`, `voucher: int` | `str` — `"Voucher <v>: <tên_i> + <tên_j> (<giá_i> + <giá_j>)"` theo thứ tự `i < j` (dùng `find_combo_hash`) | Khi `find_combo_hash` trả `None` (Bẫy 1, 2, 3): `"Voucher <v>: chưa có combo phù hợp"` |
| `suggest_all` | `services: list[tuple[str, int]]`, `vouchers: list[int]` | `list[str]` — từng dòng gợi ý theo đúng thứ tự `vouchers`, cuối cùng thêm `"Có combo: <a>/<b> voucher"` | - Bẫy 3 (`services == []`): mọi voucher in `chưa có combo phù hợp`, dòng cuối `"Có combo: 0/<len(vouchers)> voucher"`<br>- Bẫy 3 (`vouchers == []`): `["Có combo: 0/0 voucher"]`<br>- Bẫy 5 (100.000 dịch vụ, 30 voucher): tách `clean_prices` 1 lần và tra mỗi voucher $O(n)$, hoàn thành trong < 2 giây |

## 2. Quy trình bốn bước

1. **Bước 1 — Lời giải vét cạn (`find_combo_brute`)**:
   - Dùng hai vòng lặp lồng nhau `i` từ `0` đến `n - 1` và `j` từ `i + 1` đến `n - 1`.
   - Bỏ qua các vị trí có `prices[i] <= 0` hoặc `prices[j] <= 0`. Nếu `prices[i] + prices[j] == voucher` thì trả `(i, j)`; duyệt hết không thấy thì trả `None`.
   - Đơn giản, dễ chứng minh đúng, nhưng chi phí $O(n^2)$.

2. **Bước 2 — Phần việc lặp thừa của lời giải vét cạn**:
   - Với mỗi dịch vụ đứng sau `j`, vét cạn thực chất chỉ cần trả lời một câu hỏi: *"Trong các dịch vụ hợp lệ trước vị trí `j`, có dịch vụ nào có giá bằng đúng `need = voucher - prices[j]` không?"*
   - Thay vì nhớ các mức giá đã đi qua, vét cạn lặp lại phép quét tuyến tính qua toàn bộ cặp `(i, j)` nên cùng một mức giá bị so sánh lại tới $O(n)$ lần.

3. **Bước 3 — Kỹ thuật được chọn và lý do không chọn hai con trỏ**:
   - **Chọn bảng băm (`dict`) duyệt một lượt (`find_combo_hash`)**: dùng `seen = {}` lưu `giá -> vị trí đầu tiên đã gặp`. Khi xét `(j, price)`, chỉ cần một phép tra `need in seen` tốn $O(1)$ trung bình thay vì quét lại toàn bộ phần trước.
   - **Nguyên tắc tra trước, ghi sau**: kiểm tra `need in seen` *trước* khi thêm `price` vào `seen` giúp đảm bảo `i < j` và tuyệt đối không ghép một dịch vụ với chính nó (Bẫy 1), đồng thời vẫn ghép đúng khi có 2 dịch vụ khác vị trí cùng giá (ví dụ `250 + 250 = 500`).
   - **Lý do không chọn hai con trỏ**: kỹ thuật hai con trỏ đòi hỏi mảng phải **được sắp xếp tăng dần** theo giá:
     - Đề bài yêu cầu **không được xếp lại** danh sách dịch vụ theo thứ tự hiển thị của khách sạn; nếu tạo bản sao `(giá, vị trí_gốc)` để sắp xếp thì vẫn mất $O(n \log n)$ thời gian và $O(n)$ bộ nhớ — chậm hơn bảng băm $O(n)$ cả về thời gian lẫn độ gọn của code.
     - Ngoài ra, với 30 voucher liên tiếp trên 100.000 dịch vụ, bảng băm tra trực tiếp trên danh sách gốc giữ nguyên chỉ số `i, j` không cần ánh xạ lại.

4. **Bước 4 — Cách đối chiếu**:
   - Giữ nguyên `find_combo_brute` làm bản chuẩn (*oracle*).
   - Sinh tự động hàng trăm bộ dữ liệu ngẫu nhiên nhỏ (400 bộ trong `test_combo_voucher.py`, có đủ giá `0`, âm, trùng nhau, rỗng, 1 phần tử).
   - Với mọi bộ dữ liệu kiểm tra 2 điều kiện:
     1. `(find_combo_brute(prices, voucher) is None) == (find_combo_hash(prices, voucher) is None)` (Bẫy 4).
     2. Nếu `find_combo_hash` trả `(i, j)` thì phải thỏa `0 <= i < j < len(prices)`, `prices[i] > 0`, `prices[j] > 0`, và `prices[i] + prices[j] == voucher`.

## 3. Giải thuật find_combo_hash và lưu đồ

### Các bước giải thuật

- **B1.** Khởi tạo từ điển rỗng `seen = {}` (ánh xạ `mức giá -> chỉ số xuất hiện đầu tiên`).
- **B2.** Duyệt từng phần tử `(j, price)` trong `enumerate(prices)` theo thứ tự từ trái sang phải (`j = 0, 1, ..., n - 1`):
  - **B2.1.** Nếu `price <= 0` (dịch vụ chưa có giá): bỏ qua, chuyển sang phần tử kế tiếp.
  - **B2.2.** Tính giá bù cần tìm: `need = voucher - price`.
  - **B2.3 (Tra trước).** Nếu `need in seen`: trả về ngay cặp `(seen[need], j)` và kết thúc (vì `seen[need] < j`, hai dịch vụ khác nhau và đều có giá `> 0`).
  - **B2.4 (Ghi sau).** Nếu `price not in seen`: ghi `seen[price] = j` (chỉ giữ vị trí xuất hiện đầu tiên của mức giá đó).
- **B3.** Nếu kết thúc vòng lặp mà không tìm thấy cặp nào: trả về `None`.

### Lưu đồ

```mermaid
flowchart TD
    Start(["Bắt đầu: prices, voucher"]) --> Init["seen = {}, j = 0"]
    Init --> CheckEnd{"j < len(prices)?"}
    CheckEnd -- "Không" --> RetNone(["Trả về None"])
    CheckEnd -- "Có" --> ReadP["price = prices[j]"]
    ReadP --> CheckPos{"price <= 0?"}
    CheckPos -- "Có (chưa có giá)" --> IncJ["j = j + 1"]
    CheckPos -- "Không" --> CalcNeed["need = voucher - price"]
    CalcNeed --> Lookup{"need in seen?"}
    Lookup -- "Có" --> RetPair(["Trả về (seen[need], j)"])
    Lookup -- "Không" --> CheckDup{"price not in seen?"}
    CheckDup -- "Có" --> Store["seen[price] = j"]
    CheckDup -- "Không" --> IncJ
    Store --> IncJ
    IncJ --> CheckEnd
```

## 4. Chạy tay voucher 730 và 500

Danh sách giá của kịch bản: `prices = [150, 320, 480, 0, 250, 600, 410, 250]`.

### Trường hợp 1 — `voucher = 730`

| j | Giá | need | seen trước khi tra | Kết quả |
|---:|---:|---:|---|---|
| 0 | 150 | 580 | `{}` | Không thấy → ghi `seen[150] = 0` → `seen = {150: 0}` |
| 1 | 320 | 410 | `{150: 0}` | Không thấy → ghi `seen[320] = 1` → `seen = {150: 0, 320: 1}` |
| 2 | 480 | 250 | `{150: 0, 320: 1}` | Không thấy → ghi `seen[480] = 2` → `seen = {150: 0, 320: 1, 480: 2}` |
| 3 | 0 | — | `{150: 0, 320: 1, 480: 2}` | Bỏ qua vì `price <= 0` → `seen` không đổi |
| 4 | 250 | 480 | `{150: 0, 320: 1, 480: 2}` | Thấy `480` tại `seen[480] = 2` → **trả `(2, 4)`** (`Spa + Tour nửa ngày`, `480 + 250`) |

*(Lưu ý: `find_combo_brute` trả `(1, 6)` là `320 + 410`, còn `find_combo_hash` gặp `(2, 4)` trước vì `j = 4 < 6`; cả hai cặp đều hợp lệ.)*

### Trường hợp 2 — `voucher = 500`

| j | Giá | need | seen trước khi tra | Kết quả |
|---:|---:|---:|---|---|
| 0 | 150 | 350 | `{}` | Không thấy → ghi `seen[150] = 0` → `seen = {150: 0}` |
| 1 | 320 | 180 | `{150: 0}` | Không thấy → ghi `seen[320] = 1` → `seen = {150: 0, 320: 1}` |
| 2 | 480 | 20 | `{150: 0, 320: 1}` | Không thấy → ghi `seen[480] = 2` → `seen = {150: 0, 320: 1, 480: 2}` |
| 3 | 0 | — | `{150: 0, 320: 1, 480: 2}` | Bỏ qua vì `price <= 0` → `seen` không đổi |
| 4 | 250 | 250 | `{150: 0, 320: 1, 480: 2}` | Không thấy `250` (không tự ghép!) → ghi `seen[250] = 4` → `seen = {150: 0, 320: 1, 480: 2, 250: 4}` |
| 5 | 600 | -100 | `{150: 0, 320: 1, 480: 2, 250: 4}` | Không thấy → ghi `seen[600] = 5` → `seen = {..., 600: 5}` |
| 6 | 410 | 90 | `{150: 0, 320: 1, 480: 2, 250: 4, 600: 5}` | Không thấy → ghi `seen[410] = 6` → `seen = {..., 410: 6}` |
| 7 | 250 | 250 | `{150: 0, 320: 1, 480: 2, 250: 4, 600: 5, 410: 6}` | Thấy `250` tại `seen[250] = 4` → **trả `(4, 7)`** (`Tour nửa ngày + Tour đêm`, `250 + 250`) |

## 5. Bộ dữ liệu thử

Gọi `P = [150, 320, 480, 0, 250, 600, 410, 250]`. Bảng dưới phủ đủ 5 bẫy (Bẫy 1–5) kèm kết quả chạy thực tế trên Python `3.14.10`:

| Đầu vào | Mong đợi | `find_combo_brute` | `find_combo_hash` |
|---|---|---|---|
| `P, voucher = 730` *(nhiều cặp hợp lệ — Bẫy 4)* | Có cặp hợp lệ: brute `(1, 6)`, hash `(2, 4)` | `(1, 6)` | `(2, 4)` |
| `P, voucher = 500` *(2 dịch vụ cùng giá 250 — Bẫy 1)* | `(4, 7)` | `(4, 7)` | `(4, 7)` |
| `P, voucher = 960` *(chỉ có 1 dịch vụ 480, không tự ghép — Bẫy 1)* | `None` | `None` | `None` |
| `P, voucher = 150` *(giá 0 không được ghép với 150 — Bẫy 2)* | `None` | `None` | `None` |
| `[-50, 300, 250], voucher = 250` *(giá âm bị bỏ qua — Bẫy 2)* | `None` | `None` | `None` |
| `[], voucher = 500` *(danh sách dịch vụ rỗng — Bẫy 3)* | `None` | `None` | `None` |
| `[250, 100, 250, 250], voucher = 500` *(giữ vị trí đầu khi trùng giá — Bẫy 4)* | `(0, 2)` | `(0, 2)` | `(0, 2)` |
| `prices = [1..100000], 30 voucher ([10^9]*29 + [199999])` *(dữ liệu lớn — Bẫy 5)* | 29 `None` + `(99998, 99999)` trong < 2 giây | Quá chậm ($O(n^2)$) | `suggest_all` xong trong **525.1 ms** (`1/30 voucher`, cặp `(99998, 99999)`) |

## 6. Độ phức tạp

Gọi $n$ là số dịch vụ trong danh sách và $m$ là số voucher của khách:

| Hàm | Thời gian (trung bình) | Thời gian (xấu nhất) | Bộ nhớ phụ |
|---|---|---|---|
| `find_combo_brute` | $O(n^2)$ | $O(n^2)$ | $O(1)$ |
| `find_combo_hash` | $O(n)$ | $O(n^2)$ *(hiếm, đụng độ băm xấu nhất)* | $O(n)$ *(từ điển `seen` lưu tối đa $n$ mức giá)* |
| `suggest_all` (dùng `find_combo_hash`) | $O(m \cdot n)$ | $O(m \cdot n^2)$ | $O(n + m)$ |

### Ước lượng số cặp vét cạn phải xét với $n = 100.000$

- Với **1 voucher** (trường hợp không có combo phù hợp), `find_combo_brute` phải xét toàn bộ các cặp $(i, j)$ với $0 \le i < j < n$:
  $$\frac{n(n - 1)}{2} = \frac{100.000 \times 99.999}{2} = 4.999.950.000 \approx 5 \times 10^9 \text{ cặp.}$$
- Với **30 voucher** (như trong kịch bản khách có 30 voucher), tổng số cặp lên tới gần $1{,}5 \times 10^{11}$ cặp — trong Python sẽ tốn hàng giờ và chắc chắn vượt xa giới hạn 2 giây.
- Trong khi đó, `find_combo_hash` chỉ duyệt tối đa $100.000$ phần tử cho mỗi voucher (tối đa $3 \times 10^6$ bước cho 30 voucher), giảm khối lượng công việc xuống khoảng **50.000 lần** và chạy thực tế chỉ mất **~0,53 giây** (đạt yêu cầu dưới 2 giây).
