# VPBank Transaction Filtering App

Ứng dụng **Transaction Filtering** dùng để giám sát và xử lý các SWIFT alert phục vụ nghiệp vụ **AML / Transaction Monitoring** nội bộ tại VPBank.
Cho phép analyst xem danh sách SWIFT messages có hits với watchlist, xem chi tiết raw message, và xử lý alert.

---

## 🚀 Mô tả

### Frontend
- **Công nghệ:** Static HTML/JS/CSS (Bootstrap 5).
- **Giao diện:** Thân thiện, theme VPBank, có logo, ô tìm kiếm, nút thao tác.
- **Layout 3 vùng chính:**
  - **SWIFT Queue:** Danh sách alerts cần xử lý.
  - **Watchlist Hits:** Chi tiết các đối tượng bị cảnh báo.
  - **SWIFT Message Detail:** Hiển thị chi tiết và Raw SWIFT content.

### Backend (API)
- **Framework:** FastAPI (Python) phục vụ JSON cho frontend.
- **Database Connection:** Kết nối PostgreSQL để lấy và đẩy dữ liệu.

### Database
- **Hệ quản trị:** PostgreSQL.
- **Tables:** `swift_messages` và `watchlist_hits`.
- **Dữ liệu mẫu:** Dữ liệu fake sát thực tế (20 messages, 3–5 hits mỗi message).

---

## 📁 Cấu trúc dự án

```text
Transaction-Filtering-App/
├── backend/            # FastAPI backend
│   ├── main.py
│   ├── db.py
│   └── requirements.txt
├── frontend/           # UI files
│   └── index.html
├── Sample_Data.sql     # Script tạo schema + dữ liệu fake
├── docker-compose.yml
└── README.md
```

---

## 📦 Chuẩn bị & Cài đặt

### 1️⃣ Clone repository

```bash
git clone https://github.com/letuandat97/Transaction-Filtering-App.git
cd Transaction-Filtering-App
```

### 2️⃣ Docker (Khuyên dùng)
Docker Compose đã cấu hình sẵn Database, Backend và Frontend.

```bash
docker compose up --build
```

**Kết quả:**
- ✔ **PostgreSQL (db):** cổng `5432`
- ✔ **FastAPI (backend):** http://localhost:8000
- ✔ **Frontend (static):** http://localhost:8080

### 3️⃣ Database – Tạo schema & fake data
*Nếu bạn không dùng Docker, bạn có thể chạy script sample thủ công:*

```bash
psql -U testuser -d testdb -f Sample_Data.sql
```

> ⚠ **Lưu ý:** Script này sẽ:
> 1. Drop bảng cũ (nếu có).
> 2. Tạo bảng `swift_messages` và `watchlist_hits`.
> 3. Chèn 20 SWIFT messages + 3–5 hits mỗi message.

---

## 🔗 API Endpoints

| HTTP Method | Endpoint | Mô tả |
| :--- | :--- | :--- |
| **GET** | `/alerts` | Lấy danh sách alerts có watchlist hits |
| **GET** | `/alerts/{id}/hits` | Lấy hits của message theo ID |
| **GET** | `/swift/{id}` | Lấy chi tiết & raw message |
| **POST** | `/alerts/{id}/resolve` | Đánh dấu xử lý alert (logical logic) |

---

## 🧠 Giao diện sử dụng

### 📋 SWIFT Queue
- Hiển thị danh sách SWIFT messages có alerts.
- Cho phép tìm kiếm, click chọn để load thông tin hits và detail.

### 🚨 Watchlist Hits
- Hiển thị các hit tương ứng với message đã chọn.
- Bao gồm các thông tin: `watchlist name`, `entity`, `hit detail`, `score`.

### 🔍 Message Detail
- Hiển thị ID, type, ngày tạo.
- **Raw SWIFT content** với các tags được highlight.
- Nút thao tác: **Resolve** / **False Positive**.

---

## 🛠 Xây dựng & Debug

### Chạy Backend thủ công
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Kiểm tra tài liệu API (Swagger UI)
Truy cập đường dẫn sau để xem tài liệu tự động:
```
http://localhost:8000/docs
```

---

## 🧾 Sample Data trong DB

**Bảng `swift_messages`**
| id | swift_id | message_type | sender | amount | date | raw_message | status |
|---|---|---|---|---|---|---|---|

**Bảng `watchlist_hits`**
| id | swift_message_id | watchlist_name | entity | hit_detail | score |
|---|---|---|---|---|---|

> Dữ liệu fake đa dạng các loại điện **MT103 / MT202 / MT299** để kiểm thử giao diện tốt nhất.

---

## 📌 Notes (Lưu ý)

- [x] Frontend fetch API từ `http://localhost:8000`.
- [x] Backend CORS đã được cấu hình mở rộng cho UI.
- [x] Chức năng **Resolve alert** hiện tại chỉ xử lý logic trên bộ nhớ (chưa cập nhật ngược lại DB trong phiên bản demo).
- [ ] Khi deploy thực tế cần implement logic update trạng thái vào DB.

---

## 👨‍💻 Contributors

**Lê Tuấn Đạt** – Chủ project  
📧 Email: (Liên hệ)

## 🛡 License

MIT License
