nguoi, xe_con, xe_buyt = 30, 40, 15

if xe_con > nguoi:
    print("Nen di xe con.")
elif xe_con < nguoi:
    print("Khong nen di xe con.")
else:
    print("Chua quyet duoc.")

print("Phong toi co hai canh cua. Chon 1 hay 2?")
cua = input("> ")

if cua == "1":                      # input trả về chuỗi nên so với "1", không phải 1
    print("Mot con rong dang ngu. 1: lay trung, 2: di vong qua")
    chon = input("> ")
    if chon == "1":
        print("Rong tinh giac!")
    elif chon == "2":
        print("Ban thoat ra ngoai.")
    else:
        print(f"{chon}? Rong van ngu.")
elif cua == "2":
    print("Ban lac trong me cung.")
else:
    print("Ban dung dau vao tuong.")
