import functools


def cam(ten_cam):                   # nhà máy: nhận tham số rồi trả về decorator
    def trang_tri(f):
        @functools.wraps(f)         # giữ lại tên và docstring của hàm gốc
        def boc(ten, mon):
            print("kiem tra", ten_cam)
            if ten == ten_cam:
                raise PermissionError(f"{ten} khong duoc lay do an")
            return f(ten, mon)
        return boc
    return trang_tri


@cam("admin")
@cam("user123")                     # gần def nhất: được bọc trước, chạy sau
def lay_do_an(ten, mon):
    """Lay do an trong kho."""
    return f"{ten} lay {mon}"


print(lay_do_an("an", "pizza"))
for ten in ("user123", "admin"):
    try:
        lay_do_an(ten, "pizza")
    except PermissionError as loi:
        print("PermissionError:", loi)
print(lay_do_an.__name__, "-", lay_do_an.__doc__)
