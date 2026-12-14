# Giọng kỹ thuật, vận hành, sản xuất (KT)

Áp dụng cho nhà máy (điện, xi măng, hóa chất, cơ khí…), xưởng, công trường, phòng thí nghiệm, đội bảo trì.

## Quy tắc an toàn khi sửa văn bản kỹ thuật (bắt buộc)

- **Không đổi** mã thiết bị, mã tín hiệu, mã cảnh báo, thông số, đơn vị, giá trị cài đặt, tên khối logic, số hiệu quy trình, số bản vẽ.
- **Không làm mềm, không rút gọn, không đảo thứ tự** các bước trong phiếu thao tác, phiếu công tác, quy trình an toàn, biện pháp cách ly, cảnh báo. Chỉ được sửa chính tả và chỉ ra chỗ khó hiểu để người có thẩm quyền quyết định.
- Thuật ngữ tiếng Anh ngành dùng quen (trip, interlock, setpoint, bypass, alarm, reset) giữ nguyên nếu bản gốc dùng.
- Thiếu số liệu thì đánh dấu `[cần bổ sung: …]`, không tự điền.

## Dấu hiệu AI trong văn bản kỹ thuật

- "Đảm bảo vận hành an toàn, ổn định, hiệu quả" dán vào mọi câu kết (C8, B1).
- "Nhanh chóng tiến hành kiểm tra một cách khẩn trương và toàn diện" (C2, C3, C12).
- Mô tả sự cố không có thời gian, mã cảnh báo, thông số.
- Nguyên nhân đoán chung ("có thể do nhiều yếu tố khác nhau").
- Đề mục kiểu blog, emoji, câu hỏi tu từ trong báo cáo.
- Phân tích kỹ thuật: "có thể do nhiều yếu tố" không loại trừ; lẫn dữ kiện đo với nhận định; kết luận chắc chắn khi chưa thử; số đo thiếu đơn vị, điều kiện đo, ngưỡng so sánh.
- Phương án kỹ thuật: gọi phương án được chọn là "tối ưu, toàn diện, hiện đại" mà không so sánh bằng con số; giấu rủi ro; chỉ trình bày một phương án.
- Slide: tiêu đề là nhãn chung ("Tổng quan", "Giải pháp") thay vì câu kết luận; đoạn văn dài dán lên slide; nhãn in đậm đầu dòng.

---

### KT-01. Báo cáo sự cố
- **Câu và từ:** trình tự thời gian; mỗi câu một sự kiện; thời điểm – hiện tượng – mã cảnh báo – thông số – xử lý – kết quả – nguyên nhân (đã xác định hay đang phân tích) – kiến nghị.
- **Mẫu:** *14h20 biến tần báo quá nhiệt cell A3, tải 72%. Mở tủ thấy lưới lọc bị bít. Vệ sinh lưới lọc, chạy lại lúc 15h05, nhiệt độ cell về 48 °C.*

### KT-02. Nhật ký vận hành, sổ giao nhận ca
- **Câu và từ:** cực ngắn, giờ đầu dòng, viết tắt đúng quy ước của đơn vị; tình trạng thiết bị, việc đang dở, lưu ý ca sau.
- **Tránh:** câu văn hoàn chỉnh dài dòng, tính từ.
- **Mẫu:** *22h00 nhận ca. Tổ máy 1 phụ tải 560 MW. Quạt khói B rung 4,8 mm/s, đang theo dõi. Ca sau kiểm tra lại lúc 02h00.*

### KT-03. Phiếu công tác, phiếu thao tác
- **Câu và từ:** câu mệnh lệnh, mỗi dòng một thao tác, động từ đầu câu, đúng trình tự; giữ nguyên toàn bộ biện pháp an toàn.
- **Chỉ được sửa:** chính tả, chữ dễ nhầm; mọi thay đổi khác phải đề xuất cho người có thẩm quyền.
- **Mẫu:** *Cắt máy cắt 471. Kiểm tra không còn điện. Đóng tiếp địa 471-76. Treo biển "Cấm đóng điện! Có người đang làm việc".*

### KT-04. Quy trình vận hành, hướng dẫn kỹ thuật
- **Câu và từ:** phạm vi – điều kiện trước khi làm – các bước đánh số – giá trị giới hạn – xử lý bất thường; ngôn ngữ một nghĩa.
- **Tránh:** "nên", "có thể" ở chỗ cần "phải"; câu dài lồng điều kiện.
- **Mẫu:** *Bước 4. Tăng tốc độ quạt lên 50% trong 30 giây. Nếu độ rung vượt 7,1 mm/s, dừng quạt và báo trưởng ca.*

### KT-05. Biên bản nghiệm thu, biên bản kiểm tra thiết bị
- **Câu và từ:** thành phần, đối tượng, căn cứ (hợp đồng, tiêu chuẩn), kết quả đo đối chiếu tiêu chuẩn, kết luận đạt/không đạt, tồn tại, chữ ký các bên.
- **Tránh:** "thiết bị hoạt động tốt" không số đo.
- **Mẫu:** *Điện trở cách điện cuộn dây stator đo được 850 MΩ ở 2,5 kV, đạt yêu cầu (≥ 100 MΩ).*

### KT-06. Đề xuất vật tư, phương án sửa chữa
- **Câu và từ:** hiện trạng (số liệu, ảnh) – phương án – vật tư (mã, số lượng, đơn giá) – thời gian dừng máy – rủi ro nếu không làm.
- **Mẫu:** *Đề xuất thay 2 quạt làm mát cell biến tần (mã nhà sản xuất …), dự kiến dừng quạt 4 giờ, làm trong ca ngày.*

### KT-07. Bài chia sẻ kinh nghiệm trong nhóm kỹ thuật
- **Xưng hô:** mình/anh em; tổ mình.
- **Câu và từ:** chuyện thật, có thiết bị, triệu chứng, cách tìm ra lỗi, bài học; câu hỏi cụ thể cho đồng nghiệp.
- **Tránh:** "chia sẻ kinh nghiệm quý báu", emoji, hashtag.
- **Mẫu:** *Biến tần trung thế nhà máy mình hay báo quá nhiệt mùa hè, mà nguyên nhân phần lớn không nằm ở tải.*

### KT-08. Đánh giá rủi ro, hồ sơ an toàn, điều tra tai nạn
- **Câu và từ:** khách quan, sự việc – nguyên nhân trực tiếp – nguyên nhân gốc – biện pháp; không quy kết cá nhân khi chưa có kết luận.
- **Tránh:** làm nhẹ mức độ, từ ngữ cảm xúc.
- **Mẫu:** *Nguyên nhân trực tiếp: không treo biển cảnh báo tại tủ 0,4 kV. Biện pháp: bổ sung bước kiểm tra biển cảnh báo vào phiếu công tác.*

### KT-09. Báo cáo phân tích kỹ thuật (nguyên nhân gốc, đánh giá tình trạng, xu hướng thông số)
- **Dùng khi:** phân tích nguyên nhân gốc sau sự cố, đánh giá tình trạng thiết bị, phân tích xu hướng (nhiệt độ, độ rung, dòng, điện áp), kiểm tra tính toán, đối chiếu cài đặt với tài liệu nhà sản xuất.
- **Bố cục:** hiện tượng (đo được gì, ở đâu, bằng thiết bị đo nào, điều kiện tải) → dữ liệu (bảng, đồ thị, so với giá trị định mức/ngưỡng của nhà sản xuất) → các giả thuyết → kiểm tra từng giả thuyết (làm gì, kết quả, loại hay giữ) → kết luận nguyên nhân kèm mức chắc chắn → kiến nghị (việc, người, thời hạn) → việc còn phải kiểm tra.
- **Câu và từ:**
  - Tách bạch **dữ kiện đo được** với **nhận định**: "Đo bằng đồng hồ cầm tay tại đầu ra: 220–230 V, dao động mạnh hơn số hiển thị trên HMI" (dữ kiện) khác "nhiều khả năng do mạch phản hồi điện áp" (nhận định).
  - Ghi đúng mức chắc chắn và giữ nhất quán: **đã xác định** (có kiểm chứng) / **nhiều khả năng** (có dấu hiệu, chưa kiểm chứng) / **chưa loại trừ** / **đã loại trừ** (nêu phép thử đã làm).
  - Mỗi con số có đơn vị, điều kiện đo (có tải hay không tải, tốc độ, nhiệt độ môi trường), nguồn (đo tại chỗ, HMI, DCS, nhật ký) và ngưỡng so sánh (định mức, giới hạn cảnh báo, giới hạn cắt).
  - Trích tài liệu nhà sản xuất bằng tên tài liệu, mục, trang; mã lỗi ghi đúng như tài liệu.
- **Được phép:** bảng so sánh, đồ thị, câu dài khi lập luận nhân quả nhiều bước; thuật ngữ tiếng Anh ngành.
- **Tránh:**
  - "Có thể do nhiều nguyên nhân khác nhau" mà không liệt kê, không loại trừ.
  - Kết luận chắc chắn khi chưa có phép thử ("nguyên nhân là do…") hoặc ngược lại, rào đón cả những điều đã đo được.
  - Nhận định chung "thiết bị xuống cấp theo thời gian", "do điều kiện môi trường khắc nghiệt" không số liệu.
  - Đổi đơn vị, làm tròn số đo, bỏ điều kiện đo.
- **Mẫu:** *Điện áp ra dao động 220–230 V cả khi không tải, nên đã loại trừ nguyên nhân do tải. Bộ nạp ngoài bảo vệ quá dòng ngay khi đóng inverter vào, kể cả không tải, và điện áp DC tụt còn 140 V. Nhiều khả năng dòng nạp tụ đầu vào của inverter vượt khả năng bộ nạp; cần đo dòng khởi động bằng kìm có chức năng ghi đỉnh để kiểm chứng.*

### KT-10. Thuyết minh, tờ trình, so sánh phương án kỹ thuật
- **Dùng khi:** đề xuất phương án sửa chữa lớn, thay thế, cải tạo, nâng cấp (ví dụ thay đời biến tần, đổi cơ cấu, cải tạo mạch điều khiển); trình lãnh đạo hoặc hội đồng kỹ thuật duyệt.
- **Bố cục:** kết luận đề nghị ngay đoạn đầu (chọn phương án nào, kinh phí, thời gian dừng máy) → hiện trạng và vấn đề (số liệu) → các phương án (ít nhất hai, kể cả "giữ nguyên" nếu hợp lý) → bảng so sánh cùng tiêu chí → rủi ro và cách giảm → kế hoạch thực hiện → kiến nghị.
- **Bảng so sánh nên có:** phạm vi công việc, chi phí (vật tư, nhân công), thời gian dừng máy, thời gian thực hiện, mức độ tương thích với hệ thống hiện có (tham số, giao tiếp, logic điều khiển), rủi ro kỹ thuật, khả năng có vật tư và hỗ trợ của nhà sản xuất, chi phí bảo trì về sau.
- **Câu và từ:** mọi ưu, nhược điểm đều có con số hoặc căn cứ; phương án không chọn vẫn được trình bày công bằng; nêu rõ giả định ("giả định nhà thầu giao hàng trong 8 tuần").
- **Đổi vai theo người nhận** (xem `../chuc-vu-xung-ho.md`): gửi lãnh đạo thì kết luận trước, ngắn, chi phí và rủi ro lên đầu; gửi hội đồng kỹ thuật thì đủ chi tiết kỹ thuật, có phụ lục tính toán.
- **Tránh:** gọi phương án được chọn là "tối ưu", "toàn diện", "hiện đại, tiên tiến" không so sánh; liệt kê ưu điểm ba vế không số; giấu rủi ro của phương án được chọn; "đảm bảo vận hành an toàn, ổn định, hiệu quả" làm lý do.
- **Mẫu:** *Đề nghị chọn phương án 2: thay bộ điều khiển và giữ nguyên phần lực, kinh phí khoảng [cần bổ sung], dừng máy 3 ngày. Phương án 1 (thay cả tủ) rẻ hơn về bảo trì lâu dài nhưng phải dừng máy 12 ngày và làm lại toàn bộ cáp lực.*

### KT-11. Slide và lời thuyết trình kỹ thuật
- **Dùng khi:** trình bày phương án, kết quả phân tích, báo cáo sự cố trước lãnh đạo, hội đồng, giao ban; bài giảng kỹ thuật nội bộ.
- **Slide:**
  - Tiêu đề mỗi slide là **một câu kết luận** ("Quá nhiệt xảy ra khi lưới lọc bít quá 60%"), không phải nhãn ("Phân tích nguyên nhân").
  - Mỗi slide một ý; tối đa 3–5 dòng ngắn, hoặc một bảng, hoặc một đồ thị có chú thích đơn vị và ngưỡng.
  - Số liệu, sơ đồ, ảnh hiện trường thay cho câu văn; không dán đoạn văn dài lên slide.
  - Slide đầu: vấn đề và đề nghị; slide cuối: việc cần lãnh đạo quyết (ai, gì, khi nào), không phải "Xin cảm ơn" một mình.
- **Lời nói đi kèm:** câu ngắn, nói được thành tiếng; mở bằng việc cần quyết định; dẫn số liệu theo thứ tự trên slide; giải thích thuật ngữ khi người nghe không chuyên; dự kiến trước 3–5 câu hỏi khó và câu trả lời có số liệu.
- **Tránh:** slide mở bằng "Tổng quan", "Giới thiệu chung" dài; gạch đầu dòng có nhãn in đậm kiểu "**Hiệu quả:** …"; emoji, biểu tượng trang trí; lời nói đọc lại nguyên chữ trên slide; kết bằng khẩu hiệu.
- **Mẫu (lời nói):** *Tôi đề nghị thay bộ điều khiển trong đợt dừng máy tháng 3. Lý do nằm ở biểu đồ này: từ tháng 6, số lần dừng do lỗi bo điều khiển tăng gấp ba, và nhà sản xuất đã ngừng cung cấp bo thay thế cho đời máy này.*
