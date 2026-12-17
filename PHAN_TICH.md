# Bài 13: Phát hiện yêu cầu đặt xe bị gửi lặp trên Xanh SM

## 1. Phân tích Input / Output

Mỗi phần tử đầu vào là chuỗi `"mã khách>điểm đến"`. Trước khi so sánh, `normalize` bỏ khoảng trắng ở hai đầu và chuyển chuỗi thành chữ hoa. Danh sách được duyệt theo thứ tự thời gian; kết quả là cặp vị trí (đếm từ 1) của lần xuất hiện đầu tiên và lần lặp sớm nhất theo vị trí lần lặp.

| Trường hợp | Input ví dụ | `first_repeat_v1` / `first_repeat_v2` | `repeat_message` |
|---|---|---|---|
| Thông thường, có lặp | `["A", "B", "B"]` | `(2, 3)` | `Yêu cầu thứ 3 (B) lặp lại yêu cầu thứ 2.` |
| Không có lặp | `["A", "B", "C"]` | `None` | `Không có yêu cầu lặp trong 3 yêu cầu.` |
| Danh sách rỗng | `[]` | `None` | `Không có yêu cầu lặp trong 0 yêu cầu.` |
| Một phần tử | `["A"]` | `None` | `Không có yêu cầu lặp trong 1 yêu cầu.` |
| Lặp sớm nhất theo vị trí lặp | `["A", "B", "B", "A"]` | `(2, 3)` | Lần lặp ở vị trí 3 được chọn, không phải lần lặp ở vị trí 4. |
| Khác chữ hoa/thường, thừa khoảng trắng | `["KH002>HOANKIEM", " kh002>hoankiem "]` | `(1, 2)` | `Yêu cầu thứ 2 (KH002>HOANKIEM) lặp lại yêu cầu thứ 1.` |
| Quy mô lớn | 200.000 yêu cầu, bản sao ở cuối | Cặp vị trí đúng trong thời gian tuyến tính ở giải pháp băm | Phải hoàn tất dưới 1 giây theo yêu cầu bài. |

Hai hàm tìm kiếm không sửa danh sách đầu vào. Trường hợp lặp sớm nhất được đảm bảo bằng cách duyệt lần lượt các vị trí lặp từ trái sang phải và dừng ngay khi tìm thấy phần tử đã xuất hiện.

## 2. Giải pháp 1 — So sánh lồng nhau

Với mỗi yêu cầu theo thời gian, lần lượt so sánh chuỗi đã chuẩn hóa với tất cả yêu cầu đứng trước nó. Dừng tại yêu cầu trùng đầu tiên; nếu duyệt hết danh sách thì không có lặp. Cách này đơn giản, không cần cấu trúc dữ liệu phụ nhưng tốn thời gian bậc hai.

**Minh họa** trên `["KH001>NOIBAI", "KH002>HOANKIEM", "KH003>MYDINH", "kh002>hoankiem ", "KH001>NOIBAI"]`:

- Vị trí 1: chưa có phần tử đứng trước.
- Vị trí 2 (`KH002>HOANKIEM`): so với vị trí 1, khác.
- Vị trí 3 (`KH003>MYDINH`): so với vị trí 1 và 2, đều khác.
- Vị trí 4 chuẩn hóa thành `KH002>HOANKIEM`: khác vị trí 1, trùng vị trí 2; trả `(2, 4)` và dừng. Vị trí 5 không cần xét.

**Mã giả**

```text
cho i từ 0 đến n - 1:
    current = normalize(requests[i])
    cho j từ 0 đến i - 1:
        nếu current == normalize(requests[j]):
            trả (j + 1, i + 1)
trả None
```

Độ phức tạp: `O(n²)` thời gian, `O(1)` bộ nhớ phụ (không tính chuỗi chuẩn hóa tạm thời).

## 3. Giải pháp 2 — Bảng băm (`dict`)

Duyệt yêu cầu một lần, dùng dict ánh xạ chuỗi đã chuẩn hóa tới vị trí xuất hiện đầu tiên. Nếu khóa đã có trong dict, trả ngay vị trí đã lưu và vị trí hiện tại; nếu chưa có thì lưu lại. Tra cứu dict có thời gian trung bình `O(1)`, phù hợp với lượng yêu cầu lớn.

**Minh họa** trên cùng ví dụ; mỗi cặp trong dict là `yêu_cầu_chuẩn_hóa: vị_trí_đầu_tiên`:

- Sau vị trí 1: `{"KH001>NOIBAI": 1}`.
- Sau vị trí 2: `{"KH001>NOIBAI": 1, "KH002>HOANKIEM": 2}`.
- Sau vị trí 3: `{"KH001>NOIBAI": 1, "KH002>HOANKIEM": 2, "KH003>MYDINH": 3}`.
- Vị trí 4 chuẩn hóa thành `KH002>HOANKIEM`, đã có giá trị `2`; trả `(2, 4)` và dừng. Vị trí 5 không cần xét.

**Mã giả**

```text
first_positions = dict rỗng
cho từng request tại vị trí i (đếm từ 1):
    key = normalize(request)
    nếu key có trong first_positions:
        trả (first_positions[key], i)
    first_positions[key] = i
trả None
```

Độ phức tạp trung bình: `O(n)` thời gian, `O(n)` bộ nhớ phụ. Trong trường hợp xấu lý thuyết của bảng băm, thời gian có thể cao hơn; với dict Python, tra cứu trung bình là hằng số.

## 4. Đo thời gian và số phép so sánh

Đo trên danh sách không lặp để tạo trường hợp xấu nhất cho giải pháp lồng nhau. Đo thời gian bằng `timeit`; số phép so sánh của giải pháp 1 là số lần so sánh hai chuỗi chuẩn hóa, còn giải pháp 2 đếm **lượt kiểm tra khóa** (`key in dict`) — không đồng nhất với số phép so sánh nội bộ mà Python thực hiện trong bảng băm.

Lưu đoạn sau thành `do_thoi_gian.py` hoặc dán vào Python để tự chạy. Mỗi lần đo thời gian chạy một lần cho mỗi kích thước; `timeit.repeat` lặp lại phép đo 3 lần và lấy thời gian thấp nhất.

```python
import platform
import sys
import timeit


def normalize(request):
    return request.strip().upper()


def nested_search(requests):
    for current_index in range(len(requests)):
        current_request = normalize(requests[current_index])
        for previous_index in range(current_index):
            if current_request == normalize(requests[previous_index]):
                return previous_index + 1, current_index + 1
    return None


def hash_search(requests):
    first_positions = {}
    for index, request in enumerate(requests):
        key = normalize(request)
        if key in first_positions:
            return first_positions[key], index + 1
        first_positions[key] = index + 1
    return None


def count_nested_comparisons(requests):
    comparisons = 0
    for current_index in range(len(requests)):
        current_request = normalize(requests[current_index])
        for previous_index in range(current_index):
            comparisons += 1
            if current_request == normalize(requests[previous_index]):
                return comparisons
    return comparisons


def count_hash_lookups(requests):
    lookups = 0
    first_positions = {}
    for index, request in enumerate(requests):
        key = normalize(request)
        lookups += 1
        if key in first_positions:
            return lookups
        first_positions[key] = index + 1
    return lookups


print("Python:", sys.version.replace("\n", " "))
print("Máy đo:", platform.platform(), platform.processor())
print("| n | V1 (giây, min 3 lần) | V2 (giây, min 3 lần) | So sánh V1 | Tra cứu khóa V2 |")
print("|---:|---:|---:|---:|---:|")
for size in (2000, 4000, 8000):
    requests = ["KH%06d>Q%d" % (index, index) for index in range(size)]
    v1_time = min(timeit.repeat(lambda: nested_search(requests), number=1, repeat=3))
    v2_time = min(timeit.repeat(lambda: hash_search(requests), number=1, repeat=3))
    print(
        "| %d | %.6f | %.6f | %d | %d |"
        % (
            size,
            v1_time,
            v2_time,
            count_nested_comparisons(requests),
            count_hash_lookups(requests),
        )
    )
```

**Bảng mẫu để điền kết quả đo thực tế** (các số liệu phụ thuộc máy và phiên bản Python):

| n | V1 (giây) | V2 (giây) | So sánh V1 | Tra cứu khóa V2 |
|---:|---:|---:|---:|---:|
| 2.000 |  |  | 1.999.000 | 2.000 |
| 4.000 |  |  | 7.998.000 | 4.000 |
| 8.000 |  |  | 31.996.000 | 8.000 |

**Phiên bản Python:** ____________________  
**Máy đo (hệ điều hành, CPU):** ____________________

## 5. So sánh và lựa chọn

| Tiêu chí | Giải pháp 1: so sánh lồng nhau | Giải pháp 2: dict |
|---|---|---|
| Thời gian (Big-O) | `O(n²)`; chuỗi dài `L` có thể nhân thêm chi phí chuẩn hóa/so sánh `O(L)`. | Trung bình `O(n)` lần tra cứu; tính cả chuẩn hóa là `O(n × L)`. |
| Bộ nhớ phụ (Big-O) | `O(1)` ngoài các chuỗi chuẩn hóa tạm thời. | `O(n)` để lưu các khóa và vị trí. |
| Kết quả đo | Điền từ script cho từng kích thước; phép so sánh tăng theo bình phương. | Điền từ script cho từng kích thước; số lượt tra cứu tăng tuyến tính. |
| Dễ đọc & bảo trì | Rất trực quan nhưng cần chú ý dừng theo vị trí lặp. | Ngắn gọn; cần hiểu dict và giữ đúng vị trí đầu tiên. |
| Mức phù hợp với bối cảnh | Không phù hợp với khoảng 200.000 yêu cầu/phút do thời gian tăng nhanh. | Phù hợp: một lượt duyệt, trả kết quả khi gặp lặp đầu tiên. |

**Kết luận:** `repeat_message` dùng giải pháp dict (`first_repeat_v2`). Bảng đo tại máy cụ thể sẽ cho thời gian thực tế, nhưng số phép toán tăng từ `O(n²)` ở giải pháp 1 đến trung bình `O(n)` ở giải pháp 2; vì vậy cách dùng dict phù hợp hơn rõ rệt với 200.000 yêu cầu và yêu cầu xử lý dưới một giây. Giải pháp lồng nhau vẫn hữu ích để minh họa và đối chiếu trên dữ liệu nhỏ.

## 6. Chạy tay

Quy ước: ở giải pháp 1, đếm một phép so sánh cho mỗi cặp chuỗi chuẩn hóa được kiểm tra. Ở giải pháp 2, đếm một lượt kiểm tra khóa `key in dict` cho mỗi yêu cầu; số này không phải số phép so sánh nội bộ của Python trong bảng băm. Dùng ví dụ:

```text
1. KH001>NOIBAI
2. KH002>HOANKIEM
3. KH003>MYDINH
4. kh002>hoankiem
5. KH001>NOIBAI
```

### Giải pháp 1: so sánh lồng nhau

| Vị trí đang xét | Chuỗi chuẩn hóa hiện tại | So sánh với các vị trí trước | Kết quả / trạng thái | Số so sánh bước này (lũy kế) |
|---:|---|---|---|---:|
| 1 | `KH001>NOIBAI` | Không có | Chưa phát hiện; danh sách đã xét: `[KH001>NOIBAI]` | 0 (0) |
| 2 | `KH002>HOANKIEM` | Khác vị trí 1 (`KH001>NOIBAI`) | Chưa phát hiện; danh sách đã xét: `[KH001>NOIBAI, KH002>HOANKIEM]` | 1 (1) |
| 3 | `KH003>MYDINH` | Khác vị trí 1; khác vị trí 2 | Chưa phát hiện; danh sách đã xét: `[KH001>NOIBAI, KH002>HOANKIEM, KH003>MYDINH]` | 2 (3) |
| 4 | `KH002>HOANKIEM` | Khác vị trí 1; trùng vị trí 2 | Dừng, trả `(2, 4)` | 2 (5) |

**Tổng:** 5 phép so sánh chuỗi. Vị trí 5 không được xét vì đã tìm thấy lần lặp sớm nhất tại vị trí 4.

### Giải pháp 2: bảng băm

| Vị trí | Khóa chuẩn hóa | Dict sau bước này (`khóa: vị trí đầu tiên`) | Kết quả / lượt kiểm tra khóa (lũy kế) |
|---:|---|---|---|
| 1 | `KH001>NOIBAI` | `{"KH001>NOIBAI": 1}` | Chưa có; thêm khóa. 1 lượt (1) |
| 2 | `KH002>HOANKIEM` | `{"KH001>NOIBAI": 1, "KH002>HOANKIEM": 2}` | Chưa có; thêm khóa. 1 lượt (2) |
| 3 | `KH003>MYDINH` | `{"KH001>NOIBAI": 1, "KH002>HOANKIEM": 2, "KH003>MYDINH": 3}` | Chưa có; thêm khóa. 1 lượt (3) |
| 4 | `KH002>HOANKIEM` | Không thay đổi | Đã có khóa với giá trị `2`; dừng, trả `(2, 4)`. 1 lượt (4) |

**Tổng:** 4 lượt kiểm tra khóa. Vị trí 5 không được xét. Khác với giải pháp lồng nhau, dict dùng băm để tra cứu; số phép so sánh nội bộ của bảng băm phụ thuộc triển khai và va chạm, nên bảng trên ghi số lượt tra cứu có thể đếm ổn định.
