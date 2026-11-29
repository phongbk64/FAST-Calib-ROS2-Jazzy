# Hướng dẫn hiệu chuẩn LiDAR và camera với ROS 2 Jazzy

Bản bàn giao 1.0 • Ngày 29 tháng 11 năm 2026

Tài liệu hướng dẫn cài chương trình, tự chuẩn bị dữ liệu của thiết bị, điền YAML và chạy file launch để lấy Rcl và Pcl. Dữ liệu và thông số camera do người vận hành cung cấp. Chương trình không kèm dữ liệu mẫu hoặc kết quả thử nghiệm.

## 1 Cài chương trình trên máy mới

Dùng Ubuntu 24.04 LTS 64 bit và ROS 2 Jazzy. Bản amd64 đã được chạy trên máy hiện tại; ARM64 cần build và kiểm tra trên phần cứng đích. Chuẩn bị tài khoản có sudo, Internet và khoảng 20 GB trống để cài dependency và lưu dữ liệu. Máy từ 8 GB RAM thuận tiện hơn; script build mặc định dùng một compiler để hạn chế RAM.

Mở Terminal bằng Ctrl Alt T. Sao chép lệnh, không gõ thêm dấu nhắc $. Dấu ~ là thư mục cá nhân. Khi sudo hỏi mật khẩu, gõ mật khẩu Ubuntu rồi Enter; màn hình không hiện ký tự là bình thường.

```bash
sudo apt update
sudo apt install -y git
cd ~
git clone https://github.com/phongbk64/FAST-Calib-ROS2-Jazzy.git
cd ~/FAST-Calib-ROS2-Jazzy
bash scripts/install_ubuntu24.sh
bash scripts/build.sh
```

Script cài ROS 2 Jazzy, RViz2, colcon, PCL, OpenCV và các gói Python cần thiết. Nếu máy đã cài một số gói, apt dùng lại chúng. Không chạy build bằng sudo. Chỉ tiếp tục khi cuối lệnh build báo Build passed. Build lần đầu có thể mất nhiều phút.

Mọi lệnh trong tài liệu được chạy ở thư mục ~/FAST-Calib-ROS2-Jazzy. Trong mỗi Terminal mới, khi dùng ros2, chạy:

```bash
cd ~/FAST-Calib-ROS2-Jazzy
source /opt/ros/jazzy/setup.bash
source install/setup.bash
```

Nguồn gồm config, launch, src, include, msg, scripts, rviz_cfg, docs, calib_data và output. Thư mục build, install, log được tạo khi build; không đưa chúng lên Git và không chép install từ máy khác. Máy mới phải build riêng.

## 2 Chuẩn bị rosbag2 và đặt đúng thư mục

Một lần ghi khi bảng đứng yên gọi là một cảnh. Quy ước cảnh đầu là scene01; tên này chỉ giúp quản lý dữ liệu, không bị cố định trong mã C++. Đặt dữ liệu như sau:

```text
FAST-Calib-ROS2-Jazzy/
  calib_data/
    scene01/
      bag/
        metadata.yaml
        ten_file_goc_0.db3
      image.png
```

bag là cả thư mục ghi rosbag2. Nếu dùng MCAP, bên trong là file .mcap. Nếu bản ghi chia thành nhiều file, phải giữ tất cả. Không đổi tên từng file .db3/.mcap vì metadata.yaml tham chiếu tên gốc. Bạn được đổi tên thư mục ngoài thành bag. Không đổi đuôi file để chuyển định dạng.

Nếu đã có bag tải về, giải nén nếu cần rồi tìm đúng thư mục chứa metadata.yaml. Ví dụ sao chép, thay /duong/dan/thu_muc_bag_goc bằng đường dẫn thật; thư mục bag đích chưa được tồn tại:

```bash
mkdir -p calib_data/scene01
cp -a /duong/dan/thu_muc_bag_goc calib_data/scene01/bag
ros2 bag info calib_data/scene01/bag
```

Kiểm tra bag có topic LiDAR với số bản tin lớn hơn 0. Ghi lại đúng tên topic; ví dụ /livox/lidar. Hỗ trợ PointCloud2 với x/y/z FLOAT32 và ring UINT16 nếu là LiDAR cơ khí, hoặc Livox ROS 2 CustomMsg. Topic ảnh có thể là Image hoặc CompressedImage. Nếu bag không chứa ảnh, bạn phải có ảnh riêng chụp cùng bảng, cùng tư thế cảm biến và bảng với bag.

Nếu chỉ nhận một file độc lập .db3 hoặc .mcap, có thể đặt ngay trong scene01 và đặt bag_path đến file đó. Chỉ dùng cách này khi đó là bản ghi độc lập đầy đủ; bản ghi bị chia nhỏ cần cả thư mục gốc. Hướng dẫn tiếp theo dùng cấu trúc thư mục bag ở trên.

## 3 Bảng hiệu chuẩn và cách thu một cảnh

Bảng phải phẳng, cứng, có bốn marker ArUco DICT_6X6_250 và bốn lỗ tròn xuyên thật. Nhìn từ mặt có marker: ID 1 trên trái, ID 2 trên phải, ID 3 dưới trái, ID 4 dưới phải. Hình tròn in lên giấy không thay được lỗ xuyên cho LiDAR.

Mẫu in nằm trong docs/target. In marker_1.svg đến marker_4.svg ở 100 phần trăm / Actual size, tắt Fit to page, đo lại cạnh vùng đen. Với mẫu này cạnh đen là 160 mm. board_layout.svg là sơ đồ bố trí 1300 × 900 mm; in toàn bảng cần máy khổ lớn hoặc dùng sơ đồ để bố trí từng marker. Các vòng đỏ là vị trí khoét lỗ, không phải phần để in thay lỗ.

| Thông số YAML | Đo trên bảng thật | Mẫu in |
| --- | --- | --- |
| marker_size | Cạnh vùng đen marker, không tính viền trắng | 0.16 m |
| delta_width_qr_center | Nửa khoảng cách ngang giữa hai tâm marker | 0.55 m |
| delta_height_qr_center | Nửa khoảng cách dọc giữa hai tâm marker | 0.35 m |
| delta_width_circles | Toàn khoảng cách ngang giữa hai tâm lỗ | 0.50 m |
| delta_height_circles | Toàn khoảng cách dọc giữa hai tâm lỗ | 0.40 m |
| circle_radius | Bán kính lỗ, bằng nửa đường kính | 0.12 m |

Đổi mm sang m bằng chia 1000. Giá trị trong YAML chỉ đúng nếu bảng thực tế có đúng kích thước đó. Không dùng thông số mẫu cho bảng khác.

Cố định camera với LiDAR; giữ nguyên cách lắp trong toàn bộ quá trình. Đặt bảng trong vùng nhìn chung, không bị che, nhìn rõ bốn marker và đủ điểm LiDAR trên cả bốn lỗ. Nền phía sau lỗ cần đủ xa để tách lỗ. Trong mỗi bag, cả bảng và cụm cảm biến đứng yên; một bag không được chứa nhiều tư thế bảng. Chọn khoảng ghi ngắn khoảng 5 đến 10 giây khi đã đứng yên và kiểm tra chất lượng điểm thực tế.

Nếu tự ghi: cài và chạy driver ROS 2 Jazzy đúng model theo nhà sản xuất. Không có một lệnh driver dùng chung cho mọi thiết bị. Sau khi driver đã phát dữ liệu, thay hai topic dưới đây bằng tên thật, ghi và nhấn Ctrl+C để kết thúc sạch:

```bash
ros2 topic list -t
ros2 bag record -s sqlite3 -o calib_data/scene01/bag \
  /livox/lidar /camera/image_raw
```

Nếu camera chỉ có ảnh nén, dùng topic nén thay /camera/image_raw. Lệnh record yêu cầu thư mục bag chưa tồn tại. Nếu đã có bag, bỏ bước record.

## 4 Chuẩn bị nội chuẩn đúng camera

Ngoại chuẩn cần nội chuẩn camera trước. File bag LiDAR một mình không đủ để suy ra nội chuẩn. Cần fx, fy, cx, cy và k1, k2, p1, p2, k3 cho đúng camera, ống kính, focus và độ phân giải của image.png. Dùng mô hình pinhole plumb_bob. Fisheye/equidistant không dùng trực tiếp với cấu hình này.

Nếu đã có YAML nội chuẩn hoặc CameraInfo hợp lệ từ nhà sản xuất/driver, dùng thông số đó. Không lấy Rcl/Pcl có sẵn làm nội chuẩn. Với camera đang chạy có CameraInfo:

```bash
ros2 topic echo /camera/camera_info --once
```

Thay topic cho đúng thiết bị. CameraInfo phải có nội chuẩn đã hiệu chuẩn, không phải ma trận K toàn số 0. Cách chép vào YAML của FAST-Calib:

| Nguồn nội chuẩn | Trường điền trong YAML |
| --- | --- |
| width, height hoặc image_width, image_height | image_width, image_height |
| K[0], K[4], K[2], K[5] | fx, fy, cx, cy |
| D[0], D[1], D[2], D[3], D[4] | k1, k2, p1, p2, k3 |
| camera_matrix.data, distortion_coefficients.data | Cùng thứ tự K và D ở trên |

Chỉ điền k3 bằng 0 nếu mô hình nội chuẩn thật có bốn hệ số. Không tự đặt tất cả hệ số méo bằng 0 để bỏ qua bước nội chuẩn. Ảnh bị crop, resize hoặc đổi focus cần nội chuẩn tương ứng; không đổi riêng image_width/image_height để vượt kiểm tra.

Nếu chưa có nội chuẩn, dùng bảng caro riêng. Ví dụ bảng có 8 × 6 góc giao bên trong, cạnh ô thực đo 0.025 m; camera đang phát ảnh raw. Cài công cụ rồi chạy, thay topic và kích thước theo bảng thật:

```bash
sudo apt install -y ros-jazzy-camera-calibration
ros2 run camera_calibration cameracalibrator \
  --size 8x6 --square 0.025 --no-service-check \
  --ros-args -r image:=/camera/image_raw
```

Di chuyển bảng caro qua các vùng ảnh và nhiều góc nghiêng, giữ yên từng tư thế; khi đủ dữ liệu chọn CALIBRATE. Ghi lại K và D từ kết quả, chọn SAVE để lưu bộ kết quả theo đường dẫn công cụ báo. Bảng caro dùng cho nội chuẩn; bảng bốn marker và bốn lỗ ở mục 3 dùng cho ngoại chuẩn.

Tham khảo công cụ nội chuẩn chính thức: https://github.com/ros-perception/image_pipeline/blob/jazzy/camera_calibration/doc/tutorial_mono.rst .

## 5 Chuẩn bị ảnh cùng cảnh với bag

Nếu đã có ảnh đúng cảnh, đặt tên image.png và lưu vào calib_data/scene01. Đổi tên phải giữ đúng định dạng ảnh; không đổi đuôi ảnh JPEG thành PNG. Có thể giữ đuôi .jpg và sửa image_path trong YAML cho đúng.

Nếu bag chứa camera, xem topic trước rồi trích một ảnh bằng script đi kèm:

```bash
source /opt/ros/jazzy/setup.bash
ros2 bag info calib_data/scene01/bag
python3 scripts/extract_image.py calib_data/scene01/bag \
  --topic /camera/image_raw \
  --output calib_data/scene01/image.png --index 0
```

Thay /camera/image_raw bằng tên topic ảnh trong bag. Ví dụ nếu có /left_camera/image/compressed thì lệnh là:

```bash
python3 scripts/extract_image.py calib_data/scene01/bag \
  --topic /left_camera/image/compressed \
  --output calib_data/scene01/image.png --index 0
```

Chỉ chạy một trong hai lệnh theo topic thực tế. Script hỗ trợ ảnh nén và ảnh raw mono8/rgb8/bgr8/rgba8/bgra8; ghi ra PNG và in độ phân giải cùng thời điểm trong bag. index 0 là ảnh đầu tiên; index 20 là ảnh thứ 21. Chọn ảnh khi bảng đã đứng yên và không nhòe. Script từ chối ghi đè ảnh đã có; nếu muốn thử khung khác, dùng tên image_20.png rồi sửa image_path.

Mở ảnh trong trình xem ảnh và kiểm tra bốn marker, bốn lỗ, không lóa hoặc bị che. Ưu tiên thấy đủ bốn marker; chương trình cho phép tối thiểu ba marker thuộc ID 1,2,3,4. Độ phân giải ảnh phải trùng nội chuẩn.

Ảnh và point cloud phải cùng cảnh. Không ghép ảnh scene01 với bag scene02; không dùng ảnh tải từ một bộ cảm biến khác. Nếu bảng chuyển động trong bag, cần thu lại một cảnh đứng yên thay vì chọn một ảnh bất kỳ để ghép với toàn bag.

## 6 Tạo YAML và điền thông số

Chỉ sửa YAML; không sửa tên file trong C++. Tạo bản cấu hình cá nhân từ mẫu:

```bash
mkdir -p config/local
cp config/qr_params.yaml config/local/scene01.yaml
nano config/local/scene01.yaml
```

Trong nano, sửa giá trị rồi Ctrl+O, Enter để lưu và Ctrl+X để thoát. Giữ nguyên /**: và ros__parameters: cùng mức thụt dòng bằng dấu cách. Không dùng Tab. Các số thập phân dùng dấu chấm, ví dụ 0.16, không dùng dấu phẩy.

Điền image_width/image_height, fx/fy/cx/cy và năm hệ số méo theo mục 4. Giá trị camera bằng 0 trong mẫu là chỗ trống; file launch sẽ dừng và yêu cầu điền. Giữ distortion_model: plumb_bob nếu đúng mô hình. Đo lại sáu kích thước bảng theo mục 3. Đặt vùng lọc theo mục 7 và tên topic LiDAR đúng bag.

Phần đường dẫn cho scene01:

```yaml
    bag_path: calib_data/scene01/bag
    image_path: calib_data/scene01/image.png
    lidar_topic: /livox/lidar
    output_path: output/scene01
```

Tên thư mục scene01 và tên YAML không bắt buộc. Để quản lý theo thiết bị, có thể dùng calib_data/deviceA/scene01/bag và output/deviceA/scene01; sửa ba đường dẫn cho khớp. Luôn chạy lệnh từ thư mục gốc dự án vì các đường dẫn tương đối được tính từ đó. Đường dẫn tuyệt đối cũng được hỗ trợ; tên có dấu cách cần đặt trong dấu nháy.

| Khi thay đổi | Cần sửa |
| --- | --- |
| Đổi tên thư mục bag hoặc tên file dữ liệu | bag_path |
| Đổi tên hoặc chọn ảnh khác | image_path |
| Topic LiDAR khác | lidar_topic |
| Chạy cảnh mới hoặc chạy lại một cảnh | bag_path, image_path và output_path phù hợp |
| Đổi camera, độ phân giải, lens/focus | Nội chuẩn và image_width/image_height |
| Đổi bảng hoặc vị trí bảng | Kích thước bảng hoặc sáu giới hạn lọc |
| Đổi tên file YAML | params_file trong lệnh launch |

Sửa YAML, đổi đường dẫn, đổi tên YAML hoặc thêm bag không cần build lại. Chỉ build lại khi sửa mã nguồn hoặc khi cài trên máy mới. config/local được bỏ qua bởi Git để cấu hình thiết bị của bạn không bị đưa lên repository.

## 7 Chọn vùng lọc và kiểm tra point cloud

Sáu giá trị x_min, x_max, y_min, y_max, z_min, z_max là hộp giới hạn theo hệ tọa độ LiDAR, đơn vị mét. Cần bao quanh bảng và tránh sàn, tường hoặc vật khác cùng mặt phẳng. Không hiểu x là khoảng cách phía trước nếu driver thiết bị của bạn dùng trục khác.

Ví dụ bảng ở trước LiDAR khoảng 2.5 m, vùng cần giữ từ 1.5 đến 3.5 m theo X, từ −1.5 đến 1.5 m theo Y, từ −1.0 đến 1.5 m theo Z:

```yaml
    x_min: 1.5
    x_max: 3.5
    y_min: -1.5
    y_max: 1.5
    z_min: -1.0
    z_max: 1.5
```

Đây là ví dụ, không phải vùng lọc dùng chung. Mỗi giá trị min phải nhỏ hơn max. Xem đám mây điểm trước khi chọn hộp nếu chưa biết bảng nằm ở đâu.

Để xem dữ liệu gốc trong bag, mở hai Terminal đã source ROS. Terminal thứ nhất:

```bash
ros2 bag play calib_data/scene01/bag --topics /livox/lidar --loop
```

Terminal thứ hai:

```bash
rviz2 -d rviz_cfg/rosbag_lidar.rviz
```

Thay topic bằng topic thật. Cấu hình này mặc định /livox/lidar và Fixed Frame livox_frame; không phải mọi thiết bị đều dùng các tên đó. Xem frame thực tế khi bag đang phát:

```bash
ros2 topic echo /livox/lidar sensor_msgs/msg/PointCloud2 \
  --once --field header --qos-reliability best_effort
```

Trong RViz sửa Global Options → Fixed Frame theo header.frame_id; sửa Topic của display LiDAR theo topic thật; Reliability chọn Best Effort. Dùng công cụ Select và bảng Selection để xem tọa độ điểm trên bảng, rồi đặt hộp lọc có khoảng dư. Nếu driver chỉ phát Livox CustomMsg, RViz cần topic PointCloud2 của driver để xem trực tiếp; node calib vẫn đọc CustomMsg ngoại tuyến được.

Dừng bag bằng Ctrl+C khi xem xong. Bước phát bag chỉ để kiểm tra dữ liệu; chương trình calib ở mục 8 đọc bag trực tiếp, không cần phát lại.

## 8 Chạy hiệu chuẩn bằng file launch

Sau khi đã có bag, ảnh và YAML của scene01, chạy từ thư mục gốc dự án:

```bash
cd ~/FAST-Calib-ROS2-Jazzy
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 launch fast_calib calib.launch.py \
  params_file:="$PWD/config/local/scene01.yaml" rviz:=true
```

File launch đọc YAML được chỉ định, kiểm tra nội chuẩn, độ phân giải ảnh, marker, bag và thư mục kết quả. Nếu có lỗi, đọc thông báo đầu tiên và sửa đúng trường được nêu. Chương trình không tự đoán nội chuẩn hay tự thay đường dẫn theo tên bag.

Sau khi kiểm tra, node đọc toàn bộ topic LiDAR trong bag, tìm bốn tâm từ ảnh và LiDAR, tính ngoại chuẩn rồi lưu kết quả. Terminal in Loaded ... points, RMSE và ma trận T_cam_lidar. Thời gian phụ thuộc dung lượng bag và cấu hình máy; lưu point cloud có thể lâu hơn bước tính ngoại chuẩn. Chờ đến khi có file kết quả và dữ liệu hiển thị trong RViz.

Với rviz:=true, node tiếp tục phát point cloud sau khi tính xong. RViz dùng Fixed Frame map; colored_cloud là đám mây đã tô màu, qr_cloud là tâm từ ảnh và aligned_lidar_centers là tâm LiDAR sau biến đổi. Kiểm tra hình học và ảnh kết quả; nhìn thấy point cloud chưa đủ để xác nhận ngoại chuẩn chính xác. Nhấn Ctrl+C trong Terminal launch để dừng khi xem xong.

Nếu không cần cửa sổ RViz và muốn chương trình tự thoát sau khi lưu:

```bash
ros2 launch fast_calib calib.launch.py \
  params_file:="$PWD/config/local/scene01.yaml" rviz:=false
```

Chỉ chọn một trong hai cách cho cùng một lần chạy. Nếu muốn chạy tiếp sau một lần đã thành công, phải chọn output_path mới như mục 9.

Nếu đổi tên YAML thành config/local/deviceA.yaml, chỉ thay tham số launch:

```bash
ros2 launch fast_calib calib.launch.py \
  params_file:="$PWD/config/local/deviceA.yaml" rviz:=true
```

Không đổi tên file launch, package fast_calib hoặc file C++ để đổi thiết bị.

## 9 Đọc kết quả và chạy lần tiếp theo

Với output_path: output/scene01, đọc thông số bằng:

```bash
cat output/scene01/single_calib_result.txt
cat output/scene01/calibration_metrics.yaml
```

single_calib_result.txt chứa nội chuẩn đã dùng, Rcl và Pcl. Ma trận Rcl có 9 phần tử theo thứ tự từng hàng; Pcl có 3 phần tử, đơn vị mét. Chúng biểu diễn p_camera = Rcl × p_lidar + Pcl, tức là biến đổi từ LiDAR sang hệ tọa độ quang học camera. Không tự dùng Rcl chuyển vị hoặc đổi dấu Pcl nếu phần mềm nhận kết quả yêu cầu chiều biến đổi này.

| File trong thư mục output | Ý nghĩa |
| --- | --- |
| single_calib_result.txt | Ngoại chuẩn Rcl và Pcl của một cảnh |
| calibration_metrics.yaml | RMSE khớp tâm, số điểm và số tâm |
| qr_detect.png | Ảnh kiểm tra phát hiện marker |
| colored_cloud.pcd | Đám mây điểm được tô màu |
| circle_center_record.txt | Bốn cặp tâm dùng ghép nhiều cảnh |

Mở qr_detect.png để xem marker có đúng không. Kiểm tra point cloud tô màu có bám hình học vật thể; thu nhiều cảnh độc lập để đánh giá độ lặp lại. RMSE nhỏ chỉ cho biết các tâm được khớp tốt, không bảo đảm nội chuẩn, số đo bảng hay ngoại chuẩn đúng tuyệt đối.

File launch từ chối thư mục kết quả đã có dữ liệu. Nếu chạy lại scene01, sửa output_path thành output/scene01_run02 rồi chạy lại. Không cần đổi tên bag nếu dữ liệu đầu vào vẫn như cũ. Giữ kết quả cũ để đối chiếu; không trộn file của hai lần chạy.

Nếu dùng cảnh mới scene02: tạo calib_data/scene02/bag và ảnh scene02/image.png, sao chép YAML rồi sửa bag_path, image_path và output_path; cập nhật vùng lọc vì bảng đã đổi vị trí. Giữ nội chuẩn nếu camera, focus và độ phân giải không đổi.

```bash
cp config/local/scene01.yaml config/local/scene02.yaml
nano config/local/scene02.yaml
```

Chạy launch với params_file trỏ scene02.yaml. Khi đổi camera hoặc thay cách lắp LiDAR-camera, tạo bộ dữ liệu/cấu hình mới; không dùng ngoại chuẩn của bộ cũ cho bộ mới.

## 10 Ghép ba cảnh nếu cần kết quả nhiều tư thế

Để ghép nhiều cảnh, giữ camera và LiDAR cố định với nhau, thu ba tư thế bảng khác nhau: chính diện, nghiêng trái và nghiêng phải. Mỗi cảnh phải đứng yên trong bag riêng. Chạy launch một cảnh như mục 8 cho scene01, scene02, scene03, với thư mục kết quả riêng output/scene01, output/scene02, output/scene03.

Không chia một bag đứng yên thành ba file rồi xem như ba tư thế độc lập. Không lấy ba lần chạy lại cùng một cảnh làm ba cảnh. Chỉ ghép khi cả ba lần đều tìm được bốn tâm hợp lệ và ảnh marker đã được kiểm tra.

Tạo thư mục ghép mới, gom đúng ba file tâm theo lệnh dưới đây. Nếu đã có output/multi01 từ lần trước, chọn tên mới như multi02 cho toàn bộ lệnh:

```bash
mkdir -p output/multi01
cat output/scene01/circle_center_record.txt \
    output/scene02/circle_center_record.txt \
    output/scene03/circle_center_record.txt \
  > output/multi01/circle_center_record.txt
ros2 launch fast_calib multi_calib.launch.py \
  output_path:="$PWD/output/multi01"
cat output/multi01/multi_calib_result.txt
```

Launch ghép chỉ cần output_path chứa file tâm; không đọc lại bag hoặc ảnh, không cần một YAML nội chuẩn thứ hai và không mở RViz. Bộ giải dùng ba block cuối trong file tâm; lệnh gom ở trên tạo đúng ba block từ ba cảnh mới.

Kết quả multi_calib_result.txt cũng là Rcl và Pcl từ LiDAR sang camera. So sánh với kết quả từng cảnh và, nếu có, ngoại chuẩn tham chiếu của đúng bộ thiết bị/cùng quy ước trục. Ngưỡng góc và tịnh tiến phải theo yêu cầu ứng dụng; không có một ngưỡng chung bảo đảm cho mọi thiết bị.

Khi bàn giao cho người tiếp theo, gửi đường dẫn repository, tài liệu này, model và lệnh driver, nội chuẩn gốc, số đo bảng, các bag/ảnh, YAML từng cảnh và các thư mục kết quả. Ghi ngày, độ phân giải, lens/focus và cách lắp. calib_data, output, config/local không nằm trong Git; sao lưu chúng riêng nếu cần lưu hồ sơ thực tế.

## 11 Sửa lỗi thường gặp và giữ dự án sạch

| Hiện tượng | Cách xử lý |
| --- | --- |
| ros2 command not found | Source /opt/ros/jazzy/setup.bash trong Terminal hiện tại. |
| Package fast_calib not found | Build rồi source install/setup.bash từ đúng dự án. |
| fx/fy chưa hợp lệ | Điền nội chuẩn thật trong YAML được truyền qua params_file. |
| Độ phân giải không khớp | Dùng ảnh và nội chuẩn đúng độ phân giải; không chỉ sửa width/height. |
| Không có marker hợp lệ | Kiểm tra DICT_6X6_250, ID 1 đến 4, ảnh rõ và bảng không bị che. |
| Không thấy bag hoặc metadata.yaml | Chép cả thư mục rosbag2; kiểm tra bag_path, không chép thiếu file. |
| Missing or unsupported LiDAR topic | Chạy ros2 bag info, điền lidar_topic đúng tên và kiểu dữ liệu hỗ trợ. |
| Không tìm thấy mặt phẳng/lỗ | Kiểm tra hộp lọc, đủ điểm LiDAR, lỗ xuyên thật và nền phía sau. |
| Output already contains data | Đổi output_path sang thư mục mới cho lần chạy mới. |
| RViz trống | Chờ tính và lưu xong; khi calib dùng map, khi xem bag dùng frame của LiDAR. |
| Compiler bị Killed | Thiếu RAM; đóng ứng dụng khác và build một luồng mặc định. |
| Ảnh không giải mã được | Chọn topic Image/CompressedImage đúng; với raw dùng encoding hỗ trợ. |

Nếu chỉ đổi dữ liệu hoặc YAML, không cần build lại. Nếu sửa mã, chạy lại bash scripts/build.sh và source install/setup.bash. Để cập nhật chương trình, sao lưu cấu hình cá nhân và dữ liệu riêng, chạy git pull --ff-only rồi build lại. Không sửa trực tiếp file nằm trong install.

Mã nguồn không kèm tests, demo, reports hoặc dữ liệu mẫu. build và log là thư mục sinh ra khi build; có thể xóa sau khi đã dừng chương trình, nhưng lần build sau sẽ chạy lại từ đầu. install cần để chạy chương trình trên máy hiện tại. Không đưa build/install/log, bag hoặc kết quả lên Git.

Nguồn thuật toán: https://github.com/hku-mars/FAST-Calib . Giữ giấy phép GPLv2 và thông tin tác giả trong LICENSE. Hướng dẫn ROS 2 Jazzy chính thức: https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html .
