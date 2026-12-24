ma = {"Ha Noi": "HN", "Hue": "HUE", "Da Nang": "DN"}
mon = {"HN": "pho", "HUE": "bun bo"}

mon["DN"] = "mi quang"              # thêm một cặp
print(mon["HN"])
print(mon[ma["Hue"]])               # tra hai bước

for tinh, m in ma.items():
    print(tinh, "->", m, "->", mon[m])

print(ma.get("Ca Mau"))             # không có khoá thì None; ma["Ca Mau"] sẽ báo KeyError
print(mon.get("CM", "khong co"))    # hoặc giá trị mặc định tự chọn

del ma["Da Nang"]
print(len(ma), "Da Nang" in ma)

dem = {}
for chu in "banana":
    dem[chu] = dem.get(chu, 0) + 1
print(dem["b"], dem["a"], dem["n"])
