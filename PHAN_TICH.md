# Phân tích và thiết kế: sản phẩm đã xem gần đây

## 1. Input / Output

| Phương thức | Đầu vào | Trả về / tác dụng | Trong các bẫy |
|---|---|---|---|
| `RecentlyViewed(limit)` | `limit: int` (số nguyên dương $\ge 1$) | Khởi tạo đối tượng với `self._items = deque(maxlen=limit)`, không trả về giá trị (`None`). | **Bẫy 3 (`limit = 1`):** khởi tạo hợp lệ, luôn chỉ giữ 1 sản phẩm mới nhất.<br>**Bẫy 5 (`0`, `-1`, `2.5`, `"3"`, `bool`):** ném `ValueError("Giới hạn phải là số nguyên dương")`. |
| `view(product)` | `product: str` (mã sản phẩm thô, có thể viết thường hoặc thừa khoảng trắng) | Trả về `None`. Chuẩn hóa mã (`strip().upper()`), đưa sản phẩm lên đầu danh sách; nếu đầy thì bỏ sản phẩm cũ nhất. | **Bẫy 1 (đã có trong danh sách):** xóa vị trí cũ rồi đưa lên đầu, không trùng mã, độ dài không đổi.<br>**Bẫy 2 (`"sp01"`, `" SP01 "`, `"   "`, `""`):** chuẩn hóa thành `"SP01"` (coi là cùng 1 sản phẩm); chuỗi rỗng/chỉ có khoảng trắng bị bỏ qua.<br>**Bẫy 3 (`limit = 1`):** sản phẩm mới thay thế luôn sản phẩm cũ.<br>**Bẫy 5 (200.000 lượt, `limit = 20`):** hoàn thành trong dưới 2 giây. |
| `items()` | Không có | Trả về `list[str]` chứa các mã sản phẩm theo thứ tự **mới nhất trước**. Nếu chưa xem gì hoặc vừa `clear()`, trả về `[]`. | Trả về bản sao `list` độc lập, luôn không có phần tử trùng và có độ dài $\le \text{limit}$. |
| `set_limit(limit)`, `clear()` | `set_limit`: `limit: int` ($\ge 1$)<br>`clear`: không có | Trả về `None`.<br>`set_limit`: cập nhật giới hạn tối đa của lịch sử.<br>`clear`: xóa sạch toàn bộ mã trong lịch sử, giữ nguyên `limit` hiện tại. | **Bẫy 4 (đổi giới hạn):** giảm (vd `4 -> 2`) chỉ giữ `limit` sản phẩm mới nhất; tăng (vd `2 -> 3`) giữ nguyên danh sách cũ và cho phép dài thêm tới giới hạn mới.<br>**Bẫy 5 (`limit` sai ở `set_limit`):** ném `ValueError("Giới hạn phải là số nguyên dương")` và **giữ nguyên** danh sách hiện có.<br>Sau `clear()`, gọi `view` tiếp sẽ ghi nhận bình thường với giới hạn hiện tại. |

## 2. Đầu nào là mới nhất; maxlen bỏ phía nào

- **Chọn đầu trái (chỉ số `0`) là "mới nhất":**
  - Khớp trực tiếp với định nghĩa của mã khởi đầu (`# mới nhất ở bên trái`) và yêu cầu hiển thị "mới nhất trước" của `items()`: chỉ cần `list(self._items)` mà không phải đảo ngược.
- **Cơ chế loại phần tử của `deque(maxlen=N)`:**
  - Khi dùng `appendleft(code)` để thêm sản phẩm vừa xem vào **đầu trái**, nếu `deque` đã đạt đủ `maxlen`, `deque` sẽ tự động loại bỏ phần tử ở **đầu phải** (đầu đối diện).
  - Vì đầu trái là mới nhất nên đầu phải chính là **sản phẩm cũ nhất** → khớp hoàn toàn với yêu cầu nghiệp vụ.
  - Ngược lại, nếu thêm nhầm phía bằng `append(code)` trong khi quy ước mới nhất ở đầu trái, `deque(maxlen=N)` sẽ bỏ nhầm phần tử ở đầu trái (sản phẩm mới nhất) và phá vỡ thứ tự hiển thị (lỗi thêm nhầm phía khi dùng `maxlen` trong Lesson 04, mục 4.2).

## 3. Các bước của view; chạy tay

**Các bước xử lý của `view(product)`:**

1. Chuẩn hóa mã: `normalized_code = product.strip().upper()`.
2. Nếu `normalized_code == ""` (mã rỗng hoặc chỉ có khoảng trắng): kết thúc ngay, không thay đổi danh sách.
3. Nếu danh sách không rỗng và phần tử đầu trái đã là `normalized_code` (`self._items[0] == normalized_code`): kết thúc ngay (tránh tìm và xóa không cần thiết).
4. Kiểm tra xem `normalized_code` đã có trong `self._items` chưa: nếu có, gọi `self._items.remove(normalized_code)` để gỡ bỏ bản cũ khỏi danh sách (đảm bảo không bị trùng và khi đưa lên đầu không làm mất nhầm sản phẩm khác do chạm `maxlen`).
5. Gọi `self._items.appendleft(normalized_code)` để đưa sản phẩm lên đầu trái (mới nhất). Nếu trước đó sản phẩm là mới và danh sách đã đầy `limit`, `deque` tự loại bỏ phần tử cũ nhất ở đầu phải.

**Chạy tay ví dụ mục 2.3 (`limit = 3`):**

| Lượt xem | Danh sách sau lượt |
|---|---|
| Ban đầu (`RecentlyViewed(3)`) | `[]` |
| `view("SP01")` | `['SP01']` |
| `view("sp02")` → chuẩn hóa `'SP02'` | `['SP02', 'SP01']` |
| `view(" SP03 ")` → chuẩn hóa `'SP03'` | `['SP03', 'SP02', 'SP01']` |
| `view("SP04")` → đầy 3, thêm trái bỏ phải (`'SP01'`) | `['SP04', 'SP03', 'SP02']` |
| `view("SP02")` → đã có, xóa `'SP02'` rồi `appendleft('SP02')` | `['SP02', 'SP04', 'SP03']` |

## 4. set_limit

- Thuộc tính `maxlen` của `collections.deque` là **chỉ đọc (read-only)** sau khi khởi tạo; gán trực tiếp `self._items.maxlen = limit` sẽ báo `AttributeError`.
- Cách thực hiện `set_limit(limit)`:
  1. Kiểm tra tính hợp lệ trước khi động tới dữ liệu: `if type(limit) is not int or limit < 1: raise ValueError("Giới hạn phải là số nguyên dương")`. Nếu sai, ném lỗi ngay nên `self._items` vẫn giữ nguyên vẹn.
  2. Tạo một `deque` mới với giới hạn mới: `new_items = deque(maxlen=limit)`.
  3. Duyệt `self._items` từ đầu trái sang đầu phải (từ mới nhất đến cũ nhất), `append` tối đa `limit` phần tử vào `new_items` rồi dừng.
  4. Gán `self._items = new_items`.
- **Lưu ý quan trọng tránh bẫy cắt nhầm:** không được viết `deque(self._items, maxlen=limit)` vì hàm tạo `deque(iterable, maxlen=limit)` thêm lần lượt bằng `append()`, nên khi `limit` giảm nó sẽ bỏ các phần tử đầu trái (mới nhất) và giữ lại các phần tử đầu phải (cũ nhất). Việc chỉ lấy tối đa `limit` phần tử đầu tiên từ trái sang đảm bảo giữ đúng các sản phẩm mới nhất khi giảm giới hạn, và giữ nguyên toàn bộ danh sách hiện có khi tăng giới hạn.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **1. Bẫy 1 (Xem lại sản phẩm đã có):** `limit=3`; xem `"A"`, `"B"`, `"C"`, `"A"` | `['A', 'C', 'B']` (độ dài 3, không trùng) | `['A', 'C', 'B']` |
| **2. Bẫy 2 (Chuẩn hóa & mã rỗng):** `limit=3`; xem `"sp01"`, `" SP01 "`, `"   "`, `""` | `['SP01']` | `['SP01']` |
| **3. Bẫy 3 (Giới hạn 1):** `limit=1`; xem `"A"`, `"B"` | `['B']` | `['B']` |
| **4. Bẫy 4 (Giảm rồi tăng giới hạn):** `limit=4`; xem `"A"`, `"B"`, `"C"`, `"D"` → `set_limit(2)` → `set_limit(3)` → xem `"E"`, `"F"` | Sau giảm: `['D', 'C']`; sau tăng và xem thêm: `['F', 'E', 'D']` | `['D', 'C']` và `['F', 'E', 'D']` |
| **5. Bẫy 5a (Giới hạn sai không làm hỏng danh sách):** tạo với `0`, `-1`, `2.5`, `"3"`; danh sách `['SP01']` gọi `set_limit(0)` | Đều ném `ValueError("Giới hạn phải là số nguyên dương")`; danh sách vẫn là `['SP01']` | Đều ném đúng `ValueError`, danh sách giữ nguyên `['SP01']` |
| **6. Bẫy 5b (Hiệu năng 200.000 lượt):** `limit=20`; xem `f"SP{k % 50}"` với `k = 0..199999`, lấy `items()[:2]` | `['SP49', 'SP48']`, thời gian < 2 giây | `['SP49', 'SP48']`, chạy hết **~0.13 giây** |
| **7. Xóa lịch sử (`clear`):** `limit=2`; xem `"A"` → `clear()` → `items()` → xem `"B"`, `"C"`, `"D"` | Sau `clear()`: `[]`; sau xem tiếp: `['D', 'C']` (vẫn giữ `limit=2`) | `[]` và `['D', 'C']` |

## 6. Độ phức tạp

- **Chi phí kiểm tra "sản phẩm đã có" trên `deque`:**
  - Phép `normalized_code in self._items` duyệt tuyến tính trên `deque`, tốn **tối đa N phép so sánh** (khi sản phẩm không có trong danh sách hoặc nằm ở cuối cùng) và trung bình khoảng **N/2 phép so sánh** nếu có mặt. Nếu trùng, `self._items.remove(normalized_code)` cũng quét tối đa **N** phần tử.
  - **Vì sao test dùng giới hạn 20 cho 200.000 lượt xem:** với `N = 20` (đúng bằng mặc định thực tế của mục "Đã xem gần đây" trên app Tiki), mỗi lượt xem chỉ thực hiện tối đa 20 phép so sánh chuỗi trong tầng C của CPython. Tổng 200.000 lượt chỉ tốn khoảng $4 \times 10^6$ phép so sánh đơn giản, chạy xong trong khoảng 0.13 giây — thấp hơn rất nhiều so với giới hạn 2 giây.

- **So sánh với cách dùng `list` và `insert(0, ...)`:**
  - Nếu dùng `list`: mỗi lượt xem thêm vào đầu bằng `insert(0, code)` phải **dịch toàn bộ các phần tử còn lại sang phải một vị trí** (tốn O(N) bước dịch bộ nhớ ngay cả khi sản phẩm không trùng), đồng thời phải tự kiểm tra độ dài và gọi `pop()` khi vượt `limit`. Nếu kết hợp `pop(0)` hoặc `insert(0, ...)` trên dữ liệu lớn hơn thì hiệu năng sụt giảm rõ rệt.
  - Dùng `collections.deque(maxlen=N)`: thao tác thêm đầu trái `appendleft` là **O(1)** (không phải dịch mảng), tự động cắt phần tử cũ nhất ở đầu phải khi đầy mà không cần tự quản lý chỉ số/độ dài. Đó là lý do Lesson 04 khuyến nghị dùng `deque` cho các bài toán cửa sổ trượt / lịch sử giới hạn theo hai đầu.

- **Bảng Big-O thời gian theo N (`N = limit`):**

| Phương thức | Độ phức tạp thời gian | Giải thích |
|---|---|---|
| `view(product)` | **O(N)** | Chuẩn hóa chuỗi O(1) theo độ dài mã; kiểm tra trùng (`in`) và xóa (`remove`) tối đa duyệt N phần tử; `appendleft` là O(1). (Trường hợp sản phẩm đã ở đầu là O(1).) |
| `items()` | **O(N)** | Chuyển toàn bộ tối đa N phần tử của `deque` sang `list`. |
| `set_limit(limit)` | **O(min(len, limit))** ≤ **O(N_cũ)** | Tạo `deque` mới và sao chép tối đa `min(số phần tử hiện có, limit)` phần tử từ đầu trái. |
| `clear()` | **O(N)** | Giải phóng các tham chiếu phần tử hiện có trong `deque`. |

- **Vì sao O(N) chấp nhận được khi N nhỏ:**
  - Trên ứng dụng thực tế, mục "Sản phẩm đã xem gần đây" chỉ hiển thị vài chục sản phẩm (mặc định `N = 20`). Với N nhỏ như vậy, O(N) trên `deque` cài bằng C trong Python chạy ở mức vài trăm nano-giây cho mỗi lượt xem, tiêu tốn bộ nhớ cực ít (không cần thêm bảng băm/cấu trúc phụ như `OrderedDict` hay danh sách liên kết đôi tự viết), code đơn giản và dễ bảo trì.
