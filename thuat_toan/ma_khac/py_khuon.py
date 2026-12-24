ten = "An"
tuoi = 20
cao = 1.654
print(f"Toi la {ten}, {tuoi} tuoi, cao {cao:.2f} m.")
print(f"Nam sau toi {tuoi + 1} tuoi.")          # trong ngoặc là một biểu thức bất kỳ
print(f"Dang tho: {ten!r}")                     # !r in như repr: thấy rõ dấu nháy

khuon = "{} {} {}"                              # khuôn dùng lại nhiều lần
print(khuon.format(1, 2, 3))
print(khuon.format("mot", "hai", "ba"))

# Kiểu cũ trong sách, vẫn chạy được: %s chuỗi, %d số nguyên, %r dạng thô
print("Toi la %s, %d tuoi." % (ten, tuoi))

print("Pho", "mai", end=" ")                    # end=" ": không xuống dòng
print("con bo cuoi")
