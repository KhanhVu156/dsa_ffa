def lam_pizza(co, *nhan):           # *nhan gom mọi đối số còn lại thành một bộ (tuple)
    print(f"Pizza {co} inch:", ", ".join(nhan))


def tao_ho_so(ho, ten, **thong_tin):    # **thong_tin gom đối số theo tên thành từ điển
    thong_tin["ho"] = ho
    thong_tin["ten"] = ten
    return thong_tin


lam_pizza(16, "pepperoni")
lam_pizza(12, "nam", "ot xanh", "pho mai")
print(tao_ho_so("einstein", "albert", noi_o="princeton", nganh="physics"))

nhan = ["ca chua", "hanh"]
lam_pizza(9, *nhan)                 # dấu * khi gọi thì ngược lại: trải danh sách thành từng đối số

try:
    tao_ho_so("einstein")
except TypeError as loi:
    print("TypeError:", loi)
