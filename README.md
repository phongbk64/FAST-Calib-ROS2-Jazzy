# FAST-Calib ROS 2 Jazzy

Hiệu chuẩn ngoại chuẩn LiDAR → camera trên Ubuntu 24.04 và ROS 2 Jazzy. Chạy bằng file launch; dữ liệu đầu vào là rosbag2, ảnh của cùng cảnh, nội chuẩn camera và số đo bảng.

**Hướng dẫn đầy đủ:** [Tiếng Việt](docs/HUONG_DAN_VI.md) · [PDF](docs/Huong_dan_FAST_Calib_ROS2_Jazzy.pdf) · [Word](docs/Huong_dan_FAST_Calib_ROS2_Jazzy.docx).

## Cài đặt

```bash
git clone https://github.com/phongbk64/FAST-Calib-ROS2-Jazzy.git
cd FAST-Calib-ROS2-Jazzy
bash scripts/install_ubuntu24.sh
bash scripts/build.sh
```

## Chuẩn bị dữ liệu

Tự cung cấp dữ liệu của thiết bị. Giữ toàn bộ thư mục rosbag2, gồm `metadata.yaml` và các file `.db3` hoặc `.mcap`; không đổi tên riêng các file bên trong.

```text
calib_data/
└── scene01/
    ├── bag/
    │   ├── metadata.yaml
    │   └── ten_file_goc_0.db3
    └── image.png
```

`image.png` phải chụp cùng bảng, cùng tư thế với bag. Nếu bag chứa ảnh:

```bash
source /opt/ros/jazzy/setup.bash
ros2 bag info calib_data/scene01/bag
python3 scripts/extract_image.py calib_data/scene01/bag \
  --topic /camera/image_raw --output calib_data/scene01/image.png
```

Thay `/camera/image_raw` bằng topic ảnh thật trong bag. Hỗ trợ `Image` và `CompressedImage`.

## Điền YAML và chạy launch

```bash
mkdir -p config/local
cp config/qr_params.yaml config/local/scene01.yaml
nano config/local/scene01.yaml
```

Điền nội chuẩn đúng camera/độ phân giải; đo lại kích thước bảng; sửa vùng lọc và `lidar_topic`. Các giá trị camera bằng 0 là chỗ trống cần điền, không phải thông số dùng được. Mẫu đặt:

```yaml
bag_path: calib_data/scene01/bag
image_path: calib_data/scene01/image.png
output_path: output/scene01
```

Chạy từ thư mục gốc dự án:

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 launch fast_calib calib.launch.py \
  params_file:="$PWD/config/local/scene01.yaml" rviz:=true
```

Chương trình tự đọc bag, tính ngoại chuẩn, lưu kết quả rồi phát point cloud cho RViz2. Không cần chạy `ros2 bag play` khi calib. Thêm `rviz:=false` nếu chỉ cần tính và lưu file.

```bash
cat output/scene01/single_calib_result.txt
```

`Rcl` và `Pcl` thỏa `p_camera = Rcl × p_lidar + Pcl`; `Pcl` tính bằng mét. Mỗi lần chạy dùng một `output_path` mới. Đổi tên YAML chỉ cần đổi `params_file`; không sửa C++ và không build lại.

## Cấu trúc bản nguồn

```text
config/       YAML mẫu, cấu hình cá nhân trong config/local/
launch/       launch một cảnh và ghép nhiều cảnh
src/ include/ mã tính toán
msg/          định nghĩa ROS 2 dùng đọc Livox CDR
scripts/      cài đặt, build, trích ảnh
rviz_cfg/     cấu hình RViz2
calib_data/   dữ liệu người dùng, không đưa lên Git
output/       kết quả người dùng, không đưa lên Git
docs/         hướng dẫn và mẫu in bảng trong docs/target/
```

Nguồn không kèm bag, kết quả chạy thử, demo hoặc thư mục test. `build/`, `install/`, `log/` sinh ra khi build và không nằm trong Git. Driver thu dữ liệu phải đúng model thiết bị và hỗ trợ ROS 2 Jazzy; máy đọc bag ngoại tuyến không cần kết nối cảm biến. ARM64 cần build và kiểm tra trên thiết bị đích.

Dựa trên [hku-mars/FAST-Calib](https://github.com/hku-mars/FAST-Calib), tác giả Chunran Zheng và cộng sự. Giữ giấy phép GPLv2 trong [LICENSE](LICENSE). Quy trình thuật toán gốc được giữ trong các nguồn C++.
