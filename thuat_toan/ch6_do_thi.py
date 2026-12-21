"""
CHƯƠNG 6 — ĐỒ THỊ  [GT 6.1–6.7]
Bổ sung đối chiếu: AN Ch.9–12 (Graph, Traversals, Dijkstra, A*), Ch.16 (Kruskal),
Ch.19 (Prim), Ch.20 (Bellman–Ford), Ch.22 (Floyd–Warshall), Ch.41–42 (BFS, DFS).

Quy ước: đỉnh đánh số 0..n-1; danh sách kề được sắp xếp tăng dần để thứ tự duyệt
khớp với giáo trình.
"""

import heapq
import itertools
import math
import random
from collections import deque

from ._chung import so_nguyen, chuoi, canh as doc_canh

# Hình 6.1: 8 đỉnh, 10 cạnh (đọc từ ma trận kề, bảng 6.2)
CANH_MAU = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (3, 6), (4, 6), (5, 6), (5, 7), (6, 7)]
# Hình 6.4: 8 đỉnh, 13 cạnh có trọng số
CANH_TRONG_SO_MAU = [(0, 1, 4), (0, 2, 8), (1, 2, 11), (1, 3, 8), (2, 4, 7), (2, 5, 1), (3, 4, 2),
                     (3, 6, 7), (3, 7, 4), (4, 5, 6), (4, 7, 9), (5, 7, 2), (6, 7, 14)]


# ==============================================================================
# 6.2 BIỂU DIỄN ĐỒ THỊ  [Bài 16, 23]
# ==============================================================================

def danh_sach_ke(n, canh, co_huong=False):
    """[GT 6.2.2] Danh sách kề (sắp tăng dần). Cạnh có trọng số -> các cặp (v, w)."""
    ke = [[] for _ in range(n)]
    for e in canh:
        u, v = e[0], e[1]
        muc_v, muc_u = (v, e[2]) if len(e) == 3 else v, (u, e[2]) if len(e) == 3 else u
        ke[u].append(muc_v)
        if not co_huong:
            ke[v].append(muc_u)
    for ds in ke:
        ds.sort()
    return ke


def ma_tran_ke(n, canh, co_huong=False):
    """[GT 6.2.1] A[u][v] = 1 (hoặc trọng số) nếu có cạnh."""
    A = [[0] * n for _ in range(n)]
    for e in canh:
        w = e[2] if len(e) == 3 else 1
        A[e[0]][e[1]] = w
        if not co_huong:
            A[e[1]][e[0]] = w
    return A


def ma_tran_sang_danh_sach(A):
    """[Bài 23]"""
    return [[v for v in range(len(A)) if A[u][v]] for u in range(len(A))]


def danh_sach_sang_ma_tran(ke):
    """[Bài 23]"""
    n = len(ke)
    A = [[0] * n for _ in range(n)]
    for u in range(n):
        for v in ke[u]:
            A[u][v] = 1
    return A


# ==============================================================================
# 6.3 TÌM KIẾM TRÊN ĐỒ THỊ  [Ví dụ 6.1, Bài 17, 24–28]
# ==============================================================================

def dfs(ke, s):
    """[GT 6.3.1] Tìm kiếm theo chiều sâu đệ quy. Trả về thứ tự thăm."""
    tham, thu_tu = [False] * len(ke), []

    def di(u):
        tham[u] = True
        thu_tu.append(u)
        for v in ke[u]:
            if not tham[v]:
                di(v)

    di(s)
    return thu_tu


def dfs_ngan_xep(ke, s):
    """[GT Bài 17] DFS khử đệ quy; cho cùng thứ tự với bản đệ quy.
    Trả về (thứ tự thăm, vết nội dung ngăn xếp sau mỗi lần lấy ra)."""
    tham, thu_tu, vet = [False] * len(ke), [], []
    st = [s]
    while st:
        u = st.pop()
        if tham[u]:
            continue
        tham[u] = True
        thu_tu.append(u)
        for v in reversed(ke[u]):
            if not tham[v]:
                st.append(v)
        vet.append((u, list(st)))
    return thu_tu, vet


def bfs(ke, s):
    """[GT 6.3.2] Đánh dấu NGAY khi đưa vào hàng. Trả về (thứ tự, d, cha, vết hàng đợi)."""
    n = len(ke)
    d, cha = [-1] * n, [-1] * n
    d[s] = 0
    q, thu_tu, vet = deque([s]), [], []
    while q:
        u = q.popleft()
        thu_tu.append(u)
        for v in ke[u]:
            if d[v] == -1:
                d[v], cha[v] = d[u] + 1, u
                q.append(v)
        vet.append((u, list(q)))
    return thu_tu, d, cha, vet


def duong_it_canh_nhat(ke, s, t):
    """[Bài 28] Đường đi ít cạnh nhất bằng BFS + truy vết; None nếu không tới được."""
    _, d, cha, _ = bfs(ke, s)
    if d[t] == -1:
        return None
    duong = [t]
    while duong[-1] != s:
        duong.append(cha[duong[-1]])
    return duong[::-1]


def thanh_phan_lien_thong(ke):
    """[Bài 25] Trả về danh sách các thành phần (mỗi thành phần sắp tăng)."""
    tham, kq = [False] * len(ke), []
    for s in range(len(ke)):
        if not tham[s]:
            tp, q = [], deque([s])
            tham[s] = True
            while q:
                u = q.popleft()
                tp.append(u)
                for v in ke[u]:
                    if not tham[v]:
                        tham[v] = True
                        q.append(v)
            kq.append(sorted(tp))
    return kq


def co_chu_trinh_vo_huong(n, canh):
    """[Bài 26] Dùng tập rời nhau: cạnh nối hai đỉnh đã cùng tập => có chu trình."""
    cha = list(range(n))

    def goc(x):
        while cha[x] != x:
            cha[x] = cha[cha[x]]
            x = cha[x]
        return x

    for u, v, *_ in canh:
        a, b = goc(u), goc(v)
        if a == b:
            return True
        cha[a] = b
    return False


def hai_phia(ke):
    """[Bài 27] Tô hai màu bằng BFS. Trả về (True, màu) hoặc (False, None)."""
    mau = [-1] * len(ke)
    for s in range(len(ke)):
        if mau[s] != -1:
            continue
        mau[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in ke[u]:
                if mau[v] == -1:
                    mau[v] = 1 - mau[u]
                    q.append(v)
                elif mau[v] == mau[u]:
                    return False, None
    return True, mau


# ==============================================================================
# 6.4 ĐƯỜNG ĐI NGẮN NHẤT  [Ví dụ 6.2, Bài 18, 29, 33, 34]
# ==============================================================================

def dijkstra(ke_ts, s):
    """[GT 6.4.3] Hàng đợi ưu tiên với cặp (d, đỉnh) và bỏ qua bản lỗi thời.
    Trả về (d, cha, thứ tự lấy ra [(đỉnh, d chính thức)])."""
    n = len(ke_ts)
    d, cha, xong = [math.inf] * n, [-1] * n, [False] * n
    d[s] = 0
    pq, thu_tu = [(0, s)], []
    while pq:
        du, u = heapq.heappop(pq)
        if xong[u]:
            continue
        xong[u] = True
        thu_tu.append((u, du))
        for v, w in ke_ts[u]:
            if w < 0:
                raise ValueError("Dijkstra cần mọi trọng số không âm.")
            if du + w < d[v]:
                d[v], cha[v] = du + w, u
                heapq.heappush(pq, (d[v], v))
    return d, cha, thu_tu


def truy_vet(cha, s, t):
    if s != t and cha[t] == -1:
        return None
    duong = [t]
    while duong[-1] != s:
        duong.append(cha[duong[-1]])
    return duong[::-1]


def bellman_ford(n, canh_co_huong, s):
    """[GT Bài 33, AN Ch.20] n-1 vòng nới lỏng mọi cạnh; vòng thứ n còn nới được => chu trình âm.
    canh_co_huong: list (u, v, w). Trả về (d, cha, có chu trình âm)."""
    d, cha = [math.inf] * n, [-1] * n
    d[s] = 0
    for _ in range(n - 1):
        doi = False
        for u, v, w in canh_co_huong:
            if d[u] + w < d[v]:
                d[v], cha[v], doi = d[u] + w, u, True
        if not doi:
            break
    am = any(d[u] + w < d[v] for u, v, w in canh_co_huong)
    return d, cha, am


def hai_chieu(canh):
    """Mỗi cạnh vô hướng (u, v, w) thành hai cạnh có hướng."""
    return [(u, v, w) for u, v, w in canh] + [(v, u, w) for u, v, w in canh]


def floyd_warshall(n, canh_co_huong):
    """[GT Bài 34, AN Ch.22] D[i][j] qua các đỉnh trung gian 0..k, O(n³)."""
    D = [[0 if i == j else math.inf for j in range(n)] for i in range(n)]
    for u, v, w in canh_co_huong:
        D[u][v] = min(D[u][v], w)
    for k in range(n):
        for i in range(n):
            if D[i][k] == math.inf:
                continue
            for j in range(n):
                if D[i][k] + D[k][j] < D[i][j]:
                    D[i][j] = D[i][k] + D[k][j]
    return D


# ==============================================================================
# 6.5 CÂY BAO TRÙM NHỎ NHẤT  [Ví dụ 6.3, Bài 19, 30, 6.2]
# ==============================================================================

def prim(ke_ts, s=0):
    """[GT 6.5.1, AN Ch.19] Mở rộng một cây bằng hàng đợi ưu tiên (w, v, u).
    Trả về (tổng trọng số, cạnh theo thứ tự chọn [(u, v, w)])."""
    n = len(ke_ts)
    trong_cay = [False] * n
    trong_cay[s] = True
    pq = [(w, v, s) for v, w in ke_ts[s]]
    heapq.heapify(pq)
    tong, chon = 0, []
    while pq and len(chon) < n - 1:
        w, v, u = heapq.heappop(pq)
        if trong_cay[v]:
            continue
        trong_cay[v] = True
        tong += w
        chon.append((u, v, w))
        for x, wx in ke_ts[v]:
            if not trong_cay[x]:
                heapq.heappush(pq, (wx, x, v))
    return tong, chon


def kruskal(n, canh):
    """[GT 6.5.2, AN Ch.16] Sắp cạnh theo trọng số (ổn định) + tập rời nhau.
    Trả về (tổng, cạnh được chọn, cạnh bị bỏ vì tạo chu trình)."""
    cha = list(range(n))

    def goc(x):
        while cha[x] != x:
            cha[x] = cha[cha[x]]
            x = cha[x]
        return x

    tong, chon, bo = 0, [], []
    for u, v, w in sorted(canh, key=lambda e: e[2]):
        a, b = goc(u), goc(v)
        if a != b:
            cha[a] = b
            tong += w
            chon.append((u, v, w))
        else:
            bo.append((u, v, w))
    return tong, chon, bo


def cay_bao_trum_vet_can(n, canh):
    """[GT Bài 6.2] Duyệt mọi tập n-1 cạnh (n ≤ 7), trả về tổng trọng số nhỏ nhất."""
    best = math.inf
    for tap in itertools.combinations(canh, n - 1):
        if not co_chu_trinh_vo_huong(n, tap):
            best = min(best, sum(w for _, _, w in tap))
    return best


# ==============================================================================
# BÀI TẬP VẬN DỤNG 31, 32, 35, 37
# ==============================================================================

def sap_xep_topo_dfs(n, canh):
    """[Bài 31] Thứ tự kết thúc DFS đảo ngược; báo lỗi nếu có chu trình."""
    ke = danh_sach_ke(n, canh, co_huong=True)
    mau, kq = [0] * n, []          # 0 trắng, 1 xám, 2 đen

    def di(u):
        mau[u] = 1
        for v in ke[u]:
            if mau[v] == 1:
                raise ValueError("Đồ thị có chu trình, không sắp xếp tô-pô được.")
            if mau[v] == 0:
                di(v)
        mau[u] = 2
        kq.append(u)

    for u in range(n):
        if mau[u] == 0:
            di(u)
    return kq[::-1]


def sap_xep_topo_kahn(n, canh):
    """[Bài 31] Thuật toán Kahn dựa trên bậc vào (lấy đỉnh nhỏ nhất trước)."""
    ke = danh_sach_ke(n, canh, co_huong=True)
    bac_vao = [0] * n
    for u in range(n):
        for v in ke[u]:
            bac_vao[v] += 1
    pq = [u for u in range(n) if bac_vao[u] == 0]
    heapq.heapify(pq)
    kq = []
    while pq:
        u = heapq.heappop(pq)
        kq.append(u)
        for v in ke[u]:
            bac_vao[v] -= 1
            if bac_vao[v] == 0:
                heapq.heappush(pq, v)
    if len(kq) < n:
        raise ValueError("Đồ thị có chu trình, không sắp xếp tô-pô được.")
    return kq


def tplt_manh_kosaraju(n, canh):
    """[Bài 32] Kosaraju: DFS lấy thứ tự kết thúc, rồi DFS trên đồ thị đảo."""
    ke = danh_sach_ke(n, canh, co_huong=True)
    dao = danh_sach_ke(n, [(v, u) for u, v in canh], co_huong=True)
    tham, thu_tu = [False] * n, []
    for s in range(n):
        if tham[s]:
            continue
        st = [(s, 0)]
        tham[s] = True
        while st:
            u, i = st.pop()
            if i < len(ke[u]):
                st.append((u, i + 1))
                v = ke[u][i]
                if not tham[v]:
                    tham[v] = True
                    st.append((v, 0))
            else:
                thu_tu.append(u)
    tham, kq = [False] * n, []
    for s in reversed(thu_tu):
        if tham[s]:
            continue
        tp, st = [], [s]
        tham[s] = True
        while st:
            u = st.pop()
            tp.append(u)
            for v in dao[u]:
                if not tham[v]:
                    tham[v] = True
                    st.append(v)
        kq.append(sorted(tp))
    return sorted(kq)


def tplt_manh_tarjan(n, canh):
    """[Bài 32] Tarjan: chỉ số thăm và low-link trong một lần DFS."""
    ke = danh_sach_ke(n, canh, co_huong=True)
    chi_so, low, tren_st = [-1] * n, [0] * n, [False] * n
    st, kq, dem = [], [], [0]

    def di(u):
        chi_so[u] = low[u] = dem[0]
        dem[0] += 1
        st.append(u)
        tren_st[u] = True
        for v in ke[u]:
            if chi_so[v] == -1:
                di(v)
                low[u] = min(low[u], low[v])
            elif tren_st[v]:
                low[u] = min(low[u], chi_so[v])
        if low[u] == chi_so[u]:
            tp = []
            while True:
                x = st.pop()
                tren_st[x] = False
                tp.append(x)
                if x == u:
                    break
            kq.append(sorted(tp))

    for u in range(n):
        if chi_so[u] == -1:
            di(u)
    return sorted(kq)


def luong_cuc_dai(n, canh_co_huong, s, t):
    """[Bài 35] Ford–Fulkerson với đường tăng luồng tìm bằng BFS (Edmonds–Karp).
    Trả về (giá trị luồng, số lần tăng luồng)."""
    if s == t:
        raise ValueError("Nguồn và đích phải khác nhau.")
    cap = [[0] * n for _ in range(n)]
    for u, v, c in canh_co_huong:
        cap[u][v] += c
    luong, so_lan = 0, 0
    while True:
        cha = [-1] * n
        cha[s] = s
        q = deque([s])
        while q and cha[t] == -1:
            u = q.popleft()
            for v in range(n):
                if cha[v] == -1 and cap[u][v] > 0:
                    cha[v] = u
                    q.append(v)
        if cha[t] == -1:
            return luong, so_lan
        f, v = math.inf, t
        while v != s:
            f = min(f, cap[cha[v]][v])
            v = cha[v]
        v = t
        while v != s:
            cap[cha[v]][v] -= f
            cap[v][cha[v]] += f
            v = cha[v]
        luong += f
        so_lan += 1


def chu_trinh_euler(n, canh):
    """[Bài 37] Hierholzer. Yêu cầu: liên thông (trên các đỉnh có cạnh), mọi đỉnh bậc chẵn."""
    ke = [[] for _ in range(n)]
    for i, (u, v) in enumerate(canh):
        ke[u].append((v, i))
        ke[v].append((u, i))
    if any(len(k) % 2 for k in ke):
        raise ValueError("Có đỉnh bậc lẻ, không tồn tại chu trình Euler.")
    if not canh:
        return []
    da_dung = [False] * len(canh)
    st, kq = [canh[0][0]], []
    while st:
        u = st[-1]
        while ke[u] and da_dung[ke[u][-1][1]]:
            ke[u].pop()
        if ke[u]:
            v, i = ke[u].pop()
            da_dung[i] = True
            st.append(v)
        else:
            kq.append(st.pop())
    if len(kq) != len(canh) + 1:
        raise ValueError("Đồ thị không liên thông, không tồn tại chu trình Euler.")
    return kq[::-1]


# ==============================================================================
# 6.6 TÌM ĐƯỜNG TRÊN LƯỚI: BFS, DIJKSTRA, A SAO VÀ CÁC BIẾN THỂ
# ==============================================================================

BAN_DO_MAU = [
    "####################",
    "#..................#",
    "#..................#",
    "#........#.........#",
    "#.S......#......G..#",
    "#........#.........#",
    "#..................#",
    "#..................#",
    "####################",
]


def doc_ban_do(dong):
    """Đọc bản đồ: '#' tường, 'S' xuất phát, 'G' đích, '.' ô chi phí 1, '1'..'9' chi phí địa hình."""
    dong = [d.rstrip("\r") for d in dong if d.strip()]
    if not dong or any(len(d) != len(dong[0]) for d in dong):
        raise ValueError("Các hàng của bản đồ phải dài bằng nhau.")
    S = G = None
    for i, d in enumerate(dong):
        for j, c in enumerate(d):
            if c == "S":
                S = (i, j)
            elif c == "G":
                G = (i, j)
            elif c not in "#.123456789":
                raise ValueError(f"Ký tự lạ '{c}' ở hàng {i}, cột {j}.")
    if S is None or G is None:
        raise ValueError("Bản đồ cần đúng một ô S và một ô G.")
    return dong, S, G


HUONG_4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]
HUONG_8 = HUONG_4 + [(-1, -1), (-1, 1), (1, -1), (1, 1)]


def tim_duong_luoi(ban_do, S, G, che_do="a_sao", alpha=1.0, tam_huong=False, uoc_luong=None):
    """[GT 6.6.3, Bài 6.3, 39–43] Hàm chung cho mọi thuật toán tìm đường trên lưới.
    che_do: 'dijkstra' (h ≡ 0), 'a_sao' (g + α·h), 'tham_lam' (chỉ h, Bài 41).
    uoc_luong: 'manhattan' | 'chebyshev' | None (tự chọn theo số hướng).
    Ô '1'..'9' có chi phí đi vào bằng chữ số đó [Bài 40]; '.', 'S', 'G' chi phí 1.
    Trả về dict: do_dai (chi phí), so_buoc, duong, da_xet (tập ô lấy ra khỏi hàng)."""
    H, W = len(ban_do), len(ban_do[0])
    huong = HUONG_8 if tam_huong else HUONG_4
    kieu_h = uoc_luong or ("chebyshev" if tam_huong else "manhattan")

    def h(u):
        if che_do == "dijkstra":
            return 0
        dx, dy = abs(u[0] - G[0]), abs(u[1] - G[1])
        return dx + dy if kieu_h == "manhattan" else max(dx, dy)

    def chi_phi(v):
        c = ban_do[v[0]][v[1]]
        return int(c) if c.isdigit() else 1

    g, tu, da_xet = {S: 0}, {}, []
    xet = set()
    dem = itertools.count()
    uu_tien = (lambda gv, v: h(v)) if che_do == "tham_lam" else (lambda gv, v: gv + alpha * h(v))
    pq = [(uu_tien(0, S), 0, next(dem), S)]
    while pq:
        _, gu, _, u = heapq.heappop(pq)
        if u in xet:
            continue
        xet.add(u)
        da_xet.append(u)
        if u == G:
            duong = [G]
            while duong[-1] != S:
                duong.append(tu[duong[-1]])
            return {"do_dai": gu, "so_buoc": len(duong) - 1, "duong": duong[::-1], "da_xet": da_xet}
        for di, dj in huong:
            v = (u[0] + di, u[1] + dj)
            if 0 <= v[0] < H and 0 <= v[1] < W and ban_do[v[0]][v[1]] != "#" and v not in xet:
                gv = gu + chi_phi(v)
                if gv < g.get(v, math.inf):
                    g[v], tu[v] = gv, u
                    heapq.heappush(pq, (uu_tien(gv, v), gv, next(dem), v))
    return {"do_dai": None, "so_buoc": None, "duong": [], "da_xet": da_xet}


def a_sao_sach(ban_do, S, G, dung_h=True):
    """[GT 6.6.3] Đúng bản cài đặt của giáo trình: hàng đợi (g+h, g, ô), bốn hướng,
    đánh dấu khi lấy ra. dung_h=False => Dijkstra. Trả về (độ dài, số ô lấy ra)."""
    H, W = len(ban_do), len(ban_do[0])
    h = (lambda u: abs(u[0] - G[0]) + abs(u[1] - G[1])) if dung_h else (lambda u: 0)
    g, da_xet = {S: 0}, set()
    pq = [(h(S), 0, S)]
    while pq:
        f, gu, u = heapq.heappop(pq)
        if u in da_xet:
            continue
        da_xet.add(u)
        if u == G:
            return gu, len(da_xet)
        for di, dj in HUONG_4:
            v = (u[0] + di, u[1] + dj)
            if 0 <= v[0] < H and 0 <= v[1] < W and ban_do[v[0]][v[1]] != "#" and gu + 1 < g.get(v, math.inf):
                g[v] = gu + 1
                heapq.heappush(pq, (g[v] + h(v), g[v], v))
    return None, len(da_xet)


def ve_ket_qua(ban_do, kq):
    """[Bài 6.3 bước 4] '+' ô đã xét, 'o' ô trên đường đi, '.' ô chưa xét."""
    luoi = [list(d) for d in ban_do]
    for i, j in kq["da_xet"]:
        if luoi[i][j] not in "SG":
            luoi[i][j] = "+"
    for i, j in kq["duong"]:
        if luoi[i][j] not in "SG":
            luoi[i][j] = "o"
    return ["".join(r) for r in luoi]


def sinh_ban_do_ngau_nhien(H, W, ti_le_tuong=0.3, seed=0):
    """[Bài 42] Bản đồ ngẫu nhiên, S góc trên trái, G góc dưới phải."""
    rng = random.Random(seed)
    luoi = [["#" if rng.random() < ti_le_tuong else "." for _ in range(W)] for _ in range(H)]
    luoi[0][0], luoi[H - 1][W - 1] = "S", "G"
    return ["".join(r) for r in luoi], (0, 0), (H - 1, W - 1)


# ==============================================================================
# DANH MỤC
# ==============================================================================

def _doc_do_thi(p, mac_dinh_canh, co_trong_so, n_mac_dinh=8, n_toi_da=60):
    n = so_nguyen(p, "n", n_mac_dinh, 1, n_toi_da)
    ds = doc_canh(p, "canh", mac_dinh_canh, co_trong_so=co_trong_so, toi_da=400)
    if any(e[0] >= n or e[1] >= n for e in ds):
        raise ValueError("Đỉnh trong danh sách cạnh phải nhỏ hơn n.")
    return n, ds


def _chuoi_canh(canh):
    return ", ".join(f"{u}-{v}:{w}" if w is not None else f"{u}-{v}" for u, v, *r in canh for w in [r[0] if r else None])


def _fmt_d(x):
    return "∞" if x == math.inf else x


def _chay_bieu_dien(p):
    n, ds = _doc_do_thi(p, _chuoi_canh(CANH_MAU), False)
    ke = danh_sach_ke(n, ds)
    A = ma_tran_ke(n, ds)
    bac = [len(k) for k in ke]
    return {"so_luong": sum(bac), "cong_thuc": f"Tổng bậc = 2m = {2 * len(ds)} (bổ đề bắt tay)",
            "ghi_chu": "Danh sách kề: " + "; ".join(f"{u}: {', '.join(map(str, k)) or '—'}" for u, k in enumerate(ke)),
            "bang": {"cot": [""] + [str(v) for v in range(n)] + ["bậc"],
                     "hang": [[u] + A[u] + [bac[u]] for u in range(n)]} if n <= 20 else None,
            "ket_qua": [] if n <= 20 else [f"Bậc: {bac}"]}


def _chay_duyet(p):
    n, ds = _doc_do_thi(p, _chuoi_canh(CANH_MAU), False)
    s = so_nguyen(p, "s", 0, 0, n - 1)
    ke = danh_sach_ke(n, ds)
    tt_dfs, vet_dfs = dfs_ngan_xep(ke, s)
    tt_bfs, d, _, vet_bfs = bfs(ke, s)
    hang = [[f"DFS: lấy {u}", " ".join(map(str, st)) or "∅"] for u, st in vet_dfs]
    hang += [[f"BFS: lấy {u}", " ".join(map(str, q)) or "∅"] for u, q in vet_bfs]
    return {"so_luong": len(tt_bfs), "cong_thuc": f"Số đỉnh tới được từ {s}",
            "ghi_chu": f"DFS: {', '.join(map(str, tt_dfs))} · BFS: {', '.join(map(str, tt_bfs))} · "
                       f"d (số cạnh): {[x if x >= 0 else '∞' for x in d]}",
            "bang": {"cot": ["Bước", "Ngăn xếp / hàng đợi sau bước"], "hang": hang}}


def _chay_tinh_chat(p):
    n, ds = _doc_do_thi(p, "0-1, 1-2, 2-0, 3-4, 5-6, 6-7, 7-8", False, 9)
    s = so_nguyen(p, "s", 0, 0, n - 1)
    t = so_nguyen(p, "t", 2, 0, n - 1)
    ke = danh_sach_ke(n, ds)
    tp = thanh_phan_lien_thong(ke)
    hp, mau = hai_phia(ke)
    duong = duong_it_canh_nhat(ke, s, t)
    return {"so_luong": len(tp), "cong_thuc": "Số thành phần liên thông (Bài 25)",
            "bang": {"cot": ["Bài", "Kết quả"], "hang": [
                ["25 · Các thành phần", " | ".join(" ".join(map(str, c)) for c in tp)],
                ["26 · Có chu trình?", "Có" if co_chu_trinh_vo_huong(n, ds) else "Không"],
                ["27 · Hai phía?", f"Có, màu {mau}" if hp else "Không"],
                [f"28 · Đường ít cạnh nhất {s} → {t}", " → ".join(map(str, duong)) if duong else "Không tới được"]]}}


def _chay_dijkstra(p):
    n, ds = _doc_do_thi(p, _chuoi_canh(CANH_TRONG_SO_MAU), True)
    s = so_nguyen(p, "s", 0, 0, n - 1)
    if any(w < 0 for *_, w in ds):
        raise ValueError("Dijkstra cần trọng số không âm — dùng mục Bellman–Ford.")
    d, cha, tt = dijkstra(danh_sach_ke(n, ds), s)
    bf, _, _ = bellman_ford(n, hai_chieu(ds), s)
    hang = [[v, _fmt_d(d[v]), " → ".join(map(str, truy_vet(cha, s, v))) if d[v] < math.inf else "—"] for v in range(n)]
    return {"so_luong": " ".join(f"{u}({du})" for u, du in tt), "cong_thuc": "Thứ tự lấy ra khỏi hàng đợi ưu tiên (d)",
            "ghi_chu": "Bellman–Ford cho cùng kết quả: " + ("có" if bf == d else "KHÔNG"),
            "bang": {"cot": ["Đỉnh", "d", "Đường đi"], "hang": hang}}


def _chay_bellman(p):
    n = so_nguyen(p, "n", 5, 1, 60)
    ds = doc_canh(p, "canh", "0-1:6, 0-2:7, 1-2:8, 1-3:5, 1-4:-4, 2-3:-3, 2-4:9, 3-1:-2, 4-0:2, 4-3:7", co_trong_so=True, toi_da=400)
    if any(e[0] >= n or e[1] >= n for e in ds):
        raise ValueError("Đỉnh trong danh sách cạnh phải nhỏ hơn n.")
    s = so_nguyen(p, "s", 0, 0, n - 1)
    d, cha, am = bellman_ford(n, ds, s)
    D = floyd_warshall(n, ds)
    kq = {"so_luong": "Có chu trình âm" if am else "Không có chu trình âm", "cong_thuc": f"Bellman–Ford từ đỉnh {s} (cạnh có hướng)"}
    if not am:
        kq["ket_qua"] = [f"d[{v}] = {_fmt_d(d[v])}" + (f": {' → '.join(map(str, truy_vet(cha, s, v)))}" if d[v] < math.inf else "") for v in range(n)]
        if n <= 15:
            kq["bang"] = {"cot": ["Floyd–Warshall"] + [str(j) for j in range(n)], "hang": [[i] + [_fmt_d(x) for x in D[i]] for i in range(n)]}
    else:
        kq["ket_qua"] = ["Khoảng cách ngắn nhất không xác định (có thể giảm vô hạn)."]
    return kq


def _chay_cay_khung(p):
    n, ds = _doc_do_thi(p, _chuoi_canh(CANH_TRONG_SO_MAU), True)
    ke = danh_sach_ke(n, ds)
    tp, cp = prim(ke, 0)
    tk, ck, bo = kruskal(n, ds)
    fmt = lambda es: ", ".join(f"({u},{v},{w})" for u, v, w in es)
    hang = [["Prim (từ 0)", tp, fmt(cp)], ["Kruskal", tk, fmt(ck)], ["Kruskal bỏ (tạo chu trình)", "", fmt(bo)]]
    if n <= 8 and len(ds) <= 16:
        hang.append(["Vét cạn mọi cây bao trùm", cay_bao_trum_vet_can(n, ds), ""])
    lien_thong = len(ck) == n - 1
    return {"so_luong": tk if lien_thong else "Không liên thông", "cong_thuc": "Tổng trọng số cây bao trùm nhỏ nhất",
            "bang": {"cot": ["Thuật toán", "Tổng", "Cạnh theo thứ tự chọn"], "hang": hang}}


def _chay_topo(p):
    n = so_nguyen(p, "n", 6, 1, 60)
    ds = doc_canh(p, "canh", "5-2, 5-0, 4-0, 4-1, 2-3, 3-1", toi_da=400)
    if any(u >= n or v >= n for u, v in ds):
        raise ValueError("Đỉnh trong danh sách cạnh phải nhỏ hơn n.")
    hang = [["32 · TPLT mạnh (Kosaraju)", " | ".join(" ".join(map(str, c)) for c in tplt_manh_kosaraju(n, ds))],
            ["32 · TPLT mạnh (Tarjan)", " | ".join(" ".join(map(str, c)) for c in tplt_manh_tarjan(n, ds))]]
    try:
        a, b = sap_xep_topo_dfs(n, ds), sap_xep_topo_kahn(n, ds)
        hang = [["31 · Tô-pô (DFS)", " ".join(map(str, a))], ["31 · Tô-pô (Kahn, bậc vào)", " ".join(map(str, b))]] + hang
        kl = "DAG — sắp xếp được"
    except ValueError as e:
        hang = [["31 · Tô-pô", str(e)]] + hang
        kl = "Có chu trình"
    return {"so_luong": kl, "cong_thuc": "Đồ thị có hướng", "bang": {"cot": ["Bài", "Kết quả"], "hang": hang}}


def _chay_luong(p):
    n = so_nguyen(p, "n", 6, 2, 60)
    ds = doc_canh(p, "canh", "0-1:16, 0-2:13, 1-2:10, 2-1:4, 1-3:12, 3-2:9, 2-4:14, 4-3:7, 3-5:20, 4-5:4", co_trong_so=True, toi_da=400)
    if any(e[0] >= n or e[1] >= n for e in ds) or any(e[2] < 0 for e in ds):
        raise ValueError("Đỉnh phải < n và sức chứa không âm.")
    s = so_nguyen(p, "s", 0, 0, n - 1)
    t = so_nguyen(p, "t", n - 1, 0, n - 1)
    f, lan = luong_cuc_dai(n, ds, s, t)
    return {"so_luong": f, "cong_thuc": f"Luồng cực đại từ {s} tới {t}", "ket_qua": [f"Số lần tăng luồng (BFS): {lan}"]}


def _chay_euler(p):
    n = so_nguyen(p, "n", 5, 1, 60)
    ds = doc_canh(p, "canh", "0-1, 1-2, 2-0, 0-3, 3-4, 4-0", toi_da=400)
    if any(u >= n or v >= n for u, v in ds):
        raise ValueError("Đỉnh trong danh sách cạnh phải nhỏ hơn n.")
    ct = chu_trinh_euler(n, ds)
    return {"so_luong": len(ds), "cong_thuc": "Số cạnh của chu trình Euler", "ket_qua": [" → ".join(map(str, ct))]}


def _doc_ban_do_tham_so(p, mac_dinh):
    return doc_ban_do(chuoi(p, "ban_do", mac_dinh, 5000).replace(";", "\n").split("\n"))


def _luoi_ket_qua(ban_do, kq, tieu_de):
    hinh = ve_ket_qua(ban_do, kq)
    return {"kieu": "ban_do", "o": [list(r) for r in hinh], "tieu_de": tieu_de}


def _chay_a_sao(p):
    ban_do, S, G = _doc_ban_do_tham_so(p, "\n".join(BAN_DO_MAU))
    if len(ban_do) * len(ban_do[0]) > 4000:
        raise ValueError("Bản đồ tối đa 4000 ô.")
    try:
        alpha = float(chuoi(p, "alpha", "2", 10).replace(",", "."))
    except ValueError:
        raise ValueError("Hệ số α phải là một số thực.")
    if not 0 <= alpha <= 10:
        raise ValueError("α trong [0, 10].")
    tam = so_nguyen(p, "tam_huong", 0, 0, 1) == 1
    cac = [("BFS / Dijkstra (h ≡ 0)", dict(che_do="dijkstra")),
           ("A sao", dict(che_do="a_sao")),
           (f"A sao có trọng số α = {alpha:g} (Bài 43)", dict(che_do="a_sao", alpha=alpha)),
           ("Tham lam theo h (Bài 41)", dict(che_do="tham_lam"))]
    if tam:
        cac.append(("A sao 8 hướng + Manhattan (sai, Bài 39)", dict(che_do="a_sao", uoc_luong="manhattan")))
    hang, chinh = [], None
    for ten, tc in cac:
        kq = tim_duong_luoi(ban_do, S, G, tam_huong=tam, **tc)
        hang.append([ten, kq["do_dai"] if kq["do_dai"] is not None else "không có đường", len(kq["da_xet"])])
        if ten == "A sao":
            chinh = kq
    ghi_chu = "Ô '1'..'9' là địa hình có chi phí (Bài 40). Số ô đã xét phụ thuộc cách phá hoà trong hàng đợi."
    if not tam and not any(c.isdigit() for r in ban_do for c in r):
        (l0, n0), (l1, n1) = a_sao_sach(ban_do, S, G, False), a_sao_sach(ban_do, S, G, True)
        ghi_chu += f" Đúng bản cài đặt giáo trình (Bảng 6.6): Dijkstra {n0} ô, A sao {n1} ô, độ dài {l1}."
    return {"so_luong": chinh["do_dai"] if chinh["do_dai"] is not None else "Không có đường",
            "cong_thuc": "Chi phí đường đi ngắn nhất (A sao)",
            "ghi_chu": ghi_chu,
            "bang": {"cot": ["Thuật toán", "Chi phí", "Số ô lấy ra"], "hang": hang},
            "luoi": _luoi_ket_qua(ban_do, chinh, "A sao: + ô đã xét, o đường đi")}


def _chay_ngau_nhien(p):
    H = so_nguyen(p, "kich_thuoc", 60, 5, 200)
    tl = so_nguyen(p, "ti_le_tuong", 30, 0, 60) / 100
    seed = so_nguyen(p, "seed", 1, 0, 10 ** 9)
    import time
    ban_do, S, G = sinh_ban_do_ngau_nhien(H, H, tl, seed)
    hang = []
    for ten, tc in [("BFS / Dijkstra", dict(che_do="dijkstra")), ("A sao", dict(che_do="a_sao"))]:
        t0 = time.perf_counter()
        kq = tim_duong_luoi(ban_do, S, G, **tc)
        hang.append([ten, kq["do_dai"] if kq["do_dai"] is not None else "không có đường", len(kq["da_xet"]),
                     round((time.perf_counter() - t0) * 1000, 2)])
    return {"so_luong": hang[1][1], "cong_thuc": f"Bản đồ {H}×{H}, {int(tl * 100)}% tường",
            "bang": {"cot": ["Thuật toán", "Độ dài", "Số ô đã xét", "Thời gian (ms)"], "hang": hang}}


DANH_MUC = {
    "bieu_dien":   ("Ma trận kề, danh sách kề, bậc", "Biểu diễn & duyệt", "GT 6.2, Bảng 6.2, Bài 16, 23", [("n", "Số đỉnh n", 8), ("canh", "Cạnh u-v", _chuoi_canh(CANH_MAU))], _chay_bieu_dien),
    "duyet":       ("DFS và BFS", "Biểu diễn & duyệt", "GT 6.3, Ví dụ 6.1, Bài 17, 24; AN Ch.10, 41, 42", [("n", "Số đỉnh n", 8), ("canh", "Cạnh u-v", _chuoi_canh(CANH_MAU)), ("s", "Đỉnh xuất phát", 0)], _chay_duyet),
    "tinh_chat":   ("Liên thông, chu trình, hai phía, đường ít cạnh", "Biểu diễn & duyệt", "GT Bài 25–28", [("n", "Số đỉnh n", 9), ("canh", "Cạnh u-v", "0-1, 1-2, 2-0, 3-4, 5-6, 6-7, 7-8"), ("s", "s", 0), ("t", "t", 2)], _chay_tinh_chat),
    "dijkstra":    ("Thuật toán Dijkstra", "Đường đi ngắn nhất", "GT 6.4.3, Ví dụ 6.2, Bài 18, 29; AN Ch.11", [("n", "Số đỉnh n", 8), ("canh", "Cạnh u-v:w", _chuoi_canh(CANH_TRONG_SO_MAU)), ("s", "Đỉnh nguồn", 0)], _chay_dijkstra),
    "bellman":     ("Bellman–Ford & Floyd–Warshall", "Đường đi ngắn nhất", "GT Bài 33–34; AN Ch.20, 22", [("n", "Số đỉnh n", 5), ("canh", "Cạnh có hướng u-v:w", "0-1:6, 0-2:7, 1-2:8, 1-3:5, 1-4:-4, 2-3:-3, 2-4:9, 3-1:-2, 4-0:2, 4-3:7"), ("s", "Đỉnh nguồn", 0)], _chay_bellman),
    "cay_khung":   ("Cây bao trùm nhỏ nhất: Prim, Kruskal", "Cây bao trùm", "GT 6.5, Ví dụ 6.3, Bài 19, 30, 6.2; AN Ch.16, 19", [("n", "Số đỉnh n", 8), ("canh", "Cạnh u-v:w", _chuoi_canh(CANH_TRONG_SO_MAU))], _chay_cay_khung),
    "topo":        ("Sắp xếp tô-pô, thành phần liên thông mạnh", "Đồ thị có hướng", "GT Bài 31–32", [("n", "Số đỉnh n", 6), ("canh", "Cung u-v", "5-2, 5-0, 4-0, 4-1, 2-3, 3-1")], _chay_topo),
    "luong":       ("Luồng cực đại (Ford–Fulkerson)", "Đồ thị có hướng", "GT Bài 35", [("n", "Số đỉnh n", 6), ("canh", "Cung u-v:sức chứa", "0-1:16, 0-2:13, 1-2:10, 2-1:4, 1-3:12, 3-2:9, 2-4:14, 4-3:7, 3-5:20, 4-5:4"), ("s", "Nguồn", 0), ("t", "Đích", 5)], _chay_luong),
    "euler":       ("Chu trình Euler (Hierholzer)", "Đồ thị có hướng", "GT Bài 37", [("n", "Số đỉnh n", 5), ("canh", "Cạnh u-v", "0-1, 1-2, 2-0, 0-3, 3-4, 4-0")], _chay_euler),
    "a_sao":       ("Tìm đường A sao trên lưới", "Ứng dụng: A sao", "GT 6.6, Bảng 6.6, Bài 6.3, 36, 38–41, 43; AN Ch.12", [("ban_do", "Bản đồ (# tường, S, G, 1–9 địa hình)", "\n".join(BAN_DO_MAU)), ("alpha", "Hệ số α", "2"), ("tam_huong", "Đi 8 hướng? (0/1)", 0)], _chay_a_sao),
    "a_sao_ngau_nhien": ("So sánh trên bản đồ ngẫu nhiên", "Ứng dụng: A sao", "GT Bài 42", [("kich_thuoc", "Kích thước (≤ 200)", 60), ("ti_le_tuong", "% tường", 30), ("seed", "Seed", 1)], _chay_ngau_nhien),
}
