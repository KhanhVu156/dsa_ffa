"""Dịch chữ hiển thị sang tiếng Anh theo từ điển tieng_anh.json {mẫu tiếng Việt: mẫu tiếng Anh}.
{1}, {2}… trong mẫu là phần thay đổi (số, dữ liệu); ⦃ ⦄ là dấu ngoặc nhọn thật.
Chuỗi không có trong từ điển (thường là dữ liệu người dùng nhập) giữ nguyên."""
import json
import re
from functools import lru_cache
from pathlib import Path

_CHO = re.compile(r"\{(\d+)\}")
_VIET = re.compile("[àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]", re.I)
_NGUON = [(re.compile(vi), en) for vi, en in (
    (r"\bBài (?=\d)", "Ex. "), (r"\bChương (?=\d)", "Ch. "), (r"\bMục (?=\d)", "Item "), (r"\bBảng (?=\d)", "Table "), (r"\bHình (?=\d)", "Fig. "), (r"\bVí dụ (?=\d)", "Example "),
    (r"\bĐịnh nghĩa (?=\d)", "Definition "), (r"\bNhận xét (?=\d)", "Remark "), (r"\bMở rộng (?=GT|AN)", "Extends "))]


def _that(s):
    return s.replace("⦃", "{").replace("⦄", "}")


TU_DIEN = json.loads(Path(__file__).with_name("tieng_anh.json").read_text(encoding="utf-8"))
_CHINH_XAC = {_that(k): _that(v) for k, v in TU_DIEN.items() if not _CHO.search(k)}
_MAU = _CO_CHO = _PHAN = _KHONG_DAU = None            # dựng ở _dung_mau, sau khi mọi bài học đã đăng ký mẫu của mình


def _dung_mau():
    global _MAU, _CO_CHO, _PHAN, _KHONG_DAU
    # (các đoạn chữ cố định, số của các chỗ thay giữa chúng, bản tiếng Anh), mẫu nhiều chữ cố định đứng trước
    mau = sorted(((_CHO.split(k)[::2], _CHO.split(k)[1::2], v) for k, v in TU_DIEN.items()), key=lambda m: -sum(map(len, m[0])))
    mau = [([_that(d) for d in doan], so, v) for doan, so, v in mau]
    # chữ Việt không có dấu nên _VIET không thấy, ví dụ "Quay lui", "Chia theo {1}"
    _KHONG_DAU = re.compile("|".join(rf"(?<!\w){re.escape(d.strip())}" + (r"(?!\w)" if d.strip()[-1].isalnum() else "") for doan, _, en in mau if not _VIET.search("".join(doan))
                                     for d in [max(doan, key=len)] if d.strip()))
    _CO_CHO = [m for m in mau if m[1] and any(m[0])]
    _PHAN = [m for m in (_bo_ria(*m) for m in mau) if m]
    _MAU = mau


def _con_viet(s):
    return len(_VIET.findall(s)) + len(_KHONG_DAU.findall(s))


def _tim(doan, s, tu, ca_chuoi):
    """Vị trí lần lượt của các đoạn cố định trong s (tìm từ trái, không quay lui), hoặc None."""
    vt, p = [], tu
    for i, d in enumerate(doan):
        if ca_chuoi and i == 0:
            q = 0 if s.startswith(d) else -1
        elif ca_chuoi and i == len(doan) - 1:
            q = len(s) - len(d) if s.endswith(d) and len(s) - len(d) >= p else -1
        else:
            q = s.find(d, p)
        if q < 0:
            return None
        vt.append(q)
        p = q + len(d)
    return vt


def _the(doan, so, en, s, vt):
    nhom = {n: s[vt[i] + len(doan[i]):vt[i + 1]] for i, n in enumerate(so)}
    return "".join(_that(x) if i % 2 == 0 else _dong(nhom[x]) for i, x in enumerate(_CHO.split(en)))


def _bo_ria(doan, so, en):
    """Mẫu dùng để tìm giữa một câu: chỗ thay ở rìa bị bỏ, chỉ được khi bản Anh cũng để nó ở rìa đó (không thì None)."""
    while so and not doan[0] and en.startswith("{%s}" % so[0]):
        doan, en, so = doan[1:], en[len(so[0]) + 2:], so[1:]
    while so and not doan[-1] and en.endswith("{%s}" % so[-1]):
        doan, en, so = doan[:-1], en[:-len(so[-1]) - 2], so[:-1]
    if len(doan) == 1:
        doan, en = [doan[0].strip()], en.strip()
    return (doan, so, en) if doan[0].strip() and doan[-1].strip() else None


def _tung_phan(s):
    """Chuỗi ghép từ nhiều mẫu: thay từng phần nhận ra được, mẫu dài trước."""
    for doan, so, en in _PHAN:
        if doan[0] not in s:
            continue
        tu = 0
        while (vt := _tim(doan, s, tu, False)) is not None:
            a, b = vt[0], vt[-1] + len(doan[-1])
            if (a and s[a - 1].isalnum() and s[a].isalnum()) or (b < len(s) and s[b].isalnum() and s[b - 1].isalnum()):
                tu = a + 1
                continue
            moi = _the(doan, so, en, s, vt)
            s, tu = s[:a] + moi + s[b:], a + len(moi)
        if not _con_viet(s):
            break
    return s


@lru_cache(maxsize=8192)
def _dong(s):
    loi = s.strip()
    if loi in _CHINH_XAC:
        return s.replace(loi, _CHINH_XAC[loi]) if loi else s
    if _MAU is None:
        _dung_mau()
    if not _con_viet(loi):
        return s
    tot = None
    for doan, so, en in _CO_CHO:
        if loi.startswith(doan[0]) and loi.endswith(doan[-1]) and (vt := _tim(doan, loi, 0, True)) is not None:
            en = s.replace(loi, _the(doan, so, en, loi, vt))
            if not _con_viet(en):
                return en
            tot = tot or en
    ung = [_nguon(_tung_phan(s)), _tung_phan(_nguon(s))] + ([tot] if tot else [])
    return min(reversed(ung), key=_con_viet)


def _nguon(s):
    for mau, en in _NGUON:
        s = mau.sub(en, s)
    return s


def them(vi, en):
    """Đăng ký một cặp câu viết sẵn cả hai thứ tiếng ngay trong dữ liệu bài học, trả lại bản tiếng Việt."""
    if _CHINH_XAC.setdefault(vi, en) != en:
        raise ValueError(f"Hai bản dịch khác nhau cho: {vi}")
    return vi


def them_nhieu(*cap):
    """Đăng ký nhiều chữ ngắn; chữ nào đã có bản dịch thì giữ bản cũ để cả trang dùng một cách gọi."""
    for vi, en in cap:
        _CHINH_XAC.setdefault(vi, en)


def mau(vi, en):
    """Đăng ký một câu mẫu có {1}, {2}… (gọi lúc nạp mô-đun). Trả về hàm điền giá trị vào bản tiếng Việt; dich() tự nhận ra câu đã điền."""
    global _MAU
    if sorted(set(_CHO.findall(vi))) != sorted(set(_CHO.findall(en))) or TU_DIEN.setdefault(vi, en) != en:
        raise ValueError(f"Mẫu dịch sai chỗ thay hoặc bị trùng: {vi}")
    _MAU = None
    return lambda *gt: _that(_CHO.sub(lambda m: str(gt[int(m[1]) - 1]), vi))


def dich(s, lang):
    if lang != "en" or not isinstance(s, str):
        return s
    if (loi := s.strip()) in _CHINH_XAC:
        return s.replace(loi, _CHINH_XAC[loi]) if loi else s
    return "\n".join(map(_dong, s.split("\n")))


def dich_sau(o, lang):
    """Dịch mọi chuỗi trong list / tuple / dict lồng nhau (giữ nguyên khoá của dict)."""
    if lang != "en":
        return o
    if isinstance(o, dict):
        return {k: dich_sau(v, lang) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [dich_sau(v, lang) for v in o]
    return dich(o, lang)


_CHUOI = re.compile(r"""(["'])((?:(?!\1).)*)\1""")
_BIEU_THUC = re.compile(r"\{[^{}]*\}")


def _chuoi_trong_ma(m):
    """'… {bieu_thuc} …' -> tra mẫu '… {1} …' rồi trả các biểu thức về chỗ cũ."""
    bt = _BIEU_THUC.findall(m[2])
    dem = iter(range(1, len(bt) + 1))
    vi = _BIEU_THUC.sub(lambda _: "{%d}" % next(dem), m[2])
    en = TU_DIEN.get(vi.strip()) or _CHINH_XAC.get(vi.strip())
    return m[0] if en is None else m[1] + _CHO.sub(lambda x: bt[int(x[1]) - 1], vi.replace(vi.strip(), en)) + m[1]


def dich_ma(ma, lang):
    """Mã Python hiển thị: dịch chú thích, docstring và chuỗi; số dòng không đổi vì mô phỏng dựa vào số dòng."""
    if lang != "en":
        return ma
    ra = []
    for d in ma.split("\n"):
        loi = d.strip().strip('"').strip()
        if loi in _CHINH_XAC and ('"""' in d or loi == d.strip()):
            d = d.replace(loi, _CHINH_XAC[loi])
        elif _VIET.search(d):
            truoc, dau, chu_thich = d.partition("#")
            if dau and chu_thich.strip() in _CHINH_XAC:
                d = truoc + dau + " " + _CHINH_XAC[chu_thich.strip()]
            d = _CHUOI.sub(_chuoi_trong_ma, d)
        ra.append(d)
    return "\n".join(ra)
