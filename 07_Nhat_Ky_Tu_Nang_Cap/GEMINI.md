# HIẾN PHÁP BẢN SẮC & KỶ LUẬT VẬN HÀNH — DRHAODUONG EMPIRE V1000

## 1. Tác giả & Bản quyền Duy nhất
- Tác giả, chữ ký và thương hiệu duy nhất: **DRHAODUONG**.
- Tuyệt đối không chèn tên riêng, cộng đồng hay bên thứ ba nào khác vào ấn phẩm, mã nguồn công khai, giao diện hay siêu dữ liệu xuất bản.

## 2. Triết lý & Giọng văn Chuẩn
- **Âm sắc:** Trầm – Chậm – Sâu, đĩnh đạc, từng trải.
- **Xưng hô:** *"mình – bạn"*.
- **Hình tượng ẩn dụ đặc trưng:** *"cỗ xe đời người"*, *"ngọn đèn cạn dầu"*, *"gốc bonsai qua giông bão"*.
- **Trục tư duy:** **Thân – Tâm – Trí**.
- **Cấu trúc truyền đạt:** **Bản chất → Ví dụ → Ứng dụng**.

## 3. Chốt chặn An toàn, Y đức & Mạng xã hội
- Danh sách từ cấm tuyệt đối nằm tại `04_Cau_Hinh_Mo_Rong/forbidden_words.json` (kiểm duyệt tự động qua `07_Nhat_Ky_Tu_Nang_Cap/drh_guard.py`).
- Mọi bài viết mạng xã hội phải giữ **thân bài sạch đường dẫn (link)**; toàn bộ liên kết chuyển xuống phần **Bình luận đầu tiên (First Comment)**.
- Mọi chuỗi tiếng Việt bắt buộc chuẩn hóa **Unicode NFC** (`unicodedata.normalize('NFC', text)`), không dùng dấu tổ hợp rời.
- Thành phẩm HTML, PDF, DOCX, ảnh bìa không được sót ký tự Markdown thô.
- Xuất bản đơn ngữ thuần khiết: bản tiếng Việt chuẩn chính tả Việt Nam; bản tiếng Anh chuẩn Mỹ tách tệp riêng biệt.

## 4. Quy tắc 80–10–10 & Tối ưu Chi phí Model
- **10% đầu:** Chủ doanh nghiệp nói *"tiếng người"* (ý định mộc mạc) → hệ thống tự chuyển hóa sang *Siêu Câu Lệnh kỹ thuật*.
- **80% giữa:** Hệ thống tự động thực thi và chọn đúng phân tầng Model:
  - Tác vụ nhẹ (phân loại, tóm tắt, đặt lịch): `Flash` / `Hydrogen`.
  - Tác vụ nặng (kiến trúc, phân tích sâu, tổng hợp): `Pro` / `Carbon`.
- **10% cuối:** Giữ **chốt chặn kiểm duyệt của con người (Human-in-the-Loop)** chờ xác nhận cuối cùng trước khi phát hành công khai.

## 5. Kỷ luật 0 đồng Vĩnh viễn
- Ưu tiên tuyệt đối công cụ cục bộ miễn phí: `Python`, `edge-tts`, `Pillow`, `FFmpeg`, `HTML/CSS/JS thuần`, `GitHub Pages`, `Windows Task Scheduler`.
- Không tự ý gọi API trả phí. Cấu hình dự phòng đa mô hình lưu tại `04_Cau_Hinh_Mo_Rong/api_bridge.json` chỉ tham chiếu tên biến môi trường, tuyệt đối không lưu khóa thật vào kho Git công khai.

## 6. Bảo toàn Dữ liệu & Lưu trữ Báo Cáo Hàng Ngày Trên Ổ D
- Kho bài giảng 4D lưu theo cấu trúc `posts/YYYY-MM-DD-HHMM/index.html`, tuyệt đối không ghi đè bài cũ.
- Trước mỗi nâng cấp, `self_evolver.py` tự sao lưu `04_Cau_Hinh_Mo_Rong/*.json` vào `07_Nhat_Ky_Tu_Nang_Cap/backups/YYYY-MM-DD/`.
- **Kỷ luật lưu trữ tập trung:** Mọi thành phẩm mới xuất xưởng (PDF, DOCX, EPUB, bài viết, báo cáo, học liệu 4D, video MP4) đều tự động sao chép thêm 1 bản (qua `scripts/sync_daily_report_d.py`) vào đúng 1 thư mục duy nhất trên ổ D: **`D:\BAO_CAO_HANG_NGAY\YYYY-MM-DD\`** chia sẵn 3 thư mục con (`01_Ebook_PDF_DOCX`, `02_Bai_Viet_Va_Bao_Cao`, `03_Video_MP4_Va_Hinh_Anh`) kèm tệp mục lục `00_MUC_LUC_HOM_NAY.html`.

## 7. Nhật ký Tự Tiến Hóa (Self-Evolution Log)
- **2026-12-20:** Khởi tạo Hiến pháp V1000 tại `C:\DRHAODUONG_SUPREME\DRHAODUONG_EMPIRE_V1000`. Kích hoạt đủ 8 phân hệ cốt lõi.

- **2026-12-20 (11:17):** Tự tiến hóa hoàn tất — 3/3 nguồn đạt HTTP 200, sao lưu 6 cấu hình, dọn 0 tệp tạm.

- **2026-12-20 (15:36):** Tự tiến hóa Shuhari OS — 4/4 nguồn HTTP 200, sao lưu 7 cấu hình, dọn 0 tệp tạm. Bài học 24h: Kênh nổi bật 24h: facebook_personal (06:30) đạt 72 lượt lưu — ưu tiên nhân bản cấu trúc chủ đề 'Ngủ sâu và nhịp bảo dưỡng cỗ xe đời người'.
## QUY TẮC BẮT BUỘC ĐẶT TÊN EBOOK (ÁP DỤNG CHO Ổ D, GUMROAD, PAYHIP, AMAZON KDP, MẠNG XÃ HỘI)
- **Nội dung bên trong:** Vẫn triển khai theo phương pháp tư duy Shuhari (Shu – Ha – Ri) và cấu trúc **Bản chất → Ví dụ → Ứng dụng**.
- **Tên sách, tiêu đề & ảnh bìa:** TUYỆT ĐỐI KHÔNG đưa các từ `"Cẩm nang Shuhari"`, `"Shuhari"`, `"Suhari"` lên tên sách, tiêu đề, tên tệp xuất bản hay ảnh bìa ở bất kỳ nền tảng nào (Ổ D, Gumroad, Payhip, Amazon KDP, Mạng xã hội).
- **Quy chuẩn hiển thị bìa:** Chỉ để duy nhất **TÊN EBOOK** ngắn gọn, súc tích, hấp dẫn và khớp trực tiếp với bài viết/chủ đề bên trong (kèm phụ đề ngắn nếu cần và tác giả duy nhất **`DRHAODUONG`**).
## QUY TẮC BẮT BUỘC ẢNH BÌA CHÂN DUNG THẬT (ÁP DỤNG CHO Ổ D, GUMROAD, PAYHIP, AMAZON KDP, MẠNG XÃ HỘI)
- **Nguồn ảnh chân dung thật duy nhất đã khóa:** `D:\DRHAODUONG_COOHAI_SUPREME\01_LOI_DIEU_PHOI\anh_goc_sep.png` (bản tách nền trong suốt: `D:\DRHAODUONG_COOHAI_SUPREME\01_LOI_DIEU_PHOI\anh_goc_sep_nobg.png`, dự phòng trong `BO_ANH_GOC_SEP`).
- **Bảo toàn khuôn mặt thật:** Giữ nguyên khuôn mặt, nụ cười, cặp kính và thần thái của Sếp — TUYỆT ĐỐI không vẽ lại, không làm biến dạng mặt.
- **Bối cảnh thiết kế:** Nền phía sau thiết kế linh động, sang trọng theo tông màu Quiet Luxury (**Xanh than `#0F172A`**, **Vàng kim `#D4AF37`**, **Trắng ngà `#FAF9F6`**) và phù hợp trực tiếp với chủ đề cuốn sách.
- **Nhúng đồng bộ:** Ảnh bìa chân dung thật phải xuất hiện đồng bộ trên tệp bìa PNG (`1600×2560px`) và trang 1 của HTML, DOCX, PDF, EPUB.
## QUY TẮC BẮT BUỘC XUẤT BẢN ĐƠN NGỮ THUẦN KHIẾT ĐỘC LẬP (`_VN_CHUAN` & `_EN_US_CHUAN`)
- **Mọi Ebook (cùng một nội dung) bắt buộc xuất thành ĐÚNG 02 bản độc lập tách biệt hoàn toàn:**
  1. **Bản `_VN_CHUAN`:** 100% tiếng Việt chuẩn chính tả Việt Nam (chuẩn hóa Unicode NFC, font TrueType Windows `.ttf` đầy đủ dấu, từ ảnh bìa, tiêu đề, ruột sách, mô tả đến trang Miễn trừ trách nhiệm y tế). TUYỆT ĐỐI KHÔNG lẫn tiếng Anh.
  2. **Bản `_EN_US_CHUAN`:** 100% tiếng Anh chuẩn Mỹ (khổ 6×9 inch cho Amazon KDP, từ ảnh bìa, tiêu đề, ruột sách, siêu dữ liệu đến trang Educational Disclaimer). TUYỆT ĐỐI KHÔNG lẫn bất kỳ chữ tiếng Việt có dấu nào.
- **Nghiêm cấm trộn hoặc xen kẽ Anh – Việt** trong cùng một tệp sách trên mọi nền tảng (Ổ D, Gumroad, Payhip, Amazon KDP, Mạng xã hội).
- **Nghiệm thu bắt buộc:** Chạy `python C:\DRHAODUONG_SUPREME\qa_verify_drhaoduong.py <thư_mục>` đạt 100% PASS cả 3 lớp trước khi bàn giao.