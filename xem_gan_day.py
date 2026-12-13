"""Mục "Sản phẩm đã xem gần đây" trên ứng dụng Tiki, dùng deque có giới hạn."""


from collections import deque


class RecentlyViewed:
    """Giữ tối đa limit sản phẩm đã xem gần nhất, mới nhất trước; xem lại sản phẩm đã có thì đưa nó lên đầu."""

    def __init__(self, limit):
        if type(limit) is not int or limit < 1:
            raise ValueError("Giới hạn phải là số nguyên dương")
        self._items = deque(maxlen=limit)          # mới nhất ở bên trái

    def view(self, product):
        """Ghi nhận khách vừa xem product (mã đã bỏ khoảng trắng hai đầu và đổi sang chữ in hoa)."""
        normalized_code = product.strip().upper()
        if not normalized_code:
            return
        # Nếu sản phẩm đã nằm ngay đầu danh sách thì không cần thao tác thêm: O(1)
        if self._items and self._items[0] == normalized_code:
            return
        # Kiểm tra và xóa phần tử trùng trong deque: O(N) với N = limit
        if normalized_code in self._items:
            self._items.remove(normalized_code)
        # Thêm vào đầu trái (mới nhất): O(1); nếu đầy, deque(maxlen) tự bỏ đầu phải (cũ nhất)
        self._items.appendleft(normalized_code)

    def items(self):
        """List mã sản phẩm, mới nhất trước."""
        # Sao chép toàn bộ deque sang list theo thứ tự từ trái sang phải: O(N)
        return list(self._items)

    def set_limit(self, limit):
        """Đổi giới hạn; giới hạn nhỏ hơn thì chỉ giữ các sản phẩm mới nhất."""
        if type(limit) is not int or limit < 1:
            raise ValueError("Giới hạn phải là số nguyên dương")
        # Tạo deque mới vì thuộc tính maxlen của deque là chỉ đọc; lấy tối đa limit phần tử đầu (mới nhất): O(min(len, limit))
        new_items = deque(maxlen=limit)
        for code in self._items:
            if len(new_items) == limit:
                break
            new_items.append(code)
        self._items = new_items

    def clear(self):
        """Xóa toàn bộ lịch sử xem."""
        # clear() xóa sạch phần tử nhưng vẫn giữ nguyên maxlen hiện tại: O(N)
        self._items.clear()


if __name__ == "__main__":
    history = RecentlyViewed(3)
    for product in ("SP01", "sp02", " SP03 ", "SP04", "SP02", "   "):
        history.view(product)
        print(f"Xem {product!r:9} -> {history.items()}")
    history.set_limit(2)
    print("Giới hạn 2:", history.items())
    history.set_limit(5)
    history.view("SP09")
    print("Giới hạn 5, xem SP09:", history.items())
