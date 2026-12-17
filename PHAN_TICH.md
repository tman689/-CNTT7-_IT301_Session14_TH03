# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tạo đơn | Số điện thoại (`str`, bỏ mọi khoảng trắng, 10 chữ số, bắt đầu bằng 0); dòng thuốc (`str`, dạng `MÃ xSL` cách nhau dấu phẩy, mã 2-8 chữ cái/chữ số, SL từ 1 đến 10) | `Đã tạo đơn DT0004.` | Số điện thoại sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Bẫy 2 (thiếu x, SL 0 hoặc 11, mã quá ngắn, ký tự lạ, dòng rỗng giữa hai dấu phẩy): `Lỗi: Dòng thuốc sai dạng: <phần sai>`. Bẫy 1 (`PARA x1, VITC x2, para x3`): `Lỗi: Thuốc lặp trong đơn: PARA`. Bẫy 3: đơn lỗi không lấy mã đơn, đơn sau vẫn là số liền sau |
| 2. Tra cứu theo khách | Số điện thoại (`str`), rồi chọn menu phụ `1` hoặc `2` | `1`: `Các đơn: DT0001, DT0003` (theo thứ tự tạo). `2`: `Mua nhiều nhất: VITC (4)` (cộng SL qua mọi đơn, bằng nhau lấy thuốc xuất hiện trước) | Bẫy 4: khách không còn đơn: `Lỗi: Khách <số> chưa có đơn`. Số điện thoại sai: thông báo số điện thoại như trên. Chọn phụ ngoài 1, 2: `Lựa chọn không hợp lệ.` |
| 3. Hủy đơn | Mã đơn (`str`, không phân biệt hoa thường, bỏ khoảng trắng hai đầu) | `Đã hủy đơn của khách 0912345678.` | Bẫy 4: đơn không có hoặc đã hủy: `Lỗi: Không có đơn <MÃ>` |
| 4. Thoát | Không có | `Đang lưu 3 đơn. Tạm biệt!` (số đơn còn lại trong sổ) rồi dừng | Lựa chọn ngoài 1-4: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` rồi in lại menu |

Bẫy 5 (chuỗi nhà thuốc): tra đơn của khách là một lần tra `by_phone`, không duyệt toàn bộ đơn.

## 2. Luồng chương trình

```
book = make_book()   # orders: mã đơn -> (số điện thoại, [(thuốc, SL)]); by_phone: số điện thoại -> [mã đơn]; next
lặp mãi:
    in menu chính, đọc lựa chọn
    "1": đọc số điện thoại, dòng thuốc
         add_order:
             phone = bỏ khoảng trắng; sai dạng thì báo lỗi
             items = parse_items(dòng thuốc):
                 tách theo dấu phẩy; mỗi phần: không khớp "MÃ xSL" hoặc SL ngoài 1..10 thì báo "Dòng thuốc sai dạng: <phần>"
                 mã (in hoa) đã có trong set thì báo "Thuốc lặp trong đơn: <MÃ>"; chưa có thì thêm vào set và vào list
             (đến đây dữ liệu đã hợp lệ) mã đơn = "DT" + next (4 chữ số); next += 1
             orders[mã đơn] = (phone, items); by_phone.setdefault(phone, []).append(mã đơn)
         in "Đã tạo đơn <mã>."; ValueError thì in "Lỗi: <thông báo>"
    "2": đọc số điện thoại, đọc chọn phụ
         "1": orders_of = by_phone.get(phone); rỗng thì báo "Khách <số> chưa có đơn"; in các mã đơn
         "2": cộng SL từng thuốc qua các đơn của khách (chỉ đơn của khách đó), lấy thuốc có tổng lớn nhất,
              bằng nhau giữ thuốc đến trước
         khác: in "Lựa chọn không hợp lệ."
    "3": đọc mã đơn; không có trong orders thì báo "Không có đơn <MÃ>";
         ngược lại bỏ khỏi orders, bỏ khỏi list của khách trong by_phone (list rỗng thì xóa khóa), in số điện thoại
    "4": in "Đang lưu <n> đơn. Tạm biệt!", thoát
    khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
```

Mọi `ValueError` được bắt trong vòng lặp nên chương trình không dừng vì lỗi dữ liệu.

## 3. Hai dict sau từng thao tác

Ký hiệu: A = `0912345678`, B = `0987654321`. Đơn viết gọn `DT0001 = (A, PARA2 VITC1)`.

| Thao tác | orders | by_phone |
|---|---|---|
| Sổ mẫu `make_book()` (next = 4) | DT0001 = (A, PARA2 VITC1); DT0002 = (B, AMOX1); DT0003 = (A, VITC3) | A: [DT0001, DT0003]; B: [DT0002] |
| 2 → A → 1: `Các đơn: DT0001, DT0003` | không đổi | không đổi |
| 2 → A → 2: `Mua nhiều nhất: VITC (4)` | không đổi | không đổi |
| 1 → B, `PARA x1, VITC x2, para x3`: lỗi thuốc lặp PARA | không đổi (next vẫn 4) | không đổi |
| 1 → B, `AMOX 2`: lỗi sai dạng | không đổi (next vẫn 4) | không đổi |
| 1 → `0987 654 321`, `AMOX x2`: tạo DT0004 (next = 5) | thêm DT0004 = (B, AMOX2) | B: [DT0002, DT0004] |
| 2 → `0900000000` → 1: lỗi chưa có đơn | không đổi | không đổi |
| 3 → `dt0001`: hủy | bỏ DT0001 | A: [DT0003] |
| 3 → `DT0009`: lỗi không có đơn | không đổi | không đổi |
| 2 → A → 1: `Các đơn: DT0003` | không đổi | không đổi |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

**Tạo mã đơn sau khi kiểm tra xong dữ liệu.** `next` chỉ tăng khi đơn chắc chắn được ghi. Nếu lấy mã trước rồi mới kiểm tra, đơn lỗi vẫn làm `next` tăng và mã đơn bị nhảy (ví dụ sau DT0003 lỗi một lần thì đơn kế tiếp thành DT0005), hoặc sổ chứa đơn nửa vời, phải tự hoàn tác. Kiểm tra trước thì khi lỗi chưa có gì bị thay đổi.

**Big-O.** Gọi N là tổng số đơn của cả chuỗi, k là số đơn của một khách (k nhỏ hơn nhiều so với N).

| | Duyệt list toàn bộ đơn | Dict `by_phone` |
|---|---|---|
| Tra đơn của một khách | O(N): xét từng đơn xem có đúng số điện thoại không | O(1) trung bình để tìm khách, cộng O(k) để sao chép k mã đơn |
| 3.000 lần tra trên 30.000 đơn | khoảng 3.000 × 30.000 = 90 triệu lần so sánh | khoảng 3.000 × 10 = 30.000 bước |
| Tạo đơn | O(1) (append) | O(1) trung bình (`setdefault` và append) |
| Hủy đơn | O(N) để tìm đơn | O(1) tìm đơn trong `orders`, O(k) gỡ khỏi list của khách |
| Kiểm tra thuốc lặp trong một đơn | O(d²) nếu so từng cặp | O(d) với set (d là số dòng thuốc trong đơn) |

Đổi lại, dict tốn thêm bộ nhớ cho chỉ mục `by_phone` (O(N) mã đơn), nhưng đây là cái giá nhỏ so với việc tra không còn phụ thuộc vào quy mô chuỗi nhà thuốc.