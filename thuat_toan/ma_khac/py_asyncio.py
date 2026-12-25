import asyncio
import time


async def viec(ten, cac_lan_cho):
    for giay in cac_lan_cho:
        await asyncio.sleep(giay / 20)      # nhường máy cho việc khác trong lúc chờ
    return ten


async def chinh():
    return await asyncio.gather(viec("A", [3, 1]), viec("B", [1, 1, 1]), viec("C", [2]))


bat_dau = time.perf_counter()
print(asyncio.run(chinh()))
mat = (time.perf_counter() - bat_dau) * 20
print("Nhanh hon lam lan luot (9):", mat < 9)
print("Khong the duoi viec dai nhat (4):", mat >= 3.9)
