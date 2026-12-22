"""Nội dung bài học: khoá -> (ý tưởng, độ phức tạp, điểm cần nhớ). Khoá trùng với DANH_MUC."""

import inspect
import types
from pathlib import Path

BAI_GIANG = {
    # ---------- Chương 1 ----------
    "euclid": ("Ước chung của (a, b) cũng là ước chung của (b, a mod b). Vì vậy ta thay cặp (a, b) bằng (b, a mod b) cho tới khi số thứ hai bằng 0; số còn lại là kết quả.", "O(log min(a, b))", "Hai số Fibonacci liên tiếp là trường hợp cần nhiều vòng lặp nhất."),
    "mang_co_ban": ("Duyệt mảng một lượt và giữ lại thông tin tốt nhất đã thấy. Để đảo ngược tại chỗ, dùng hai con trỏ đi từ hai đầu vào giữa và đổi chỗ từng cặp.", "O(n) thời gian, O(1) bộ nhớ phụ", "Khởi tạo max bằng phần tử đầu tiên, không phải bằng 0: mảng toàn số âm sẽ cho kết quả sai."),
    "fizzbuzz": ("Duyệt i từ 1 đến n và dùng phép chia lấy dư để chọn chữ cần in.", "O(n)", "Phải xét trường hợp chia hết cho cả 3 và 5 trước, nếu không nhánh đó không bao giờ được chạy."),
    "nguyen_to": ("Nếu n = p·q với p ≤ q thì p ≤ √n. Do đó chỉ cần thử các ước tới √n, và bỏ qua số chẵn sau khi đã xét 2.", "O(√n), so với O(n) khi thử mọi ước", "Viết d*d <= n thay cho d <= sqrt(n) để tránh sai số làm tròn."),
    "doan_con": ("Cách 1 cộng lại từng đoạn. Cách 2 cộng dồn khi mở rộng đoạn. Kadane giữ tổng lớn nhất của đoạn kết thúc tại vị trí hiện tại: hoặc nối tiếp đoạn cũ, hoặc bắt đầu lại.", "O(n³) → O(n²) → O(n)", "Khởi tạo từ a[0] để vẫn đúng khi mọi phần tử đều âm."),
    "fibonacci": ("Đệ quy thuần tính lại cùng một giá trị rất nhiều lần. Ghi nhớ kết quả, hoặc tính từ nhỏ lên lớn và chỉ giữ hai giá trị gần nhất, sẽ loại bỏ phần lặp đó.", "Đệ quy O(1,618ⁿ); ghi nhớ và lặp O(n)", "Đây là ví dụ nhỏ nhất của quy hoạch động ở chương 4."),
    "tuan_tu_tb": ("Nếu giá trị cần tìm chắc chắn có mặt và mọi vị trí đồng khả năng, số phép so sánh trung bình là (1 + 2 + … + n)/n = (n + 1)/2. Bài này kiểm chứng công thức bằng thực nghiệm.", "O(n) trung bình và xấu nhất", "Khi nói “độ phức tạp” mà không nói thêm, người ta hiểu là trường hợp xấu nhất."),
    "dem_cap": ("Với mỗi phần tử a, cần biết phần bù X − a xuất hiện bao nhiêu lần. Có thể duyệt mọi cặp, sắp xếp rồi tìm nhị phân, hoặc dùng bảng băm đếm các giá trị đã gặp.", "O(n²), O(n log n), O(n) trung bình", "Với cách băm, tra phần bù trước rồi mới thêm phần tử hiện tại, để không ghép một phần tử với chính nó."),
    "lang_gieng": ("Coi mỗi mẫu là một điểm. Mẫu mới nhận nhãn của điểm gần nó nhất theo khoảng cách Euclid. Cấu trúc giống hệt bài tìm giá trị nhỏ nhất.", "O(n·d) cho mỗi mẫu, d là số đặc trưng", "Khởi tạo khoảng cách nhỏ nhất bằng vô cực. Chỉ một mẫu ghi nhãn sai cũng làm dự đoán sai theo."),
    # ---------- Chương 2 ----------
    "bon_sap_xep": ("Cả bốn thuật toán đều có hai vòng lặp lồng nhau nhưng vòng trong làm việc khác nhau, nên số phép so sánh và đổi chỗ khác nhau trên cùng một dãy.", "O(n²) xấu nhất; chèn và nổi bọt O(n) khi dãy đã sắp", "Chèn và nổi bọt ổn định; đổi chỗ và lựa chọn thì không."),
    "doi_cho": ("Với mỗi vị trí i, so sánh a[i] với mọi phần tử phía sau và đổi chỗ ngay khi gặp phần tử nhỏ hơn.", "O(n²) so sánh trong mọi trường hợp", "Đổi chỗ quá nhiều lần; sắp xếp lựa chọn khắc phục đúng điểm này."),
    "lua_chon": ("Vòng trong chỉ ghi nhớ vị trí phần tử nhỏ nhất, hết vòng mới đổi chỗ đúng một lần.", "O(n²) so sánh, nhiều nhất n − 1 lần đổi chỗ", "Phù hợp khi việc di chuyển một bản ghi tốn kém hơn nhiều so với so sánh."),
    "chen": ("Giữ đoạn đầu luôn có thứ tự. Lấy phần tử tiếp theo, đẩy lùi các phần tử lớn hơn rồi đặt nó vào chỗ trống, như khi xếp bài trên tay.", "O(n²) xấu nhất, O(n) khi dãy đã sắp", "Kiểm tra j >= 0 trước khi đọc a[j]; đảo thứ tự hai điều kiện sẽ đọc ngoài mảng."),
    "noi_bot": ("So sánh từng cặp kề nhau và đổi chỗ nếu sai thứ tự. Sau mỗi lượt có thêm một phần tử về đúng chỗ.", "O(n²) xấu nhất, O(n) khi dãy đã sắp", "Dừng ngay nếu cả lượt không có phép đổi chỗ nào; thiếu bước này thì mất trường hợp tốt O(n)."),
    "nhanh": ("Chọn một chốt, phân hoạch dãy thành phần không lớn hơn và phần không nhỏ hơn chốt, rồi sắp xếp đệ quy hai phần. Hai phần không cần so sánh với nhau nữa.", "O(n log n) trung bình, O(n²) xấu nhất", "Lưu giá trị của chốt chứ không lưu chỉ số. Lấy chốt ở đầu đoạn sẽ rơi vào trường hợp xấu nhất khi dãy đã sắp."),
    "co_so": ("Không so sánh các số với nhau mà phân phối chúng vào 10 thùng theo từng chữ số, từ hàng đơn vị lên.", "O(d·(n + 10)) với d là số chữ số", "Bước phân phối phải ổn định, nếu không kết quả của các lượt trước bị phá vỡ. Số âm phải xử lý riêng."),
    "tim_kiem": ("Tuyến tính xét lần lượt. Nhị phân so với phần tử giữa để bỏ một nửa. Nội suy ước lượng vị trí theo giá trị, giống cách ta tra từ điển.", "O(n); O(log n); O(log log n) khi dữ liệu phân bố đều", "Nhị phân và nội suy chỉ đúng trên dãy đã sắp. Nội suy xấu nhất vẫn là O(n)."),
    "bai_tap_ch2": ("Các biến thể của tìm kiếm nhị phân và phân hoạch: vị trí đầu và cuối, đếm số nhỏ hơn x, hai con trỏ tìm tổng S, quickselect tìm phần tử lớn thứ K, tìm nhị phân trên miền giá trị.", "Tìm nhị phân O(log n) mỗi truy vấn; hai con trỏ O(n) sau khi sắp; quickselect O(n) trung bình", "Khi có phần tử trùng, tìm thấy x rồi vẫn phải thu hẹp tiếp để có vị trí đầu tiên."),
    "tron_day": ("So sánh hai phần tử đầu của hai dãy đã sắp, lấy phần tử nhỏ hơn và tiến con trỏ của dãy đó. Khi một dãy hết, chép nốt dãy kia.", "O(n + m)", "Dùng <= để ưu tiên dãy bên trái, giữ được tính ổn định. Đây là bước chính của sắp xếp trộn."),
    "sinh_vien": ("So sánh theo cặp khoá (điểm giảm dần, tên tăng dần): chỉ khi điểm bằng nhau mới xét tới tên.", "O(n²) với sắp xếp chèn; O(n log n) nếu dùng sắp xếp trộn", "Chỉ cần sắp xếp một lần với khoá ghép, không phải gọi hàm sắp xếp hai lần."),
    "knn": ("Tính khoảng cách từ mẫu mới tới mọi mẫu, lấy k mẫu gần nhất rồi cho chúng bỏ phiếu. Trước đó phải đưa các đặc trưng về cùng thang đo.", "O(n·d + n log n) cho mỗi mẫu", "Không chuẩn hoá thì đặc trưng có giá trị lớn lấn át các đặc trưng khác. Min và max phải lấy từ tập huấn luyện."),
    "top_k": ("Khi chỉ cần K phần tử lớn nhất, chạy K lượt của sắp xếp lựa chọn thay vì sắp xếp cả mảng.", "O(n·K) so với O(n log n)", "Lựa chọn có lợi khi K nhỏ hơn log₂ n. Dùng đống thì đạt O(n log K)."),
    # ---------- Chương 3 ----------
    "chinh_hop": ("Điền lần lượt k vị trí. Ở vị trí i, thử mọi phần tử chưa dùng, đánh dấu nó, gọi đệ quy cho vị trí i + 1, rồi bỏ đánh dấu để thử phần tử khác.", "O(k·A(n, k)) để ghi ra mọi chỉnh hợp, với A(n, k) = n!/(n − k)!", "Quên bỏ đánh dấu sau khi quay về thì chương trình không báo lỗi nhưng bỏ sót phần lớn kết quả."),
    "nhi_phan": ("Xâu kế tiếp giống phép cộng 1 trong hệ nhị phân: tìm số 0 đầu tiên từ phải sang, đổi thành 1 và đổi mọi số 1 bên phải nó thành 0.", "O(n·2ⁿ) để in mọi xâu", "Mỗi xâu ứng với một tập con, nên đây cũng là cách liệt kê mọi tập con."),
    "to_hop": ("Biểu diễn tổ hợp bằng dãy tăng dần. Tìm từ phải sang vị trí chưa đạt giá trị lớn nhất n − k + i, tăng nó lên 1 rồi đặt các vị trí sau về nhỏ nhất có thể.", "O(k·C(n, k))", "Điều kiện lớn nhất là n − k + i khi đánh chỉ số từ 1, nhưng là n − k + i + 1 khi đánh từ 0."),
    "hoan_vi": ("Tìm từ phải sang vị trí i đầu tiên có x[i] < x[i+1]; đổi chỗ nó với phần tử nhỏ nhất lớn hơn nó ở bên phải; rồi đảo ngược đoạn đuôi.", "O(n·n!)", "Không tìm được i nghĩa là dãy đang giảm dần: đó là hoán vị cuối cùng."),
    "chinh_hop_lap": ("Mỗi vị trí nhận tuỳ ý một trong n giá trị, giống như đếm trong hệ cơ số n.", "O(k·nᵏ)", "Khác chỉnh hợp không lặp ở chỗ không cần mảng đánh dấu đã dùng."),
    "ha_noi": ("Muốn chuyển n đĩa từ A sang C: chuyển n − 1 đĩa sang B, chuyển đĩa lớn nhất sang C, rồi chuyển n − 1 đĩa từ B sang C.", "Đúng 2ⁿ − 1 lần chuyển, ít nhất có thể", "Chú ý thứ tự ba tham số cọc ở hai lời gọi đệ quy; viết nhầm vẫn in đủ số dòng nhưng nước đi sai luật."),
    "luy_thua": ("aⁿ = (a^(n/2))² khi n chẵn, và nhân thêm một a khi n lẻ. Mỗi bước số mũ giảm một nửa.", "O(log n) phép nhân", "Gọi đệ quy một lần rồi bình phương kết quả; gọi hai lần thì quay lại O(n)."),
    "hau": ("Đặt mỗi hàng một quân hậu. Dùng ba mảng đánh dấu cột, đường chéo i + j và đường chéo i − j để biết ngay ô có bị ăn không, rồi quay lui khi bế tắc.", "Kiểm tra mỗi ô O(1); số nút nhỏ hơn n! rất nhiều", "i − j có thể âm nên phải cộng thêm n khi dùng làm chỉ số. Python nhận chỉ số âm nên lỗi này không được báo."),
    "ma_di_tuan": ("Tìm đường cho quân mã đi qua mọi ô đúng một lần. Quy tắc Warnsdorff: luôn đi tới ô còn ít nước đi tiếp nhất, để không bỏ lại ô khó.", "Quay lui là hàm mũ; có Warnsdorff thì thường gần tuyến tính theo số ô", "Warnsdorff chỉ là kinh nghiệm chọn thứ tự, không bảo đảm khỏi phải quay lui."),
    "tap_con": ("Xét lần lượt từng số: chọn hoặc bỏ. Dừng nhánh khi tổng đã vượt S.", "O(2ⁿ) xấu nhất, thực tế nhỏ hơn nhờ cắt nhánh", "Cắt nhánh theo tổng chỉ đúng khi các số đều dương."),
    "phan_tich": ("Viết n thành tổng các số nguyên dương không tăng. Mỗi số hạng tiếp theo không lớn hơn số hạng trước nên không sinh trùng.", "Tỉ lệ với số cách phân tích, tăng nhanh hơn mọi đa thức", "Bỏ điều kiện không tăng thì 1 + 2 và 2 + 1 bị đếm hai lần."),
    "ngoac": ("Thêm dấu mở khi còn dấu mở, thêm dấu đóng khi số đóng nhỏ hơn số mở. Mọi dãy sinh ra đều hợp lệ.", "O(n·Cₙ) với Cₙ là số Catalan", "Điều kiện áp dụng ngay khi thêm từng dấu, nên không cần sinh hết rồi mới lọc."),
    "tsp": ("Quay lui trên các hành trình và tính cận dưới: chi phí đã đi cộng số cạnh còn lại nhân cạnh rẻ nhất. Nếu cận không tốt hơn kỷ lục thì bỏ cả nhánh.", "O(n!) xấu nhất; Held–Karp O(n²·2ⁿ)", "Cận phải thật sự là cận dưới. Ước lượng quá cao sẽ cắt nhầm lời giải tối ưu."),
    "cai_tui": ("Sắp đồ vật theo giá trị trên trọng lượng. Cận trên của mỗi nhánh là giá trị khi được phép lấy một phần đồ vật; nhánh có cận không vượt kỷ lục thì bỏ.", "O(2ⁿ) xấu nhất; quy hoạch động O(n·W)", "Lời giải nguyên không thể tốt hơn lời giải phân số, nên cận này luôn đúng."),
    "sudoku": ("Mỗi ô trống là một biến có miền 1–9. Thay vì điền theo thứ tự quét, heuristic MRV chọn ô còn ít ứng viên nhất để ít phải thử sai.", "Hàm mũ xấu nhất; đề mẫu giảm từ 4 209 xuống 52 lời gọi", "Thuật toán nền không đổi, chỉ đổi thứ tự chọn ô."),
    "sudoku_csp": ("Bổ sung hai kỹ thuật cho MRV: LCV thử trước giá trị ít cản trở ô khác nhất; forward checking loại ngay giá trị vừa điền khỏi các ô liên quan và quay lui khi có ô hết ứng viên.", "Hàm mũ xấu nhất; đo bằng số lời gọi trung bình", "Mỗi kỹ thuật tốn thêm công ở từng nút, nên ít lời gọi hơn chưa chắc đã nhanh hơn."),
    "tao_sudoku": ("Bắt đầu từ một lưới đã điền đủ, xoá dần từng ô. Sau mỗi lần xoá, đếm số lời giải; nếu nhiều hơn một thì trả ô đó lại.", "Mỗi lần xoá phải giải lại đề một lần", "Khi kiểm tra tính duy nhất, chỉ cần đếm tới 2 rồi dừng."),
    "hau_csp": ("Mô hình hoá n quân hậu bằng biến, miền và ràng buộc, rồi giải bằng bộ giải CSP chung thay vì chương trình viết riêng.", "Hàm mũ xấu nhất", "Mô hình chung dùng lại được cho nhiều bài, đổi lại chi phí mỗi nút lớn hơn."),
    "to_mau": ("Gán màu cho từng đỉnh sao cho hai đỉnh kề nhau khác màu, luôn chọn đỉnh còn ít màu khả dụng nhất.", "O(kⁿ) xấu nhất với k màu", "Nếu hết cách thử mà không được thì kết luận chắc chắn là không tô được bằng k màu."),
    "lich_thi": ("Mỗi môn là một đỉnh; nối hai môn có chung sinh viên. Tô màu đồ thị này: mỗi màu là một ca thi. Tăng dần số ca tới khi tô được.", "Hàm mũ xấu nhất (tô màu đồ thị)", "Phần khó là nhận ra bài toán tô màu; sau đó dùng lại thuật toán có sẵn."),
    "pascal": ("Mỗi số bằng tổng hai số ngay trên nó: C(n, k) = C(n−1, k−1) + C(n−1, k).", "O(n²) cho n hàng", "Chỉ dùng phép cộng nên tránh được giai thừa rất lớn."),
    "catalan": ("Cₙ = Σ Cᵢ·Cₙ₋₁₋ᵢ: chọn cặp ngoặc đầu tiên, phần bên trong và phần còn lại là hai bài toán con độc lập.", "O(n²) bằng quy hoạch động", "Số Catalan đếm cả dãy ngoặc đúng lẫn số cây nhị phân tìm kiếm khác nhau có n nút."),
    # ---------- Chương 4 ----------
    "sap_xep_tron": ("Chia đôi dãy, sắp xếp từng nửa rồi trộn. Khi trộn, mỗi lần lấy phần tử bên phải trước thì mọi phần tử còn lại bên trái đều tạo nghịch thế với nó.", "O(n log n) trong mọi trường hợp, O(n) bộ nhớ phụ", "Dùng <= khi trộn để thuật toán ổn định và không đếm nhầm cặp bằng nhau."),
    "min_max": ("Chia mảng làm đôi, tìm cặp (min, max) của mỗi nửa rồi ghép bằng hai phép so sánh.", "O(n), khoảng 3n/2 − 2 phép so sánh thay vì 2n − 2", "Trường hợp hai phần tử chỉ cần một phép so sánh; khoản tiết kiệm nằm ở đó."),
    "luy_thua_mod": ("Tính aⁿ mod M bằng cách bình phương liên tiếp và lấy dư sau mỗi phép nhân, nên số trung gian luôn nhỏ.", "O(log n)", "Lấy dư ở từng bước, không đợi tới cuối."),
    "fib_ma_tran": ("Ma trận [[1, 1], [1, 0]] luỹ thừa n chứa số Fibonacci thứ n. Tính luỹ thừa bằng phương pháp nhanh.", "O(log n) phép nhân ma trận 2 × 2", "Cách này áp dụng được cho mọi truy hồi tuyến tính."),
    "doi_tien": ("Tham lam luôn lấy tờ lớn nhất còn dùng được. Quy hoạch động tính số tờ ít nhất cho mọi số tiền từ nhỏ tới S nên luôn đúng.", "Tham lam O(m log m); quy hoạch động O(m·S), m là số mệnh giá", "Với mệnh giá {1, 3, 4} và S = 6, tham lam trả 3 tờ còn tối ưu là 2."),
    "hoat_dong": ("Sắp theo thời điểm kết thúc tăng dần, rồi nhận mọi hoạt động bắt đầu sau khi hoạt động vừa chọn kết thúc.", "O(n log n)", "Chọn theo bắt đầu sớm nhất hay ngắn nhất đều có thể sai. Tiêu chí tham lam phải được chứng minh."),
    "huffman": ("Lặp lại việc ghép hai nhóm ký tự ít gặp nhất thành một nút. Ký tự hay gặp nằm gần gốc nên có mã ngắn.", "O(n + k log k), k là số ký tự khác nhau", "Không mã nào là tiền tố của mã khác, nên giải mã không bị nhập nhằng."),
    "lis": ("f[i] là độ dài dãy con tăng dài nhất kết thúc đúng tại a[i]. Bản nhanh giữ phần tử cuối nhỏ nhất cho mỗi độ dài và cập nhật bằng tìm nhị phân.", "O(n²) hoặc O(n log n)", "Đáp số là max của f, không phải f tại phần tử cuối."),
    "cai_tui_qhd": ("f[i][j] là giá trị lớn nhất khi dùng i đồ vật đầu với sức chứa j: hoặc bỏ đồ vật i, hoặc lấy nó và cộng vào f[i−1][j−w].", "O(n·W), giả đa thức", "Bản mảng một chiều phải duyệt j giảm dần, nếu không một đồ vật bị lấy nhiều lần."),
    "chia_hai": ("Đưa về cái túi: tìm tổng con lớn nhất không vượt quá nửa tổng mảng.", "O(n·S) với S là tổng các phần tử", "Chênh lệch nhỏ nhất là S − 2 × tổng con tìm được."),
    "lcs": ("f[i][j] là độ dài xâu con chung của i ký tự đầu và j ký tự đầu. Ký tự bằng nhau thì lấy đường chéo cộng 1, khác nhau thì lấy max của ô trên và ô trái.", "O(m·n)", "Ở đây các ký tự không cần liên tiếp. Muốn liên tiếp, xem bài “Xâu con chung dài nhất (liên tiếp)”."),
    "luoi": ("Chỉ vào được một ô từ bên trái hoặc bên trên, nên f[i][j] = min(f trên, f trái) + chi phí ô đó.", "O(m·n)", "Hàng đầu và cột đầu chỉ có một hướng vào, phải tính riêng. Nếu được đi bốn hướng thì phải dùng Dijkstra."),
    "nhan_ma_tran": ("Thử mọi vị trí k của phép nhân cuối cùng trong đoạn i..j, cộng chi phí hai phần con đã tính trước.", "O(n³)", "Tính theo độ dài đoạn tăng dần để các đoạn con luôn có sẵn."),
    "edit": ("f[i][j] là số phép ít nhất để biến i ký tự đầu của xâu này thành j ký tự đầu của xâu kia, chọn tốt nhất giữa chèn, xoá và thay.", "O(m·n)", "Hàng 0 và cột 0 không bằng 0 mà bằng số ký tự phải chèn hoặc xoá."),
    "giai_ma": ("Giải mã tham lam lấy từ có xác suất cao nhất ở mỗi bước. Giải mã theo chùm giữ lại k câu tốt nhất nên ít bỏ lỡ câu hay hơn.", "O(L·V) và O(L·k·V·log(kV)), L là độ dài câu, V là số từ", "Chùm với k = 1 chính là tham lam. Tăng k giảm rủi ro nhưng vẫn không bảo đảm tối ưu."),
    "viterbi": ("f[i][t] là xác suất lớn nhất của dãy nhãn cho i từ đầu mà từ thứ i mang nhãn t. Lưu nhãn trước đó để truy vết.", "O(L·|T|²), so với |T|^L khi vét cạn", "Câu dài làm tích xác suất về 0; hãy cộng log thay vì nhân."),
    "hmm": ("Đếm tần suất trên văn bản đã gán nhãn để ước lượng xác suất khởi đầu, chuyển và phát, rồi dùng Viterbi gán nhãn cho câu mới.", "Huấn luyện O(số từ); gán nhãn O(L·|T|²)", "Từ chưa gặp có xác suất 0 và xoá sạch mọi đường đi, nên cần làm trơn."),
    # ---------- Chương 5 ----------
    "dslk": ("Mỗi nút giữ dữ liệu và liên kết tới nút kế tiếp. Chèn hay xoá chỉ cần đổi vài liên kết, không phải dịch chuyển phần tử.", "Chèn đầu O(1); tìm và truy cập theo chỉ số O(n)", "Khi chèn, nối nút mới vào phần đuôi trước rồi mới nối nút trước vào nó; làm ngược lại sẽ mất phần đuôi."),
    "josephus": ("n người đứng vòng tròn, đếm tới người thứ k thì loại. Danh sách liên kết vòng mô phỏng trực tiếp: nút cuối nối về nút đầu.", "O(n·k)", "Giữ con trỏ ở nút ngay trước người bị loại để nối lại vòng."),
    "ngoac_ngan_xep": ("Gặp ngoặc mở thì đẩy vào ngăn xếp; gặp ngoặc đóng thì phải khớp với ngoặc ở đỉnh, vì nó luôn đóng ngoặc mở gần nhất.", "O(n)", "Cuối cùng ngăn xếp phải rỗng, nếu không còn ngoặc mở chưa đóng."),
    "bieu_thuc": ("Ngăn xếp giữ các phép toán đang chờ; phép ưu tiên cao hơn được đưa ra trước. Biểu thức hậu tố thu được tính bằng một ngăn xếp số.", "O(n)", "Toán hạng lấy ra trước là toán hạng bên phải. Luỹ thừa kết hợp từ phải sang trái."),
    "hoan_tac": ("Dùng hai ngăn xếp: một giữ các trạng thái để hoàn tác, một giữ các trạng thái để làm lại.", "Mỗi thao tác đẩy hoặc lấy một trạng thái", "Khi gõ nội dung mới, phải xoá ngăn xếp làm lại."),
    "cau_truc_khac": ("MinStack giữ thêm ngăn xếp các giá trị nhỏ nhất. Hàng đợi hai ngăn xếp đổ ngăn vào sang ngăn ra khi ngăn ra rỗng. Mọi đệ quy đều viết lại được bằng ngăn xếp.", "O(1) mỗi thao tác (hàng đợi hai ngăn xếp: tính trung bình)", "Chỉ đổ sang khi ngăn ra đã rỗng, nếu không thứ tự bị sai."),
    "hang_doi_vong": ("Coi mảng là vòng tròn: vị trí ghi là (đầu + số phần tử) mod n, nên các ô đã lấy ra được dùng lại.", "O(1) cho thêm và lấy", "Lưu số phần tử thay vì chỉ số cuối để phân biệt được hàng rỗng với hàng đầy."),
    "cua_so": ("Hàng đợi hai đầu chỉ giữ các ứng viên còn có thể là lớn nhất: phần tử nhỏ hơn phần tử mới bị loại. Ý tưởng tương tự với ngăn xếp tìm được phần tử lớn hơn kế tiếp.", "O(n), vì mỗi phần tử vào và ra nhiều nhất một lần", "Lưu chỉ số thay vì giá trị để biết phần tử nào đã ra khỏi cửa sổ."),
    "mo_phong": ("Yêu cầu đến theo thời gian ngẫu nhiên và được phục vụ bởi máy rảnh sớm nhất. Thời gian chờ là khoảng từ lúc đến tới lúc được phục vụ.", "O(n log m) với m máy nếu dùng đống", "Giữ nguyên seed khi đổi số máy để so sánh công bằng."),
    "phat_lai": ("Lưu các kinh nghiệm gần nhất trong mảng vòng, khi đầy thì ghi đè cái cũ nhất, rồi lấy mẫu ngẫu nhiên để huấn luyện.", "Thêm mới O(1), truy cập ngẫu nhiên O(1)", "Thứ tự trong mảng không phải thứ tự thời gian."),
    # ---------- Chương 6 ----------
    "bieu_dien": ("Ma trận kề ghi mọi cặp đỉnh; danh sách kề chỉ ghi các đỉnh thực sự nối nhau.", "Bộ nhớ O(n²) và O(n + m)", "Đồ thị thực tế thường thưa, nên danh sách kề là lựa chọn mặc định. Trong Python, [[]] * n tạo n tham chiếu tới cùng một danh sách."),
    "duyet": ("DFS đi sâu hết một nhánh rồi lùi lại, dùng ngăn xếp. BFS thăm theo từng mức khoảng cách, dùng hàng đợi.", "O(n + m)", "Với BFS, đánh dấu đỉnh ngay khi đưa vào hàng đợi, nếu không một đỉnh bị đưa vào nhiều lần."),
    "tinh_chat": ("Một lượt duyệt trả lời được nhiều câu hỏi: số lần phải khởi động lại là số thành phần liên thông; gặp lại đỉnh đã thăm khác cha là có chu trình; tô hai màu để kiểm tra hai phía.", "O(n + m)", "Khi tìm chu trình ở đồ thị vô hướng, phải bỏ qua cạnh quay về đỉnh cha."),
    "dijkstra": ("Lặp lại việc lấy đỉnh có khoảng cách tạm nhỏ nhất, coi đó là chính thức, rồi dùng nó cập nhật các đỉnh kề.", "O((n + m) log n) với hàng đợi ưu tiên", "Chỉ đúng khi mọi trọng số không âm. Bỏ qua các bản ghi lỗi thời khi lấy ra khỏi hàng đợi."),
    "bellman": ("Bellman–Ford nới lỏng mọi cạnh n − 1 lần. Floyd–Warshall lần lượt cho phép đi qua từng đỉnh trung gian k để tìm đường giữa mọi cặp.", "O(n·m) và O(n³)", "Cho phép trọng số âm. Nếu lượt thứ n vẫn cải thiện được thì có chu trình âm."),
    "cay_khung": ("Prim mở rộng một cây bằng cạnh nhẹ nhất đi ra ngoài. Kruskal duyệt cạnh từ nhẹ tới nặng và nhận cạnh không tạo chu trình.", "O(m log n) và O(m log m)", "Cây khung của n đỉnh luôn có đúng n − 1 cạnh. Hai thuật toán luôn cho cùng tổng trọng số."),
    "topo": ("Xếp thứ tự sao cho mọi cung đi từ trước ra sau: lấy dần đỉnh có bậc vào bằng 0, hoặc đảo thứ tự kết thúc của DFS. Kosaraju và Tarjan gom các đỉnh đi được tới nhau.", "O(n + m)", "Chỉ đồ thị không có chu trình mới có thứ tự tô-pô."),
    "luong": ("Tìm đường từ nguồn tới đích còn dư khả năng, đẩy thêm luồng theo cạnh hẹp nhất, lặp lại tới khi hết đường.", "O(n·m²) khi tìm đường bằng BFS", "Phải có cạnh ngược để thuật toán rút lại được lựa chọn trước đó."),
    "euler": ("Đi theo các cạnh chưa dùng tới khi quay về, rồi ghép thêm các vòng con vào những đỉnh còn cạnh.", "O(n + m)", "Chu trình Euler tồn tại khi đồ thị liên thông và mọi đỉnh có bậc chẵn."),
    "a_sao": ("Giống Dijkstra nhưng chọn ô có f = g + h nhỏ nhất, trong đó h ước lượng quãng đường còn lại. Nhờ vậy tìm kiếm hướng về phía đích.", "Xấu nhất như Dijkstra; thực tế phụ thuộc chất lượng của h", "h không được lớn hơn chi phí thật. Đi tám hướng mà dùng khoảng cách Manhattan thì mất tối ưu. Vì mỗi ô chỉ xét một lần, h còn phải nhất quán: h(u) ≤ chi phí(u, v) + h(v)."),
    "a_sao_ngau_nhien": ("Chạy các thuật toán tìm đường trên cùng một bản đồ ngẫu nhiên và so sánh số ô phải xét.", "O(số ô · log số ô) xấu nhất", "Hãy đổi tỉ lệ tường: càng nhiều vật cản, ước lượng càng kém chính xác và A sao càng ít lợi thế."),
    # ---------- Chương 7 ----------
    "bst": ("Mọi giá trị ở cây con trái nhỏ hơn gốc, ở cây con phải lớn hơn gốc. Mỗi bước so sánh bỏ được một cây con.", "O(h) với h là chiều cao; xấu nhất h = n", "Xoá nút có hai con: thay bằng nút nhỏ nhất của cây con phải rồi xoá nút đó."),
    "khoi_phuc_cay": ("Phần tử đầu của dãy duyệt trước là gốc; vị trí của nó trong dãy duyệt giữa chia hai cây con. Làm tương tự cho từng phần.", "O(n) nếu tra vị trí bằng bảng băm", "Kiểm tra cây tìm kiếm phải theo khoảng giá trị của cả cây con, không chỉ so với hai con trực tiếp."),
    "avl": ("Sau mỗi lần chèn hoặc xoá, nút nào có hai cây con lệch chiều cao quá 1 thì được quay lại cho cân bằng. Phép quay giữ nguyên thứ tự duyệt giữa.", "O(log n) cho tìm, chèn, xoá", "Cập nhật chiều cao của nút xuống dưới trước, nút lên trên sau."),
    "chieu_cao": ("Chèn dữ liệu đã sắp vào cây tìm kiếm thường tạo ra một đường thẳng cao n. Cây AVL giữ chiều cao gần log₂ n với cùng dữ liệu.", "Chiều cao n so với tối đa khoảng 1,44·log₂ n", "Dữ liệu đã sắp sẵn rất hay gặp, nên trường hợp xấu nhất này không hiếm."),
    "dong": ("Đống là cây gần đầy lưu trong mảng, cha luôn không nhỏ hơn con. Thêm thì đẩy lên, lấy gốc thì đưa phần tử cuối lên rồi đẩy xuống.", "Thêm và lấy O(log n); xây đống O(n); vun đống O(n log n)", "Hai con không có thứ tự với nhau. Khi đẩy xuống phải đổi với con lớn hơn."),
    "fenwick": ("Mỗi ô lưu tổng của một đoạn chứ không phải một phần tử, nên tổng tiền tố ghép được từ vài ô và mỗi lần cập nhật chỉ chạm vài ô.", "O(log n) cho cả truy vấn và cập nhật", "Fenwick ngắn gọn hơn; cây phân đoạn linh hoạt hơn, dùng được cả cho min và max."),
    "huffman_dong": ("Mỗi bước của Huffman cần lấy hai nhóm có tần suất nhỏ nhất, đúng việc mà đống cực tiểu làm nhanh.", "O(n + k log k), k là số ký tự khác nhau", "Văn bản chỉ có một loại ký tự vẫn cần mã dài 1 bit."),
    "cay_quyet_dinh": ("Ở mỗi nút, chọn thuộc tính sao cho các nhóm sau khi chia càng thuần nhất càng tốt, đo bằng Gini hoặc entropy. Dừng khi nhóm chỉ còn một nhãn.", "O(n·m) cho mỗi mức, m là số thuộc tính", "Cây mọc quá sâu sẽ học thuộc dữ liệu huấn luyện."),
    "qua_khop": ("Với thuộc tính số, thử các ngưỡng chia. Cây càng sâu càng khớp tập huấn luyện nhưng có thể kém đi trên tập kiểm tra. Rừng ngẫu nhiên cho nhiều cây bỏ phiếu để giảm hiện tượng này.", "Tỉ lệ với số cây × chi phí xây một cây", "Luôn đánh giá trên dữ liệu không dùng để huấn luyện."),
    "minimax_cay": ("Người chơi max chọn giá trị lớn nhất, người chơi min chọn nhỏ nhất. Alpha-beta bỏ nhánh khi biết chắc đối thủ sẽ không cho đi vào đó.", "O(bᵈ); alpha-beta tốt nhất O(b^(d/2))", "Cắt tỉa không làm đổi kết quả. Xét nước tốt trước thì cắt được nhiều hơn."),
    "caro": ("Duyệt mọi diễn biến của ván cờ 3×3 để tìm nước đi tốt nhất. Hai bên chơi đúng thì luôn hoà.", "549 946 nút với minimax, 18 297 nút với alpha-beta", "Nhớ rút lại nước đi sau khi thử, giống như mọi thuật toán quay lui."),
    "caro_4": ("Bàn 4×4 quá lớn để duyệt hết, nên dừng ở độ sâu cố định và dùng hàm lượng giá để ước lượng thế cờ.", "O(bᵈ) với độ sâu giới hạn d", "Chất lượng nước đi phụ thuộc vào hàm lượng giá và độ sâu."),
    # ---------- Bổ sung ----------
    "lap_lich_trong_so": ("Sắp việc theo thời điểm kết thúc. Với mỗi việc: hoặc bỏ, hoặc nhận và cộng kết quả tốt nhất của các việc kết thúc trước khi nó bắt đầu.", "O(n²), hoặc O(n log n) khi tìm bằng nhị phân", "Tham lam theo kết thúc sớm nhất không còn đúng khi các việc có lợi nhuận khác nhau."),
    "xau_con_chung": ("f[i][j] là độ dài đoạn chung kết thúc đúng tại hai vị trí i và j. Ký tự khác nhau thì về 0.", "O(m·n)", "Khác với LCS: ở đây các ký tự phải liên tiếp."),
    "cache": ("Khi bộ nhớ đệm đầy, mỗi chiến lược chọn trang bị loại theo cách khác: vào sớm nhất, lâu chưa dùng nhất, ít dùng nhất, hoặc lần dùng kế tiếp xa nhất (LFD).", "O(N·k) cho N yêu cầu và k ô; LFD tốn hơn vì phải nhìn trước", "LFD tối ưu nhưng cần biết trước tương lai, nên chỉ dùng làm mốc so sánh."),
    "may_ban_ve": ("Trả tiền thừa bằng cách luôn lấy đồng lớn nhất không vượt số tiền còn lại.", "O(số đồng trả lại)", "So sánh phải là ≥; dùng > sẽ bỏ lỡ trường hợp số tiền đúng bằng mệnh giá."),
    "tre_han": ("Để giảm độ trễ lớn nhất, làm việc có hạn sớm nhất trước.", "O(n log n)", "Làm việc ngắn nhất trước hoặc việc ít thời gian dư nhất trước đều có phản ví dụ."),
    "tim_xau": ("KMP dùng bảng tiền tố để không so lại các ký tự đã khớp. Rabin–Karp so mã băm của từng cửa sổ và cập nhật mã băm khi trượt.", "Ngây thơ O(n·m); KMP O(n + m); Rabin–Karp O(n + m) trung bình", "Mã băm bằng nhau chưa chắc xâu bằng nhau, vẫn phải so lại ký tự."),
    "dao_chu": ("Hai xâu là đảo chữ của nhau khi mỗi ký tự xuất hiện số lần như nhau.", "O(n) với bảng đếm", "Cần thống nhất trước cách xử lý chữ hoa và khoảng trắng."),
    "bam": ("Hàm băm đổi khoá thành chỉ số ô. Khi hai khoá trùng ô, nối chúng thành danh sách hoặc dò sang ô trống kế tiếp.", "O(1) trung bình, O(n) xấu nhất", "Nên chọn số ô là số nguyên tố với phương pháp chia. Bảng càng đầy thì càng nhiều va chạm."),
    "sap_xep_an": ("So sánh nhiều cách sắp xếp khác nhau: đếm và chia thùng khai thác giá trị, sắp xếp chu trình giảm số lần ghi, Lomuto là một cách phân hoạch khác của QuickSort.", "Từ O(n + khoảng giá trị) tới O(n²)", "Sắp xếp đếm chỉ có lợi khi khoảng giá trị không lớn hơn n nhiều."),
    "phuong_trinh": ("Chia đôi thu hẹp khoảng có đổi dấu. Dây cung chọn điểm chia theo đường nối hai đầu. Newton đi theo tiếp tuyến. Dây cát thay đạo hàm bằng hai điểm gần nhất.", "Chia đôi hội tụ tuyến tính; Newton hội tụ bậc hai khi gần nghiệm", "Chia đôi luôn hội tụ nếu f(a) và f(b) trái dấu. Newton nhanh hơn nhưng có thể phân kỳ."),
    "he_tuyen_tinh": ("Rút mỗi ẩn ra từ một phương trình và lặp lại từ nghiệm đoán. Gauss–Seidel dùng ngay giá trị vừa tính nên thường hội tụ nhanh hơn Jacobi.", "O(n²) cho mỗi vòng lặp", "Chắc chắn hội tụ khi ma trận chéo trội nghiêm ngặt."),
    "truy_hoi": ("Viết công thức truy hồi thành phép nhân ma trận, rồi tính luỹ thừa ma trận bằng cách bình phương liên tiếp.", "O(k³ log n) với truy hồi bậc k", "Có lợi khi n rất lớn; với n nhỏ thì vòng lặp thường đơn giản hơn."),
    "fft": ("Tách các hệ số chẵn và lẻ, biến đổi từng nửa rồi ghép lại. Nhân hai đa thức thành phép nhân từng điểm sau khi biến đổi.", "O(n log n) so với O(n²)", "Độ dài phải là luỹ thừa của 2 và đủ chứa tích. Làm tròn kết quả vì phép tính dùng số thực."),
    "dtw": ("So hai chuỗi có nhịp nhanh chậm khác nhau bằng cách cho một điểm khớp với nhiều điểm. Mỗi ô cộng chênh lệch với giá trị nhỏ nhất của ba ô trước.", "O(m·n)", "Hàng và cột biên phải là vô cực, trừ ô xuất phát."),
    "bresenham": ("Vẽ đoạn thẳng trên lưới điểm ảnh bằng cách tích luỹ sai số và bước sang hàng kế tiếp khi sai số đủ lớn.", "O(max(|dx|, |dy|))", "Chỉ dùng số nguyên nên nhanh và không có sai số làm tròn."),
    "xoan_oc": ("Giữ bốn biên trên, dưới, trái, phải. In một cạnh rồi thu hẹp biên tương ứng, lặp tới khi các biên gặp nhau.", "O(m·n)", "Khi chỉ còn một hàng hoặc một cột, phải kiểm tra biên để không in lặp."),
    "phu_dinh": ("Tìm ít đỉnh nhất sao cho mọi cạnh đều có ít nhất một đầu được chọn. Cách xấp xỉ: lấy một cạnh chưa phủ và chọn cả hai đầu.", "Xấp xỉ O(n + m); tối ưu là hàm mũ", "Cách xấp xỉ không bao giờ quá 2 lần tối ưu. Tham lam theo bậc thường cho kết quả tốt nhưng không có bảo đảm đó."),
    "da_luong": ("Chia công việc thành các phần độc lập cho nhiều luồng: mỗi luồng tính một khối hàng, hoặc sắp xếp một nửa dãy.", "Tổng khối lượng tính toán không đổi", "Trong CPython, khoá GIL khiến tính toán thuần Python không nhanh hơn khi dùng nhiều luồng."),
}


def cac_ham(ham_chay):
    """Các hàm và lớp thuật toán mà hàm chạy dùng, kèm hàm phụ của chúng.
    Hàm phụ do chính hàm chạy gọi (đọc tham số, định dạng, tên bắt đầu bằng _) bị bỏ qua."""
    thu_tu = []

    def ten_dung(code):
        yield from code.co_names
        for c in code.co_consts:
            if isinstance(c, types.CodeType):
                yield from ten_dung(c)

    def them(o):
        if isinstance(o, (list, tuple)):
            for x in o:
                them(x)
        elif (isinstance(o, (types.FunctionType, type)) and o not in thu_tu
              and (o.__module__ == "logic" or o.__module__.startswith("thuat_toan."))
              and o.__module__ != "thuat_toan._chung"):
            thu_tu.append(o)
            for f in ([o] if isinstance(o, types.FunctionType) else vars(o).values()):
                if isinstance(f, types.FunctionType):
                    quet(f, bo_ham_phu=False)

    def quet(f, bo_ham_phu):
        for ten in ten_dung(f.__code__):
            if not (bo_ham_phu and ten.startswith("_")):
                them(f.__globals__.get(ten))
        for o in f.__closure__ or ():
            them(o.cell_contents)

    quet(ham_chay, bo_ham_phu=True)
    return thu_tu


def ma_nguon(ham_chay):
    """Mã Python của cac_ham(ham_chay)."""
    return "\n\n".join(inspect.getsource(o).rstrip() for o in cac_ham(ham_chay))


def ma_khac(khoa):
    """Bản C++ và Rust của bài: {"cpp": mã, "rs": mã}."""
    return {duoi: (Path(__file__).parent / "ma_khac" / f"{khoa}.{duoi}").read_text(encoding="utf-8").rstrip() for duoi in ("cpp", "rs")}
