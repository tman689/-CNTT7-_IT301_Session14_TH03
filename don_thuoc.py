"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""
import re

# Một dòng thuốc: mã 2-8 chữ cái/chữ số, khoảng trắng, chữ x (hoa thường), rồi số lượng
ITEM_PATTERN = re.compile(r"([A-Za-z0-9]{2,8})\s+[xX]\s*([0-9]+)")


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def clean_phone(phone_text):
    """Bỏ mọi khoảng trắng; số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0. Trả số đã làm sạch."""
    phone = "".join(phone_text.split())
    if len(phone) != 10 or not phone.startswith("0") or not all(ch in "0123456789" for ch in phone):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    items = []
    seen = set()  # set các mã thuốc đã gặp: kiểm tra lặp O(1)
    for part in text.split(","):
        part = part.strip()
        match = ITEM_PATTERN.fullmatch(part)  # dòng rỗng giữa hai dấu phẩy cũng không khớp
        if match is None:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        code = match.group(1).upper()
        qty = int(match.group(2))
        if qty < 1 or qty > 10:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        if code in seen:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")
        seen.add(code)
        items.append((code, qty))
    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    # Kiểm tra hết dữ liệu trước; lỗi thì thoát ở đây, chưa lấy mã đơn
    phone = clean_phone(phone_text)
    items = parse_items(items_text)
    # Dữ liệu hợp lệ mới lấy mã đơn liền sau
    order_code = f"DT{book['next']:04d}"
    book["next"] += 1
    book["orders"][order_code] = (phone, items)
    book["by_phone"].setdefault(phone, []).append(order_code)
    return order_code


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = clean_phone(phone_text)
    codes = book["by_phone"].get(phone)  # tra thẳng theo khách, không duyệt toàn bộ đơn
    if not codes:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(codes)


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    totals = {}  # mã thuốc -> tổng số lượng; dict giữ thứ tự xuất hiện đầu tiên
    for order_code in orders_of(book, phone_text):
        for medicine, qty in book["orders"][order_code][1]:
            totals[medicine] = totals.get(medicine, 0) + qty
    best = None
    for medicine, total in totals.items():
        if best is None or total > best[1]:  # chỉ thay khi lớn hơn hẳn: bằng nhau giữ thuốc đến trước
            best = (medicine, total)
    return best


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_code = order_text.strip().upper()
    if order_code not in book["orders"]:
        raise ValueError(f"Không có đơn {order_code}")
    phone, _ = book["orders"].pop(order_code)
    codes = book["by_phone"][phone]
    codes.remove(order_code)
    if not codes:  # khách hết đơn thì bỏ khỏi dict để tra cứu báo "chưa có đơn"
        del book["by_phone"][phone]
    return phone