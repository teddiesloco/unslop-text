# Văn bản và bài đăng tiếng Anh

Dùng khi văn bản cần sửa là tiếng Anh (bài đăng X, LinkedIn, email, newsletter, README, landing page). Quy trình 2 lượt giống bản tiếng Việt; các dấu hiệu dưới đây đã cập nhật theo thói quen mô hình ngôn ngữ mới nhất 2025–2026.

Chạy kiểm định tự động:

```bash
python3 scripts/unslop_cli.py lint draft.md --genre english
```

## 1. Dấu hiệu cấu trúc (mạnh, sửa ngay)

| Dấu hiệu | Ví dụ | Sửa |
|---|---|---|
| Negative parallelism | *It's not just a tool, it's a mindset.* / *This doesn't mean X. It means Y.* / *Not X, but Y.* | Nói thẳng Y |
| Mic-drop / fragment stacks | *That's the real win.* / *Let that sink in.* / *No hype. No fluff. Just results.* | Bỏ, hoặc gộp thành câu có nội dung thật |
| Pseudo-profound aphorism | *At its core…* / *The real question is…* / *X is the language of Y.* | Phát biểu nhận định cụ thể có căn cứ |
| Staged opener | *Let's dive in.* / *Here's the thing:* / *Honestly?* / *In today's fast-paced world…* | Bỏ màn dạo đầu, vào thẳng dữ kiện |
| Strawman & 2026 corrective framing | *I'm not saying…* / *To be clear…* / *should be treated as X rather than Y* | Nêu thẳng điều muốn nói |
| False agency | *This article explores…* / *The data tells us…* / *The market rewards…* | Đưa chủ thể người thật làm chủ ngữ |

## 2. Dấu hiệu nhịp, dấu câu & trình bày (cập nhật 2026)

- **Rule of three** (kể cả biến thể có mệnh đề đuôi): *innovation, inspiration, and insights*.
- **Em-dash overuse (`—`, `--`)** và **biến thể thay thế 2026 (lạm dụng dấu hai chấm `:`, chấm phẩy `;` và ngoặc đơn)** khi mô hình cố né dấu gạch dài. Bản cuối chỉ giữ em-dash nếu hồ sơ giọng (`--voice`) của tác giả thật sự dùng.
- **Hedging stacks:** *could potentially*, *might arguably*, *to some extent*.
- **Formatting tells:** in đậm nhãn đầu mọi dòng (`- **Key benefit:** ...`), tiêu đề Viết Hoa Từng Chữ (Title Case) lạm dụng trong bài ngắn, emoji/mũi tên ở mọi đề mục.
- **Anti-paraphrase trap:** không đổi từ quen sang từ đồng nghĩa hiếm lạ tai để "né máy dò" — văn tự nhiên dùng từ phổ thông rõ nghĩa kết hợp chi tiết cụ thể.

## 3. Từ vựng AI slop tiếng Anh (đã nạp vào `rules/rules.json`)

*delve, delving, tapestry, testament, pivotal, beacon, foster, harness, unlock, elevate, game-changer, seamless, bespoke, embark, revolutionize, meticulous, intricate, vibrant, ever-evolving, cutting-edge, realm, underscore, bolster, comprehensive solution, vital role, navigate the complexities.*

## 4. Thổi phồng và đuôi phân từ (-ing puff tails)

- *stands as a testament, plays a key/pivotal role, marks a pivotal moment, reflects a broader, evolving landscape, the future looks bright, exciting times ahead.*
- Đuôi `-ing` gắn thêm ý nghĩa: *highlighting, underscoring, symbolizing, reflecting, fostering, showcasing*.
- Giọng quảng cáo rỗng: *nestled, in the heart of, breathtaking, must-visit, renowned, groundbreaking*.
- Né *is/has*: *serves as, stands as, boasts, features, offers* → *is, has*.

## 5. Đồ thừa từ trợ lý

*Great question! / Certainly! / Sure! Here is… / I hope this helps / Let me know if… / As an AI language model / As of my last update / The table below compares…* — dọn nhanh bằng `python3 scripts/unslop_cli.py clean <file>`.

## 6. Mẫu mở rộng 2025–2026 & Thổi hồn ("Clean but Soulless → Has a Pulse")

Một văn bản có thể đạt **0 lỗi từ cấm** nhưng đọc vẫn lạnh ngắt như sách giáo khoa nếu mắc các tật sâu dưới đây:

| Tật ẩn | Dấu hiệu nhận diện | Cách sửa có hồn |
|---|---|---|
| **Signposting & Announcements (`EN4`)** | *Here's what you need to know:*, *Let's break it down:*, *Here's why that matters:* | Cắt bỏ câu dẫn; nói thẳng ý chính luôn |
| **Reassurance Kickers (`EN5`)** | *And that's completely okay.*, *You've got this.*, *And that makes all the difference.* | Bỏ câu vỗ về giả tạo; kết bằng 1 dữ kiện hoặc bước cụ thể |
| **False Ranges (`EN6`)** | *from startups to enterprises*, *from ideation to execution*, *from beginners to experts* | Nêu đúng 1 đối tượng hoặc 1 bước thật sự đang nói tới |
| **Synonym Cycling (Elegant Variation)** | Đổi tên cùng 1 sự vật qua 4 từ đồng nghĩa trong 1 đoạn (*the tool → the platform → the solution → the powerhouse*) | Cứ gọi đúng 1 tên rõ ràng và tự nhiên |
| **Rhetorical Q&A Pairs** | Tự hỏi rồi tự trả lời ngay (*The result? Disaster.*, *Sound familiar? Here's why.*) | Viết thành 1 câu trần thuật thẳng thắn |
| **Sentence-Opener Tics & Hyphen Stacking** | Lặp đầu câu *Look,*, *Here's the thing,*, *Honestly,* hoặc chồng tính từ gạch nối *data-driven, AI-powered, future-ready* | Dùng động từ mạnh + chi tiết đo được |
| **Soulless Neutrality** | Câu nào cũng dài 16–20 từ, giữ thái độ "vừa có ưu vừa có nhược" vô thưởng vô phạt | Cho thấy lập trường rõ ràng, pha câu ngắn 5 từ với câu kể 22 từ và ghi 1 phản ứng thật từ người làm |

### Ví dụ "Sạch từ cấm nhưng vô hồn" → "Có nhịp đập"
- **Clean but soulless:** *The migration took four hours and completed without errors. Several edge cases required manual review, and the team documented the steps for future runs.*
- **Has a pulse:** *The migration finished in four hours with zero crashes — though we still had to babysit three ugly billing edge cases at 11 p.m. Wrote them down before anybody forgets.*

## 7. Nguyên tắc viết ngắn tiếng Anh cho bài mạng xã hội & newsletter

- Câu ngắn, động từ mạnh, bám sát việc đã làm hoặc đã đo: *I tested X on 400 rows. It broke on 12.*
- Một bài một ý lõi; câu đầu 6–15 từ là một nhận định thẳng hoặc quan sát cụ thể, không mở bằng câu chào.
- Số liệu thật thay cho tính từ tâng bốc; 0–1 hashtag, 0–1 emoji.
- Thread: bài 1 tự đứng được; mỗi bài sau 1 ý + bằng chứng; bỏ "🧵👇" và lời hô hào "Follow for more".

## 8. Ví dụ trước / sau

- **Trước:** *In today's fast-paced world, AI is revolutionizing the landscape of industrial maintenance. It's not just a tool — it's a game-changer. 🚀*
- **Sau:** *Fed three months of alarm logs to a small classifier. It grouped 4,120 alarms into 12 root causes in 6 minutes. Two of the 12 were wrong, but it still beat two days of manual triage.*

(Con số trong ví dụ chỉ minh họa giọng văn; khi sửa bài thật, chỉ dùng số liệu từ người viết.)
