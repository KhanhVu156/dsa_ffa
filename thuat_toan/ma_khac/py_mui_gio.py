from datetime import datetime, timedelta, timezone

VN = timezone(timedelta(hours=7))               # múi giờ cố định; muốn có giờ mùa hè hãy dùng zoneinfo
PARIS_HE = timezone(timedelta(hours=2))
PARIS_DONG = timezone(timedelta(hours=1))

moc = datetime(2017, 10, 29, 8, 0, tzinfo=VN)
print(moc.isoformat(), "->", moc.astimezone(timezone.utc).isoformat())

# Đêm 29/10/2017 Paris vặn đồng hồ lùi 1 giờ: 2 giờ 30 xuất hiện hai lần
for mui in (PARIS_HE, PARIS_DONG):
    print(datetime(2017, 10, 29, 2, 30, tzinfo=mui).astimezone(timezone.utc).isoformat())

khong_mui = datetime(2017, 10, 29, 8, 0)        # không có múi giờ: không biết là lúc nào
try:
    print(khong_mui < moc)
except TypeError:
    print("Khong so sanh duoc hai loai datetime.")

doc_lai = datetime.fromisoformat("2018-06-15T14:45:21+00:00")
print(doc_lai.astimezone(VN).isoformat())
