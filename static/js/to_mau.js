// Tô màu mã Python, C/C++, Rust, SQL, lệnh Git và Dockerfile trong ô soạn: một <pre> nằm dưới <textarea> chữ trong suốt, cuộn theo nó.
const toMau = (() => {
  const TU = {
    py: ["and as assert async await break class continue def del elif else except False finally for from global if import in is lambda match case None nonlocal not or pass raise return True try while with yield",
      "abs all any bin bool bytes chr dict divmod enumerate filter float frozenset hex input int isinstance len list map max min next open ord pow print range repr reversed round set sorted str sum super tuple type zip"],
    c: ["alignas alignof auto break case catch class concept const constexpr const_cast continue decltype default delete do dynamic_cast else enum explicit extern false final for friend goto if inline mutable namespace new noexcept nullptr NULL operator override private protected public register reinterpret_cast requires return sizeof static static_assert static_cast struct switch template this throw true try typedef typename union using virtual volatile while",
      "bool char double float int int8_t int16_t int32_t int64_t long short signed size_t string uint8_t uint16_t uint32_t uint64_t unsigned void vector map set pair queue stack deque printf scanf puts malloc calloc realloc free cin cout endl std"],
  };
  Object.assign(TU, {
    rs: ["as async await break const continue crate dyn else enum extern false fn for if impl in let loop macro_rules match mod move mut pub ref return self Self static struct super trait true type union unsafe use where while",
      "bool char str u8 u16 u32 u64 u128 usize i8 i16 i32 i64 i128 isize f32 f64 String Vec Option Some None Result Ok Err Box Rc Arc RefCell Cell Mutex HashMap HashSet BTreeMap VecDeque Iterator Drop Copy Clone Debug Default"],
    sql: ["add all alter and as asc begin between by case check commit constraint create cross default delete desc distinct drop else end except exists explain foreign from full group having if in index inner insert intersect into is join key lag left like limit natural not null offset on or order outer over partition plan preceding primary query recursive references right rollback row rows select set table then transaction unbounded union unique update using values view when where window with",
      "abs avg bigint cast coalesce count date dense_rank first_value integer int last_value lead length lower max min numeric nullif rank real round row_number sum substr text total trim upper varchar"],
    git: ["git echo rm lam", "add bisect branch checkout cherry-pick commit diff log merge rebase reflog reset restore revert show status switch"],
    docker: ["ADD ARG AS CMD COPY ENTRYPOINT ENV EXPOSE FROM HEALTHCHECK LABEL RUN SHELL STOPSIGNAL USER VOLUME WORKDIR", "apk apt-get cd go mkdir node npm pip python rm"],
  });
  const SO = String.raw`(?<so>\b(?:0[xX][\da-fA-F_']+|0[bB][01_']+|\d[\d_']*(?:\.\d*)?(?:[eE][-+]?\d+)?)\w*)`;
  const tao = (chuThich, xau, [khoa, san], them = "", co = "gm") =>
    new RegExp(`(?<ct>${chuThich})|(?<xau>${xau})|${them}${SO}|(?<khoa>\\b(?:${khoa.replaceAll(" ", "|")})\\b)|(?<san>\\b(?:${san.replaceAll(" ", "|")})\\b)`, co);
  const MAU = {
    py: tao(String.raw`#.*`, String.raw`(?:\b[rbfuRBFU]{1,2})?(?:"""[^]*?(?:"""|$(?![^]))|'''[^]*?(?:'''|$(?![^]))|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?)`, TU.py),
    // vòng đời ("'a) không phải ký tự nên chỉ nhận 'x' đóng đủ hai dấu; r#"…"# là xâu thô
    rs: tao(String.raw`\/\/.*|\/\*[^]*?(?:\*\/|$(?![^]))`, String.raw`b?r(?<rao>#*)"[^]*?(?:"\k<rao>|$(?![^]))|b?"(?:\\[^]|[^"\\])*"?|b?'(?:\\(?:u\{[^}]*\}|x..|.)|[^'\\\n])'`, TU.rs, String.raw`(?<tien>#!?\[[^\]\n]*\]|\b\w+!(?=\s*[([{]))|`),
    c: tao(String.raw`\/\/.*|\/\*[^]*?(?:\*\/|$(?![^]))`, String.raw`"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?`, TU.c, String.raw`(?<tien>^[ \t]*#[ \t]*\w+(?:[ \t]*<[^>\n]*>)?)|`),
    sql: tao(String.raw`--.*|\/\*[^]*?(?:\*\/|$(?![^]))`, String.raw`'(?:''|[^'])*'?`, TU.sql, "", "gim"),
    git: tao(String.raw`#.*`, String.raw`"(?:\\.|[^"\\\n])*"?|'[^'\n]*'?`, TU.git),
    docker: tao(String.raw`^[ \t]*#.*`, String.raw`"(?:\\.|[^"\\\n])*"?|'[^'\n]*'?`, TU.docker),
  };
  // [[loại hoặc "", chữ]], ghép lại đúng bằng mã gốc
  function tach(ma, nn) {
    const ra = [];
    let cuoi = 0;
    for (const m of ma.matchAll(MAU[nn] ?? MAU.c)) {
      if (m.index > cuoi) ra.push(["", ma.slice(cuoi, m.index)]);
      ra.push([Object.keys(m.groups).find((k) => k !== "rao" && m.groups[k] !== undefined), m[0]]);
      cuoi = m.index + m[0].length;
    }
    if (cuoi < ma.length) ra.push(["", ma.slice(cuoi)]);
    return ra;
  }
  // Trả về hàm vẽ lại, gọi khi nội dung hoặc ngôn ngữ đổi
  function gan(o, ngonNgu) {
    const khung = document.createElement("div"), nen = document.createElement("pre");
    khung.className = "o-ma";
    nen.setAttribute("aria-hidden", "true");
    o.wrap = "off";
    o.before(khung);
    khung.append(nen, o);
    const cuon = () => { nen.scrollTop = o.scrollTop; nen.scrollLeft = o.scrollLeft; };
    const ve = () => {
      nen.replaceChildren(...tach(o.value, ngonNgu()).map(([loai, chu]) => {
        if (!loai) return chu;
        const s = document.createElement("span");
        s.className = "mau-" + loai;
        s.textContent = chu;
        return s;
      }), "\n");
      cuon();
    };
    o.addEventListener("input", ve);
    o.addEventListener("scroll", cuon);
    ve();
    return ve;
  }
  return { tach, gan };
})();
