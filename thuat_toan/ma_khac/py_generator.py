def dem_toi(n):
    i = 1
    while i <= n:
        yield i                     # trả i ra rồi dừng tại đây, chờ next() lần sau
        i += 1


g = dem_toi(3)
print(next(g), next(g), next(g))
print(next(g, "het"))               # hết giá trị: next(g) sẽ ném StopIteration

for so in dem_toi(10 ** 12):        # không tạo danh sách nghìn tỉ số
    if so * so > 2000:
        print("Tim thay", so)
        break


def rut_ngan(cac_tu):
    do_dai = len(cac_tu[0])
    for tu in cac_tu:
        do_dai = yield tu[:do_dai]  # nhận giá trị mà send() gửi vào


may = rut_ngan(["loremipsum", "dolorsit", "ametfoobar"])
kq = [next(may)]
try:
    while True:
        kq.append(may.send(sum(c in "aeiou" for c in kq[-1])))
except StopIteration:
    print(kq)
