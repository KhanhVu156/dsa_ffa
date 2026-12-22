type LienKet = Option<Box<Nut>>;

struct Nut {
    gia_tri: i32,
    tiep: LienKet,
}

#[derive(Default)]
struct DanhSachLienKet {
    dau: LienKet,
}

impl DanhSachLienKet {
    fn them_dau(&mut self, x: i32) {
        let tiep = self.dau.take();
        self.dau = Some(Box::new(Nut { gia_tri: x, tiep }));
    }

    fn them_cuoi(&mut self, x: i32) {
        let mut p = &mut self.dau;
        while let Some(nut) = p {
            p = &mut nut.tiep;
        }
        *p = Some(Box::new(Nut { gia_tri: x, tiep: None }));
    }

    fn chen_sau(&mut self, a: i32, x: i32) {
        let mut p = &mut self.dau;
        while let Some(nut) = p {
            if nut.gia_tri == a {
                let tiep = nut.tiep.take();
                nut.tiep = Some(Box::new(Nut { gia_tri: x, tiep }));
                return;
            }
            p = &mut nut.tiep;
        }
    }

    fn xoa(&mut self, x: i32) {
        let mut p = &mut self.dau;
        while p.as_ref().is_some_and(|nut| nut.gia_tri != x) {
            p = &mut p.as_mut().unwrap().tiep;
        }
        if let Some(nut) = p.take() {
            *p = nut.tiep;
        }
    }

    fn dao(&mut self) {
        let (mut truoc, mut p) = (None, self.dau.take());
        while let Some(mut nut) = p {
            p = nut.tiep.take();
            nut.tiep = truoc;
            truoc = Some(nut);
        }
        self.dau = truoc;
    }

    fn in_ra(&self) {
        let mut p = &self.dau;
        while let Some(nut) = p {
            print!("{} ", nut.gia_tri);
            p = &nut.tiep;
        }
        println!();
    }
}

fn main() {
    let mut ds = DanhSachLienKet::default();
    ds.them_cuoi(5);
    ds.in_ra();
    ds.them_cuoi(9);
    ds.in_ra();
    ds.them_dau(2);
    ds.in_ra();
    ds.xoa(9);
    ds.in_ra();
    ds.them_cuoi(7);
    ds.in_ra();
    ds.chen_sau(2, 4);
    ds.in_ra();
    ds.dao();
    ds.in_ra();
}
