LOAI = {
    "direction": "north south east west down up left right back",
    "verb": "go stop kill eat",
    "stop": "the in of from at it",
    "noun": "door bear princess cabinet",
}
TU_VUNG = {tu: loai for loai, cac_tu in LOAI.items() for tu in cac_tu.split()}


def doi_so(s):
    try:
        return int(s)
    except ValueError:              # int("hell") ném ngoại lệ, ta bắt lấy
        return None


def quet(cau):
    ket_qua = []
    for tu in cau.split():
        if tu.lower() in TU_VUNG:
            ket_qua.append((TU_VUNG[tu.lower()], tu.lower()))
        elif doi_so(tu) is not None:
            ket_qua.append(("number", doi_so(tu)))
        else:
            ket_qua.append(("error", tu))
    return ket_qua


for loai, tu in quet("go THROUGH the door and kill 3 bear"):
    print(loai, tu)
