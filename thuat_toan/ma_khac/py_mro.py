class A:
    def chao(self):
        return ["A"]


class B(A):
    def chao(self):
        return ["B"] + super().chao()       # super() là lớp kế tiếp trong MRO, không hẳn là lớp cha


class C(A):
    def chao(self):
        return ["C"] + super().chao()


class D(B, C):
    def chao(self):
        return ["D"] + super().chao()


print([k.__name__ for k in D.mro()])
print(D().chao())                           # trong B, super() trỏ tới C; A chỉ chạy một lần
print(B().chao())

try:
    type("X", (A, B), {})                   # A đứng trước B nhưng B lại là con của A
except TypeError:
    print("Khong xep duoc MRO.")
