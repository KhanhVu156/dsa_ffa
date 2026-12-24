class LoiCuPhap(Exception):         # ngoại lệ của riêng mình
    pass


def nhin(cap):
    return cap[0][0] if cap else None


def lay_loai(cap, *cac_loai):
    while nhin(cap) == "stop":      # bỏ các từ đệm như the, in
        cap.pop(0)
    if nhin(cap) not in cac_loai:
        raise LoiCuPhap(f"can {' / '.join(cac_loai)}")
    return cap.pop(0)[1]


def phan_tich(cap):
    cap = list(cap)                 # chép ra để không làm hỏng danh sách của bên gọi
    while nhin(cap) == "stop":
        cap.pop(0)
    chu_ngu = "player" if nhin(cap) == "verb" else lay_loai(cap, "noun")
    return chu_ngu, lay_loai(cap, "verb"), lay_loai(cap, "noun", "direction")


print(phan_tich([("verb", "eat"), ("stop", "the"), ("noun", "bear")]))
print(phan_tich([("noun", "princess"), ("verb", "go"), ("direction", "north")]))
try:
    phan_tich([("noun", "bear"), ("noun", "door")])
except LoiCuPhap as loi:
    print("Loi cu phap:", loi)
