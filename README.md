# 🌿 FruitDiseaseAI

## Hệ thống phân loại và phát hiện bệnh trên lá cây nông nghiệp

![Python](https://img.shields.io/badge/Python-3776AB)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B)
![Accuracy](https://img.shields.io/badge/Test_Accuracy-96.23%25-green)

## 1. Giới thiệu

FruitDiseaseAI là hệ thống ứng dụng học sâu trong nhận diện 
và phân loại bệnh trên lá cây nông nghiệp. Hệ thống kết hợp 
MobileNetV2, EfficientNetV2-S và Ensemble Learning, đồng thời 
sử dụng Grad-CAM để giải thích kết quả dự đoán.

## 2. Chức năng chính

- Nhận diện bệnh từ hình ảnh lá cây.
- Tải ảnh từ thiết bị, Camera hoặc ảnh mẫu.
- Nhận diện tự động hoặc lựa chọn trước loại cây.
- Hiển thị Top 3 kết quả dự đoán.
- Trực quan hóa vùng ảnh bằng Grad-CAM.
- Tra cứu triệu chứng, nguyên nhân và hướng xử lý.
- Thư viện 5 loại cây với 30 lớp phân loại.
- Lưu lịch sử nhận diện bằng SQLite.
- Xuất báo cáo PDF, JSON và CSV.
- Dashboard đánh giá hiệu năng mô hình.
- Giao diện Botanical Minimal.

## 3. Công nghệ sử dụng

| Công nghệ | Vai trò |
|---|---|
| Python | Ngôn ngữ lập trình |
| PyTorch | Xây dựng và huấn luyện mô hình |
| MobileNetV2 | Mô hình phân loại cơ sở |
| EfficientNetV2-S | Mô hình phân loại |
| Transfer Learning | Học chuyển giao |
| Fine-tuning | Tinh chỉnh mô hình |
| Ensemble Learning | Kết hợp dự đoán |
| Grad-CAM | Giải thích kết quả AI |
| Streamlit | Xây dựng giao diện web |
| SQLite | Quản lý lịch sử |
| Matplotlib | Trực quan hóa kết quả |

## 4. Bộ dữ liệu

Tổng số ảnh sau tiền xử lý: 13.791 ảnh.

| Tập dữ liệu | Số lượng | Tỷ lệ dự kiến |
|---|---:|---:|
| Training | 9.663 | 70% |
| Validation | 2.059 | 15% |
| Testing | 2.069 | 15% |
| Tổng cộng | 13.791 | 100% |

### Các loại cây được hỗ trợ

| Loại cây | Số lớp phân loại |
|---|---:|
| Chuối | 3 |
| Xoài | 8 |
| Đu đủ | 8 |
| Ổi | 5 |
| Sầu riêng | 6 |
| Tổng cộng | 30 |

Kích thước ảnh đầu vào: 224 x 224 RGB.

## 5. Kiến trúc hệ thống

```mermaid
graph TD
    A[Ảnh lá cây] --> B[Tiền xử lý]
    B --> C[MobileNetV2 - 20%]
    B --> D[EfficientNetV2-S - 40%]
    B --> E[Fine-tuning - 40%]
    C --> F[Ensemble Learning]
    D --> F
    E --> F
    F --> G[Kết quả phân loại]
    E --> H[Grad-CAM]
    G --> I[Hướng xử lý tham khảo]
    G --> J[Lịch sử và báo cáo]
```

## 6. Kết quả thực nghiệm

Kết quả đánh giá trên tập Test gồm 2.069 ảnh.

| Mô hình | Joint Accuracy | Crop Accuracy | Macro F1 |
|---|---:|---:|---:|
| MobileNetV2 | 93.62% | 99.76% | 92.04% |
| EfficientNetV2-S | 95.07% | 99.71% | 93.39% |
| Fine-tuning | 95.75% | 99.81% | 94.00% |
| Ensemble | **96.23%** | **99.81%** | **94.65%** |

Ensemble Learning đạt kết quả tốt nhất về 
Joint Accuracy và Macro F1 trong các phương pháp đã thử nghiệm.

## 7. Cấu trúc mã nguồn

```text
FruitDiseaseAI/
├── app.py
├── model.py
├── train.py
├── evaluate.py
├── predict.py
├── ensemble_predict.py
├── ensemble_test.py
├── batch_test.py
├── create_test_50.py
├── gradcam.py
├── knowledge_v3.py
├── labels.py
├── prepare_data.py
├── import_datasets.py
├── report_v4.py
├── results/
├── requirements.txt
├── .gitignore
└── README.md
```

## 8. Hướng dẫn cài đặt

### Clone repository

```bash
git clone https://github.com/nguyenkyvi/FruitDiseaseAI.git
cd FruitDiseaseAI
```

### Tạo môi trường Python

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Cài đặt thư viện

```bash
pip install -r requirements.txt
```

### Chuẩn bị mô hình

Sao chép thư mục models và FruitDisease_Test_50
từ bản ZIP đồ án vào thư mục dự án.

Các checkpoint đã huấn luyện không được lưu trực tiếp
trên repository GitHub.

### Khởi động ứng dụng

```bash
python -m streamlit run app.py
```

Truy cập: http://localhost:8501

## 9. Nguồn dữ liệu

- [Banana Dataset](https://data.mendeley.com/datasets/hzttvh774g/1)
- [Mango Dataset](https://data.mendeley.com/datasets/hxsnvwty3r/1)
- [Papaya Dataset](https://data.mendeley.com/datasets/3kwgxg4stb/1)
- [Guava Dataset](https://data.mendeley.com/datasets/fspx44mwfp/1)
- [Durian Dataset](https://data.mendeley.com/datasets/pxzvksbwnj/5)

## 10. Hạn chế và hướng phát triển

- Mở rộng dữ liệu ảnh chụp ngoài thực địa.
- Cải thiện khả năng nhận diện các bệnh có triệu chứng tương tự.
- Giảm hiện tượng overfitting.
- Hiệu chuẩn điểm dự đoán của mô hình.
- Phát triển ứng dụng trên thiết bị di động.

Kết quả 96.23% được ghi nhận trên tập Test hiện có,
không đại diện cho độ chính xác ngoài thực địa.
Grad-CAM giải thích vùng ảnh ảnh hưởng đến dự đoán
của mô hình thành phần, không xác định chính xác ranh giới bệnh.

Hệ thống hỗ trợ sàng lọc và không thay thế 
chuyên gia bảo vệ thực vật.
