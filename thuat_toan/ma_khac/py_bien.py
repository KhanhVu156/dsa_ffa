so_xe = 100
cho_moi_xe = 4
tai_xe = 30
khach = 90

xe_trong = so_xe - tai_xe
suc_cho = tai_xe * cho_moi_xe
khach_moi_xe = khach / tai_xe

print("Co", so_xe, "xe va", tai_xe, "tai xe.")
print("Hom nay", xe_trong, "xe nam bai.")
print("Cho duoc", suc_cho, "nguoi.")
print("Moi xe cho", khach_moi_xe, "khach.")

# = là gán, không phải "bằng": vế phải tính xong mới gắn tên bên trái vào
dem = 1
dem = dem + 1
dem += 10                   # viết gọn của dem = dem + 10
print(dem)

a, b = 3, 7
a, b = b, a                 # đổi chỗ hai biến
print(a, b)
