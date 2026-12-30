"""Gợi ý combo hai dịch vụ dùng hết voucher trên iVIVU: vét cạn để đối chiếu, bảng băm để chạy thật."""


def clean_prices(services):
    """Có sẵn. Trả list giá theo đúng thứ tự của services (mỗi phần tử là bộ (tên, giá))."""
    return [price for name, price in services]


def find_combo_brute(prices, voucher):
    """Vét cạn: trả (i, j) đầu tiên với i < j, hai giá đều lớn hơn 0 và tổng bằng voucher; không có thì None."""
    total_services = len(prices)
    for i in range(total_services):
        # Bỏ qua dịch vụ chưa có giá (giá <= 0)
        if prices[i] <= 0:
            continue
        for j in range(i + 1, total_services):
            # Bỏ qua dịch vụ chưa có giá (giá <= 0)
            if prices[j] <= 0:
                continue
            if prices[i] + prices[j] == voucher:
                return i, j
    return None


def find_combo_hash(prices, voucher):
    """Duyệt một lượt với từ điển: trả (i, j) với i < j, hai giá đều lớn hơn 0 và tổng bằng voucher; không có thì None."""
    seen = {}
    for j, price in enumerate(prices):
        # Bỏ qua dịch vụ chưa có giá (giá <= 0)
        if price <= 0:
            continue
        need = voucher - price
        # Tra trước trong từ điển để tránh ghép dịch vụ với chính nó
        if need in seen:
            return seen[need], j
        # Ghi sau: chỉ lưu vị trí đầu tiên của mỗi mức giá
        if price not in seen:
            seen[price] = j
    return None


def _format_suggestion(services, prices, voucher):
    """Hàm phụ tạo dòng gợi ý và cờ có combo cho một voucher từ list giá đã tách sẵn."""
    pair = find_combo_hash(prices, voucher)
    if pair is None:
        return f"Voucher {voucher}: chưa có combo phù hợp", False
    first_index, second_index = pair
    first_name, first_price = services[first_index]
    second_name, second_price = services[second_index]
    return f"Voucher {voucher}: {first_name} + {second_name} ({first_price} + {second_price})", True


def suggest(services, voucher):
    """Dòng gợi ý cho một voucher: "Voucher 730: Spa + Tour nửa ngày (480 + 250)" hoặc "Voucher 960: chưa có combo phù hợp"."""
    line, _ = _format_suggestion(services, clean_prices(services), voucher)
    return line


def suggest_all(services, vouchers):
    """List dòng gợi ý cho từng voucher, thêm một dòng tổng "Có combo: <a>/<b> voucher"."""
    prices = clean_prices(services)
    lines = []
    matched_count = 0
    for voucher in vouchers:
        line, has_combo = _format_suggestion(services, prices, voucher)
        lines.append(line)
        if has_combo:
            matched_count += 1
    lines.append(f"Có combo: {matched_count}/{len(vouchers)} voucher")
    return lines


if __name__ == "__main__":
    services = [("Đưa đón sân bay", 150), ("Bữa tối", 320), ("Spa", 480), ("Thuê xe máy", 0),
                ("Tour nửa ngày", 250), ("Bữa tối trên du thuyền", 600), ("Massage chân", 410), ("Tour đêm", 250)]
    for line in suggest_all(services, [730, 500, 960, 150, 1080]):
        print(line)
    print(suggest_all([], [500]))
