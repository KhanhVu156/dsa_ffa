// Chạy sau mach.js, mach_ve.js, mach_bai.js (tests/test_mach_ic.py ghép lại). Mỗi lỗi in một dòng bắt đầu bằng SAI.
const bit=(v,n)=>[...v.toString(2).padStart(n,'0')].map(Number);
const mo=(k,p={})=>{const C=CANH[k];const p0=Object.fromEntries((C.ts??[]).map(t=>[t.k,t.v]));const q={...p0,...p};const L=mach.logic(mach.doc(C.mach(q)));L.nhip(60);return L};
let loi=0;const ok=(t,c)=>{if(!c){loi++;console.log('SAI '+t)}};
// chân hở
for(const [k,C] of Object.entries(CANH)){if(C.tu)continue;for(const v of (C.ts??[]).filter(t=>t.chon).flatMap(t=>t.chon.map(c=>({[t.k]:c[0]}))).concat([{}])){
 const p={...Object.fromEntries((C.ts??[]).map(t=>[t.k,t.v])),...v};const b=mach.doc(C.mach(p));const d=new Array(b.so).fill(0);
 b.pt.filter(q=>q.loai!=='NUT').forEach(q=>q.nut.forEach(i=>i>=0&&d[i]++));
 d.forEach((n,i)=>{if(n<2){const q=b.pt.find(q=>q.nut.includes(i));const j=q.nut.indexOf(i);const bo=(['DFF','TFF','JK'].includes(q.loai)&&j===q.nut.length-1);if(!bo&&!['mos_on_dinh','oa_555','ic_adc','ic_sar','ic_sram','mos_pll'].includes(k))console.log('SAI ho',k,JSON.stringify(v),q.loai,q.ten,'chan',j,JSON.stringify(q.diem[j]))}});
 // nhiều đầu ra nối chung
 if(C.so){const r={};b.pt.forEach(q=>{const o=['VAO','XUNG'].includes(q.loai)?[q.nut[0]]:q.loai==='TRI'?[]:q.loai==='FA'?q.nut.slice(3):['DFF','TFF','JK'].includes(q.loai)?q.nut.slice(-2):['DEN','NUT'].includes(q.loai)?[]:[q.nut.at(-1)];o.forEach(i=>{if(r[i])console.log('SAI chap',k,q.ten,r[i]);r[i]=q.ten})})}
}}
for(const c of ['AND','OR','NAND','NOR','XOR','XNOR','NOT'])for(let i=0;i<4;i++){const L=mo('ic_cong',{c}),[a,b]=bit(i,2);L.vao.A=a;if('B'in L.vao)L.vao.B=b;L.nhip(10);ok(c+i,L.gt('F')==({AND:a&b,OR:a|b,NAND:!(a&b),NOR:!(a|b),XOR:a^b,XNOR:!(a^b),NOT:!a}[c]))}
for(let i=0;i<4;i++){const L=mo('ic_demorgan'),[a,b]=bit(i,2);Object.assign(L.vao,{A:a,B:b});L.nhip(10);ok('dm'+i,L.gt('F1')==!(a&b)&&L.gt('F2')==!(a&b))}
for(let i=0;i<8;i++){const L=mo('ic_cong_bit',{n:1}),[a,b,c]=bit(i,3);Object.assign(L.vao,{A:a,B:b,C:c});L.nhip(10);ok('fa'+i,2*L.gt('Cra')+L.gt('S')===a+b+c)}
for(let i=0;i<512;i++){const L=mo('ic_cong_bit',{n:4});const a=i>>5,b=(i>>1)&15,c=i&1;for(let j=0;j<4;j++){L.vao['A'+j]=(a>>j)&1;L.vao['B'+j]=(b>>j)&1}L.vao.C0=c;L.nhip(60);const s=[3,2,1,0].reduce((s,j)=>2*s+L.gt('S'+j),L.gt('C4'));ok('add'+[a,b,c,s],s===a+b+c)}
for(let i=0;i<64;i++){const L=mo('ic_mux'),v=bit(i,6);Object.assign(L.vao,{A:v[0],B:v[1],I0:v[2],I1:v[3],I2:v[4],I3:v[5]});L.nhip(10);ok('mux'+i,L.gt('Z')===v[2+2*v[0]+v[1]])}
for(const v of [0,1]){let tut=0;const L=mo('ic_tre',{v});L.vao.B=0;for(let i=0;i<60;i++){L.nhip();if(!L.gt('F'))tut++}ok('glitch'+v+' '+tut,v?tut===0:tut===6);for(let i=0;i<8;i++){const [a,b,c]=bit(i,3);Object.assign(L.vao,{A:a,B:b,C:c});L.nhip(60);ok('tre'+v+i,L.gt('F')==((a&&!b)||(b&&c)))}}
{const L=mo('ic_chot',{l:'sr'});const dat=(s,r)=>{Object.assign(L.vao,{S:s,R:r});L.nhip(12);return `${L.gt('Q')}${L.gt('P')}`};ok('sr',[dat(1,0),dat(0,0),dat(0,1),dat(0,0),dat(1,1)].join()==='10,10,01,01,00')}
{const L=mo('ic_chot',{l:'d'});const dat=(d,g)=>{Object.assign(L.vao,{D:d,G:g});L.nhip(12);return `${L.gt('Q')}${L.gt('P')}`};ok('d',[dat(1,1),dat(1,0),dat(0,0),dat(0,1),dat(0,0),dat(1,0)].join()==='10,10,10,01,01,01')}
{const L=mo('ic_ff',{l:'DFF'});L.vao.D=0;L.nhip(60);ok('dff0',L.gt('Q')===0);L.vao.D=1;L.nhip(60);ok('dff1',L.gt('Q')===1)}
{const L=mo('ic_ff',{l:'TFF'});let n=0,c=L.gt('Q');for(let i=0;i<300;i++){L.nhip();if(L.gt('Q')!==c){n++;c=L.gt('Q')}}ok('tff'+n,n===10)}
{const L=mo('ic_ff',{l:'JK'});const f=(j,k)=>{Object.assign(L.vao,{J:j,K:k});L.nhip(60);return L.gt('Q')};ok('jk',f(1,0)===1&&f(0,0)===1&&f(0,1)===0&&f(0,0)===0);Object.assign(L.vao,{J:1,K:1});let a=L.gt('Q');L.nhip(30);ok('jkt',L.gt('Q')!==a)}
{const L=mo('ic_dich',{l:0});const day=[];L.vao.SI=0;L.nhip(150);L.vao.SI=1;L.nhip(30);L.vao.SI=0;for(let i=0;i<4;i++){day.push(['Q3','Q2','Q1','Q0'].map(k=>L.gt(k)).join(''));L.nhip(30)}ok('dich'+day,day.join()==='1000,0100,0010,0001')}
{const L=mo('ic_dich',{l:1});const day=[];for(let i=0;i<9;i++){day.push(['Q3','Q2','Q1','Q0'].map(k=>L.gt(k)).join(''));L.nhip(30)}ok('johnson',new Set(day).size===8&&day[0]===day[8])}
{const L=mo('ic_dem');const day=[];for(let i=0;i<10;i++){day.push(4*L.gt('Q2')+2*L.gt('Q1')+L.gt('Q0'));L.nhip(24)}ok('dem',day.every((v,i)=>!i||v===(day[i-1]+1)%8))}
{const L=mo('ic_trang_thai');const vao=[1,0,1,0,1,1,0,0,1,0,1];let q='S0',z=[],mong=[];L.vao.X=0;L.nhip(144);while(L.gt('CK'))L.nhip();while(!L.gt('CK'))L.nhip();while(L.gt('CK'))L.nhip();let h='';for(const x of vao){L.vao.X=x;L.nhip(14);h+=x;z.push(L.gt('Z'));mong.push(+h.endsWith('101'));L.nhip(22)}ok('tt',z.join()===mong.join())}
// mạch số thực tế
for(let i=0;i<64;i++){const L=mo('ic_ba_tt'),v=bit(i,6);for(let j=0;j<3;j++){L.vao['D'+j]=v[j];L.vao['E'+j]=v[3+j]}L.nhip(10);const lai=new Set([0,1,2].filter(j=>v[3+j]).map(j=>v[j]));const m=lai.size?lai.size>1?3:[...lai][0]:2;ok('bus'+i,L.gt("BUS")===m)}
for(let i=0;i<32;i++){const L=mo('ic_nho_truoc'),v=bit(i,5);Object.assign(L.vao,{A1:v[0],A0:v[1],B1:v[2],B0:v[3],C0:v[4]});L.nhip(20);ok('nho'+i,L.gt('C2')===(2*v[0]+v[1]+2*v[2]+v[3]+v[4])>>2)}
for(let d=0;d<16;d++)for(let sai=0;sai<8;sai++){const L=mo('ic_hamming'),b=[0,0,0,0,0,0,0,0];[b[3],b[5],b[6],b[7]]=bit(d,4);for(const p of [1,2,4])for(let i=p+1;i<8;i++)if(i&p)b[p]^=b[i];b[sai]^=1;for(let i=1;i<8;i++)L.vao['b'+i]=b[i];L.nhip(20);ok('hamming'+[d,sai],4*L.gt('S2')+2*L.gt('S1')+L.gt('S0')===sai)}
for(const d of [2,8,14,22])for(const ky of [14,18,24,32,40]){const L=mo('ic_dinh_thoi',{d,ky});L.nhip(400);ok('dinh thoi'+[d,ky],!!CANH.ic_dinh_thoi.dung(L)===(ky>=d+4))}
for(let i=0;i<64;i++){const L=mo('ic_fpga'),v=bit(i,6);Object.assign(L.vao,{A:v[0],B:v[1],M0:v[2],M1:v[3],M2:v[4],M3:v[5]});L.nhip(60);ok('lut'+i,L.gt('F')===v[2+2*v[0]+v[1]])}
// mọi cảnh: chạy được, đồ thị có số, công thức khớp mô phỏng trong 2 %
for (const [k, C] of Object.entries(CANH)) {
  if (C.tu) continue;
  const p = Object.fromEntries((C.ts ?? []).map((t) => [t.k, t.v])), chu = [C.ten, ...(C.ts ?? []).flatMap((t) => [t.ten, ...(t.chon ?? []).map((c) => c[1])])];
  const ban = mach.doc(C.mach(p));
  chu.push(machVe.soDo(ban, C.ten ?? ""));
  if (C.so) {
    const L = mach.logic(ban); L.nhip(200);
    chu.push(C.bao?.(L, p), JSON.stringify(C.bang?.(L, p)), JSON.stringify(C.song));
    C.song.forEach(([t]) => ok(`${k} ${t}`, [0, 1].includes(L.gt(t))));
  } else {
    const m = mach.may(ban, p.T ?? 300), kq = C.quaDo ? m.quaDo(...C.quaDo(p)) : m.tinh();
    chu.push(C.bao?.(kq, p, m), C.veThem?.(p, kq, m));
    for (const s of C.doThi?.(kq, p, m, ban) ?? []) {
      chu.push(s.ten, ...s.duong.map((d) => d.ten), ...(s.diem ?? []).map((d) => d.ten));
      s.duong.forEach((d) => ok(`${k} đồ thị ${s.ten}`, d.x.length === d.y.length && d.y.some(Number.isFinite)));
    }
    for (const [ten, a, b, dv] of C.soSanh?.(kq, p, m) ?? []) {
      chu.push(ten, a, b, dv);
      if (typeof a === "number" && typeof b === "number") ok(`${k} ${ten}: ${a} ${b}`, Math.abs(a - b) <= (/λ/.test(ten) ? 0.06 : k === "mos_miller" ? 0.12 : 0.02) * Math.abs(a) + 1e-30);
    }
  }
  if (document.documentElement.lang === "en") for (const s of chu) ok(`${k} còn tiếng Việt: ${s}`, !/[àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]/i.test(String(s ?? "")));
}
// bìa Karnaugh: hàm rút gọn đúng ở mọi ô 0 và 1 (300 bảng ngẫu nhiên)
{ let h = 7; const ngau = () => (h = (h * 48271) % 2147483647) / 2147483647;
  for (let lan = 0; lan < 300; lan++) {
    const o = Array.from({ length: 16 }, () => { const r = ngau(); return r < 0.45 ? 1 : r < 0.6 ? "X" : 0; });
    const loc = (g) => o.flatMap((v, m) => (v === g ? [m] : [])), n = mach.rutGon(loc(1), loc("X"), 4);
    ok("karnaugh " + o, o.every((v, x) => v === "X" || n.some(([g, m]) => (x & m) === g) === (v === 1)));
  } }
