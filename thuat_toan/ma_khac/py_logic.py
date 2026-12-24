print(True and False, True or False, not True)
print("test" == "test", "test" == 1)
print(1 == 1 and not ("testing" == 1 or 1 == 0))
print(3 != 4 and not ("a" != "b" or 5 == 5))

# and, or trả về một trong hai vế, không nhất thiết là True / False
print(1 and 2, 0 or 5)

# Vế trái đã đủ quyết định thì vế phải không được chạy, nên không có lỗi chia cho 0
x = 0
print(x != 0 and 10 / x > 1)
