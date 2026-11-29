# Kiểm chứng bản ROS 2 Jazzy

Repository: https://github.com/phongbk64/FAST-Calib-ROS2-Jazzy

- Kiểm tra cài mới Ubuntu 24.04 amd64 đã thành công: https://github.com/phongbk64/FAST-Calib-ROS2-Jazzy/actions/runs/46270952472
- Commit mã chương trình được CI kiểm tra: `3e61f8083f49cc0f259fb539aa76717294627016`.
- CI cài dependency, build bằng colcon, chạy kiểm thử, doctor và demo hiệu chuẩn với phép biến đổi biết trước. Tất cả bước đạt.
- Build lại trong `/home/phong/FAST-Calib-ROS2-Jazzy` đạt; colcon báo 0 errors, 0 failures. Demo đạt ngưỡng 0,2 độ và 10 mm, RMSE tâm 0,583 mm.
- Cảnh 11 chạy lại trên bản mới cho cùng ma trận ngoại chuẩn. Đã nhận 4 tâm tại `/aligned_lidar_centers` và bản tin `/colored_cloud` có frame `map` sau khi tính xong. Launch giữ publisher khi bật chế độ hiển thị.
- Gói dữ liệu rosbag2 riêng chỉ giữ `/livox/lidar`, `/left_camera/image/compressed`, `/livox/imu`; đã đối chiếu số bản tin và SHA256 payload trước/sau lọc, đọc lại và phát bằng ROS 2 Jazzy thành công. Chi tiết ở `scene11/rosbag2_sensor_manifest.json`. Bag lớn không nằm trong Git.
- PDF/Word phiên bản 0.3.0 gồm 12 trang, đã render và kiểm tra bố cục. ZIP mã nguồn đã kiểm tra CRC.

Cảnh 11 chưa khớp tham chiếu về tịnh tiến: 8,71 cm; chênh góc 0,298 độ; RMSE khớp tâm 1,484 mm. RMSE nhỏ chưa đủ để kết luận độ chính xác tuyệt đối. Báo cáo gốc trong `scene11/` giữ thông tin đầy đủ của bộ dữ liệu trước khi lọc topic phụ.

Chưa kiểm chứng phần cứng ARM64 hoặc cảm biến mới khác. Driver thu dữ liệu phải đúng model và ROS 2 Jazzy. Mỗi máy mới cần build lại, mỗi bộ thiết bị cần nội chuẩn camera và số đo bảng riêng.
