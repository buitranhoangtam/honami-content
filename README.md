# Honami Stories

Kho hội thoại phân nhánh của Honami. Mỗi lựa chọn của người học có một câu đáp riêng. Lời thoại dùng tiếng Trung giản thể hoặc tiếng Tây Ban Nha, kèm nghĩa tiếng Anh. Tên truyện và vai người nói dùng tiếng Anh để khớp giao diện.

Bộ đầu tiên có 10 chủ đề, mỗi chủ đề gồm 3 tình huống và 2 phiên bản ngôn ngữ. Mỗi trình độ HSK 1, HSK 2, HSK 3, A1, A2 và B1 có 10 truyện. Hai gói [quán cà phê](stories/cafe.json) và [đi lại trong thành phố](stories/city.json) đi kèm ứng dụng để dùng ngay khi ngoại tuyến.

## Cập nhật học liệu

1. Thêm hoặc sửa tệp UTF-8 dùng xuống dòng LF trong [stories](stories/). Đặt tên tệp theo ID gói, ví dụ `school.json` cho gói `school`.
2. Dùng Python 3.10 trở lên để tạo lại chỉ mục và kiểm tra từ thư mục gốc của kho.

   ```sh
   python catalog.py
   python catalog.py --check
   ```

3. Rà lại lời thoại sau mỗi lựa chọn, nghĩa tiếng Anh, trình độ và từ trọng tâm. Đưa các tệp truyện đã sửa cùng [manifest.json](manifest.json) vào một commit trên nhánh `main`.

Ứng dụng đọc chỉ mục khi người học chọn **Library → Check for updates** hoặc khi đến lịch kiểm tra hằng ngày có mạng. Khi tắt **Auto-download new topics**, người học có thể tải riêng từng chủ đề. Các gói đã lưu vẫn được cập nhật.

## Quy ước dữ liệu

- Mỗi gói có `id`, `title`, `icon` và `stories`. Mỗi truyện có `id` bắt đầu bằng ID gói kèm dấu gạch ngang, `language` (`ZH` hoặc `ES`), `level`, `title`, `speaker`, `focus` và `turns`. ID truyện là duy nhất trong toàn kho.
- Lượt đầu mang ID `start`. Mỗi lượt có một câu `line` và 2–4 lựa chọn `choices`. Mỗi lựa chọn gồm `id`, câu người học nói `say`, câu đáp `reply` và `next` trỏ tới một lượt phía sau. Bỏ `next` ở lựa chọn kết thúc.
- Mỗi câu có `text` và `en`. Chọn từ trọng tâm xuất hiện trong hội thoại và khớp mục từ trong bộ thẻ. Giữ ID của truyện, lượt và lựa chọn ổn định khi sửa câu chữ để người học có thể đọc tiếp.
- `catalog.py` tính kích thước theo byte, SHA-256 và tăng `revision` khi thông tin gói thay đổi. Giữ lại các gói đã phát hành. Mỗi gói có tối đa 60 truyện và 512 KiB. Tổng dung lượng các gói tối đa 16 MiB.
- Kết quả kiểm tra đếm `paths` theo chuỗi lựa chọn từ đầu đến cuối. `shortest` là số câu trong đường đi ngắn nhất. `lines` đếm mỗi vị trí `line`, `say` và `reply` một lần trên toàn bộ dữ liệu.
