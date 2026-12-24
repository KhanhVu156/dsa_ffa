def cong(a, b):
    return a + b


def tru(a, b):
    return a - b


def nhan(a, b):
    return a * b


def chia(a, b):
    return a / b


tuoi = cong(30, 5)
cao = tru(78, 4)
nang = nhan(90, 2)
iq = chia(100, 2)
print(tuoi, cao, nang, iq)

# Tính từ trong ra ngoài
print(cong(tuoi, tru(cao, nhan(nang, chia(iq, 2)))))


def chao(ten, loi="Chao"):          # loi có giá trị mặc định
    print(f"{loi}, {ten}!")         # hàm không có return thì trả về None


chao("An")
chao("Binh", loi="Hello")


def bi_mat(bat_dau):
    keo = bat_dau * 500
    hu = keo // 1000
    thung = hu // 100
    return keo, hu, thung           # trả về nhiều giá trị


keo, hu, thung = bi_mat(10000)
print(keo, hu, thung)
