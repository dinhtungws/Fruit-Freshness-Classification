# Demo Phân loại độ tươi của trái cây

Hỗ trợ phân loại chất lượng sau thu hoạch

## Yêu cầu
- Windows, Python 3.12 (hoặc 3.10–3.12), chạy CPU
- File trọng số `best.pt` đặt cùng thư mục với `app.py`

## Cấu trúc thư mục
```text
Demo-fruit/
├── app.py                  # Điểm vào: ghép trang web, giao diện 3 tab và khởi chạy Gradio
├── app_backup.py           # Bản sao dự phòng của giao diện ban đầu
├── start_cloudflare.ps1    # Script bật app + mở link công khai qua Cloudflare Tunnel
├── config.py               # Hằng số: đường dẫn, tên lớp, màu sắc, ngưỡng mặc định
├── detector.py             # Nạp best.pt một lần và thực hiện suy luận
├── drawing.py              # Vẽ khung nhận diện và nhãn tiếng Việt bằng Pillow
├── stats.py                # Tính thống kê, xuất CSV (utf-8-sig), tạo biểu đồ Tươi/Hỏng
├── chatbot.py              # Trợ lý AI hỏi đáp, tư vấn bảo quản và khảo sát thị trường
├── ui/
│   ├── __init__.py
│   ├── theme.py            # Theme tông xanh lá, đọc CSS và nạp ảnh tĩnh assets/
│   ├── tab_single.py       # Tab "Một ảnh"
│   ├── tab_batch.py        # Tab "Hàng loạt"
│   ├── tab_about.py        # Tab "Giới thiệu"
│   └── tab_chatbot.py      # Tab "Trợ lý & Khảo sát"
├── assets/
│   ├── style.css           # CSS tùy biến giao diện web
│   └── *.jpg               # Ảnh minh họa cho Hero Banner và phần giới thiệu
├── requirements.txt
└── README.md
```

## Cài đặt lần đầu (nếu chưa có `venv`)
```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Chạy ứng dụng cục bộ (Local)
```powershell
.\venv\Scripts\python.exe app.py
```
Sau khi chạy, mở trình duyệt tại: **http://127.0.0.1:7860**

## Đưa lên mạng công khai bằng Cloudflare Tunnel (miễn phí)
Chạy lệnh sau trong Terminal của VS Code:
```powershell
.\start_cloudflare.ps1
```
Chờ vài giây, sao chép đường dẫn **`https://....trycloudflare.com`** hiện trên Terminal để mở từ bất kỳ máy tính hay điện thoại nào. (Bấm `Ctrl + C` để dừng.)
