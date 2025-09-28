# Bước 1: Chọn một image nền (base image)
# Bắt đầu với một image có sẵn Python 3.9, loại slim cho gọn nhẹ.
FROM python:3.9-slim

# Bước 2: Thiết lập thư mục làm việc bên trong container
# Mọi lệnh sau này sẽ được thực hiện trong thư mục /app
WORKDIR /app

# Bước 3: Sao chép file requirements và cài đặt thư viện
# Tách bước này ra để tận dụng cơ chế cache của Docker, giúp build nhanh hơn
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Bước 4: Sao chép toàn bộ code và dữ liệu của ứng dụng vào container
# Dấu "." đầu tiên là thư mục hiện tại trên máy bạn
# Dấu "." thứ hai là thư mục làm việc trong container (/app)
COPY . .

# Bước 5: "Mở" cổng mà Streamlit sẽ chạy
# Streamlit mặc định chạy ở cổng 8501
EXPOSE 8501

# Bước 6: Thiết lập lệnh sẽ được chạy khi container khởi động
# Lệnh này sẽ khởi chạy trang web Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]