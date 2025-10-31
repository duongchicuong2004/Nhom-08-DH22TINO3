## Hướng dẫn nhanh cho AI coding agents (Tiếng Việt)

Mục tiêu: giúp agent nhanh nắm được kiến trúc, cách chạy và những quy ước cụ thể trong project "Block Blast" (một game Pygame nhỏ).

- Điểm khởi đầu: `gamepython.py` — đây là toàn bộ code game (không có server/backend). Mọi thay đổi UI/logic thường nằm trong file này.
- Dữ liệu trạng thái: `highscore.json` (format: {"high_score": <int>}) và `ranking.json` (mảng các object {"name": <str>, "score": <int>}). Các hàm đọc/ghi: `load_high_score`, `save_high_score`, `load_ranking`, `save_ranking`.

- Cách chạy (local dev): máy cần có Python với `pygame` cài đặt. Chạy bằng:

  ```powershell
  python .\gamepython.py
  ```

- Các thư mục chứa tài nguyên (bắt buộc):
  - `âmthanh/` — file âm thanh (.mp3) (ví dụ: `datblock_moi.mp3`, `Xoa_block.mp3`, `nhac_nen.mp3`)
  - `hình ảnh/` — ảnh nền và icon (ví dụ: `bg.jpg`, `setting.png`)

- Các khối kiến trúc và pattern quan trọng trong `gamepython.py`:
  - Biến cấu hình toàn cục: `LUOI_KICH_THUOC`, `O_KICH_THUOC`, `KHE_O`, `PALETTE`, `HINH_DANGS` — sửa trực tiếp để thay đổi kích thước lưới/khối.
  - Lớp `MiengGhep`: đại diện một mảnh (piece) có cả chế độ hiển thị HUD (thu nhỏ) và full (khi kéo). Thay đổi logic drag/drop ở đây ảnh hưởng trực tiếp UX.
  - Bo bài (3 slot): hàm `tao_bo_bai`, sắp xếp hiển thị `sap_xep_tren_hud`.
  - Kiểm tra hợp lệ và đặt mảnh: `co_the_dat`, `dat_mieng`, `dong_cot_day`, `xoa_dong_cot`.
  - Game loop chính: `main()` — xử lý event, render, trạng thái `STATE` ("play" | "over").

- Lưu ý khi sửa/ mở rộng:
  - File là một script đơn lẻ — tránh tách logic thành nhiều file nếu không cần thiết; nếu tách, update cách import/khởi tạo Pygame.
  - File JSON lưu trên cùng thư mục với script; dùng `BASE_DIR` để tạo đường dẫn tương đối.
  - Khi thêm assets, đặt tên không dấu hoặc đảm bảo sử dụng `os.path.join(BASE_DIR, "âmthanh", "file.mp3")` như hiện tại.

- Debugging & kiểm tra nhanh:
  - Nếu Pygame không khởi động, kiểm tra lỗi import/pygame.init() và file asset thiếu (lỗi thường là FileNotFoundError cho sound/image).
  - Kiểm tra format `ranking.json` khi chỉnh sửa thủ công (mảng JSON với các object {name, score}).

- Ví dụ cụ thể trong code:
  - Lưu điểm cao: `save_high_score(diem)` được gọi khi game kết thúc nếu điểm mới > high score.
  - Lưu bảng xếp hạng: sau khi nhập tên (`nhap_ten_nguoi_choi`) file `ranking.json` được cập nhật bằng `save_ranking`.

- Hạn chế hiện tại (đã quan sát từ code):
  - Không có tests, không có virtualenv/requirements.txt.
  - Toàn bộ logic nằm trong một file dài — refactor cẩn trọng để không phá event loop.

Nếu cần, tôi có thể: tách module (logic game / rendering / persistence), thêm `requirements.txt` với `pygame`, hoặc viết hướng dẫn chạy chi tiết hơn. Cho biết bạn muốn mở rộng phần nào.
