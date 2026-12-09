# AI TRAVEL AGENT PLATFORM

Nền tảng trợ lý du lịch thông minh trên nền tảng di động, web và backend FastAPI.

---

## Mục lục

1. [Tên đề tài](#1-tên-đề-tài)
2. [Giới thiệu chi tiết về đề tài](#2-giới-thiệu-chi-tiết-về-đề-tài)
3. [Công nghệ sử dụng](#3-công-nghệ-sử-dụng)
4. [Các chức năng chi tiết](#4-các-chức-năng-chi-tiết)
5. [Cây thư mục và công dụng từng file](#5-cây-thư-mục-và-công-dụng-từng-file)
6. [Sơ đồ Dataflow kiến trúc hệ thống](#6-sơ-đồ-dataflow-kiến-trúc-hệ-thống)
7. [Hướng dẫn cài đặt và chạy ứng dụng](#7-hướng-dẫn-cài-đặt-và-chạy-ứng-dụng)
8. [Hướng dẫn dành cho người không rành công nghệ](#8-hướng-dẫn-dành-cho-người-không-rành-công-nghệ)

---

## 1. Tên đề tài

**AI Travel Agent Platform - Nền Tảng Trợ Lý Du Lịch Và Tự Lập Kế Hoạch Chuyến Đi Thông Minh**

Dự án kết hợp React Native/Expo, FastAPI, LangGraph và cơ sở dữ liệu để hỗ trợ người dùng tạo lịch trình, tra cứu chuyến bay, khách sạn, chi phí, bản đồ, thanh toán, dịch thuật và quản lý chi tiêu nhóm.

---

## 2. Giới thiệu chi tiết về đề tài

AI Travel Agent Platform là ứng dụng du lịch hỗ trợ người dùng lập kế hoạch bằng ngôn ngữ tự nhiên. Người dùng chỉ cần mô tả điểm xuất phát, điểm đến, ngày đi, ngày về, ngân sách, sở thích và nhu cầu đặc biệt. Dữ liệu yêu cầu được xử lý bởi backend, sau đó hệ thống sinh một đề xuất gồm chuyến bay, khách sạn, lịch trình từng ngày, dự toán chi phí và cảnh báo về thời tiết hoặc mức độ mệt mỏi.

Ứng dụng có ba khu vực chính:

- **Khung Chat AI:** tiếp nhận yêu cầu bằng tiếng Việt hoặc các ngôn ngữ khác, duy trì lịch sử hội thoại và hiển thị kế hoạch sau khi được tạo.
- **Đề xuất và lịch trình:** hiển thị tuyến bay, khách sạn, hoạt động theo từng ngày, ngân sách, bản đồ, PDF và luồng thanh toán.
- **Tiện ích:** quy đổi tiền tệ, dịch văn bản và hình ảnh, quản lý quỹ nhóm, xem Booking.

Phiên làm việc được lưu theo mã session riêng trên thiết bị bằng `AsyncStorage`. Hệ thống backend cũng lưu cuộc hội thoại và lịch trình vào SQLAlchemy DB để có thể khôi phục sau khi thoát ứng dụng hoặc tải lại trang.

Chức năng tìm kiếm thực tế được mô phỏng qua các service nội bộ và dữ liệu định tuyến/địa điểm. Các API thanh toán dùng cơ chế sandbox/transaction, chữ ký xác thực và trạng thái giao dịch; dự án không được xem là cổng thanh toán thương mại đã kết nối trực tiếp với ngân hàng nếu chưa cấu hình thông tin gateway thật.

---

## 3. Công nghệ sử dụng

### 3.1. Frontend di động và web

| Công nghệ | Phiên bản | Vai trò |
|---|---:|---|
| Expo | ~58.1.0 | Môi trường chạy React Native cho Android, iOS và Web |
| React | 19.3.0 | Xây dựng giao diện theo component |
| React Native | 0.88.1 | Thành phần UI đa nền tảng |
| React Native Web | ^0.21.4 | Chạy bản web |
| AsyncStorage | 2.2.0 | Lưu mã phiên và dữ liệu cục bộ |
| Expo Crypto | ~58.0.9 | Tạo mã UUID cho session khách |
| Expo Image Picker | ~58.0.10 | Chụp hoặc chọn ảnh để OCR |
| Expo Location | ~58.0.23 | Truy cập thông tin vị trí thiết bị |
| Expo Speech | ~58.0.4 | Hỗ trợ phát âm thanh |
| React Native Maps | 1.29.11 | Hiển thị bản đồ, marker và đường đi |
| React Native WebView | 14.0.1 | Hỗ trợ nội dung WebView |
| Expo Linear Gradient | ~58.0.0 | Tạo hiệu ứng màu gradient |
| Expo Font, Expo Asset | Được khai báo trong ứng dụng | Quản lý font và tài nguyên |

### 3.2. Backend

| Công nghệ | Vai trò |
|---|---|
| Python 3 và FastAPI | Xây dựng REST API |
| Uvicorn | Máy chủ ASGI |
| Pydantic | Kiểm tra dữ liệu đầu vào/đầu ra |
| SQLAlchemy 2 | Lưu người dùng, session, chuyến đi, Booking, thanh toán và chi tiêu |
| SQLite | Cơ sở dữ liệu mặc định khi chạy local |
| PostgreSQL | Cơ sở dữ liệu thay thế trong Docker |
| LangGraph và LangChain | Điều phối luồng tác tử AI |
| ChromaDB/Qdrant | Lưu trữ/vector RAG tùy cấu hình |
| ReportLab | Xuất hồ sơ chuyến đi thành PDF |
| python-jose/passlib | Xác thực JWT và mã hóa mật khẩu |
| Pillow và RapidOCR | Xử lý và nhận dạng văn bản trên hình ảnh |
| Edge-TTS/gTTS | Tạo hoặc cung cấp âm thanh phát ngôn |

### 3.3. Công nghệ triển khai và kiểm thử

- Docker và Docker Compose.
- Nginx làm reverse proxy trong mô hình Docker.
- Redis, Prometheus và Grafana được khai báo trong Compose.
- Pytest và FastAPI TestClient cho kiểm thử backend.
- ESLint với cấu hình Expo cho frontend.
- Node.js script `start_all.js` khởi động backend và Expo trong cùng một terminal.

---

## 4. Các chức năng chi tiết

### 4.1. Chat và lập kế hoạch chuyến đi

- Tiếp nhận yêu cầu bằng ngôn ngữ tự nhiên.
- Phân tích điểm xuất phát, điểm đến, khoảng thời gian, ngân sách, loại tiền tệ và sở thích.
- Tự động gọi luồng phân tích yêu cầu, tìm chuyến bay, khách sạn, địa điểm, tối ưu lịch trình và phản biện lịch trình.
- Hiển thị trạng thái “đang xử lý” trong lúc backend tính toán.
- Lưu tin nhắn người dùng và trợ lý, đồng thời khôi phục lịch sử theo session.
- Cho phép chuyển nhanh sang màn hình lịch trình khi kết quả đã được tạo.

### 4.2. Lịch trình du lịch

- Hiển thị điểm xuất phát - điểm đến, ngày bắt đầu, ngày kết thúc và số ngày.
- Hiển thị ngân sách người dùng, ngân sách quy đổi sang VND và chi phí dự tính thực tế.
- Hiển thị chuyến bay đi và chuyến bay về.
- Hiển thị khách sạn lưu trú, địa chỉ, thời gian, trạng thái và chi phí.
- Hiển thị từng ngày trong hành trình, mỗi hoạt động có tên, loại, thời gian, địa chỉ, tọa độ và liên kết Google Maps.
- Cho phép chỉnh sửa thông tin và danh sách hoạt động của một ngày, sau đó lưu vào backend.
- Sắp xếp lại hoạt động trong ngày hoặc cập nhật lịch trình theo API được cung cấp bởi backend.
- Cảnh báo mệt mỏi hoặc thời tiết khi lịch trình có rủi ro.

### 4.3. Bản đồ và dẫn đường

- Hiển thị bản đồ khi thiết bị có cấu hình Google Maps phù hợp.
- Trên Android hoặc môi trường không có API key, ứng dụng dùng phương án dự phòng an toàn thay vì hiển thị bản đồ rỗng.
- Vẽ marker cho khách sạn, điểm tham quan, nhà hàng và phương tiện.
- Vẽ đường nối các điểm trong ngày bằng Polyline.
- Mở Google Maps để xem vị trí hoặc bắt đầu chỉ đường.

### 4.4. Thanh toán và vé điện tử

- Tạo phiên thanh toán cho một Booking.
- Hỗ trợ phương thức VietQR và Stripe Card trong giao diện.
- Theo dõi trạng thái PENDING và xác nhận thanh toán.
- Kiểm tra chữ ký VNPay HMAC-SHA512 khi xác nhận hoặc nhận webhook.
- Lưu transaction và thông tin vé điện tử vào SQLAlchemy DB.
- Cung cấp luồng xuất vé điện tử và tham chiếu ví điện tử PKPass.

### 4.5. Quy đổi tiền tệ

- Chọn số tiền, tiền tệ nguồn và tiền tệ đích.
- Gọi backend để lấy tỷ giá; nếu backend không phản hồi, frontend có bảng tỷ giá dự phòng cục bộ.
- Hiển thị số tiền quy đổi, tỷ giá áp dụng và nguồn dữ liệu tham chiếu.
- Hỗ trợ các loại tiền phổ biến như VND, USD, EUR, GBP, JPY, KRW, SGD và nhiều loại khác.

### 4.6. Dịch thuật và OCR

- Dịch văn bản sang danh sách ngôn ngữ du lịch.
- Tìm nhanh ngôn ngữ theo tên.
- Hiển thị bản dịch, phiên âm và liên kết phát âm.
- Chụp ảnh bằng camera hoặc chọn ảnh từ thư viện.
- Gửi ảnh cho backend để OCR; cung cấp bộ mẫu biển hiệu, thực đơn, lời chào khi demo.
- Cung cấp endpoint TTS để phát âm.

### 4.7. Quỹ nhóm

- Nhập danh sách thành viên.
- Nhập khoản chi, người thanh toán, danh mục và người cùng chia.
- Tính tổng chi phí nhóm.
- Tối ưu số giao dịch cần thực hiện để cân bằng nợ.
- Lưu expense của chuyến đi khi sử dụng các API collaborative.
- Hỗ trợ chia sẻ chuyến đi, mã mời và ghi nhận phiếu chọn hoạt động.

### 4.8. Giao diện và trải nghiệm

- Chuyển giao diện sáng/tối.
- Cấu hình ngôn ngữ giao diện cho tiếng Việt, tiếng Anh, tiếng Pháp và tiếng Nhật.
- Thanh điều hướng giữa Chat, Lịch trình và Tiện ích.
- Hiển thị badge khi đã có lịch trình.
- Giao diện cuộn, tránh bàn phím và phù hợp với điện thoại.

### 4.9. Xác thực và dữ liệu người dùng

- API đăng ký, đăng nhập và lấy thông tin người dùng hiện tại.
- JWT Access Token.
- Xem thông tin như email, tên, ngôn ngữ, tiền tệ và múi giờ.
- Phân vùng session theo user để tránh trộn dữ liệu.

---

## 5. Cây thư mục và công dụng từng file

### 5.1. Cấu trúc tổng quát

```text
Final_Project_MobileAppDeveloper/
├── App.js
├── index.js
├── app.json
├── app.config.js
├── package.json
├── package-lock.json
├── eslint.config.js
├── start_all.js
├── run_all.bat
├── run_backend.bat
├── run_mobile.bat
├── test_all.bat
├── assets/
├── src/
└── backend/
```

### 5.2. Nhóm cấu hình và chạy ứng dụng

| File hoặc thư mục | Công dụng |
|---|---|
| `App.js` | Component gốc; quản lý session, giao diện, ngôn ngữ, tab hiện tại, tin nhắn và lịch trình |
| `index.js` | Đăng ký `App` với Expo/React Native |
| `app.json` | Cấu hình Expo: tên, slug, icon, splash, orientation, quyền vị trí và bundle/package |
| `app.config.js` | Đọc API key Google Maps từ biến môi trường và thêm cấu hình Android động |
| `package.json` | Khai báo dependency, script khởi chạy, lint và Expo |
| `package-lock.json` | Khóa chính xác phiên bản npm dependency |
| `eslint.config.js` | Cấu hình lint cho frontend |
| `start_all.js` | Tìm IP LAN, khởi động FastAPI và Expo, in mã QR Expo Go |
| `run_all.bat` | Chạy cả backend và frontend trên Windows bằng một thao tác |
| `run_backend.bat` | Chạy riêng FastAPI tại cổng 8000 |
| `run_mobile.bat` | Chạy riêng Expo tại cổng 8081 |
| `test_all.bat` | Chạy toàn bộ pytest trong thư mục backend |
| `assets/` | Icon, splash screen, favicon và hình adaptive icon Android |
| `dist/` | Sản phẩm build web được Expo hoặc công cụ build tạo ra |

### 5.3. Frontend

| File | Công dụng |
|---|---|
| `src/components/Header.js` | Thanh đầu trang, chọn ngôn ngữ và bật/tắt sáng/tối |
| `src/components/NavigationTabs.js` | Điều hướng ba tab: Chat, Lịch trình, Tiện ích |
| `src/components/ChatSection.js` | Khung hội thoại, gợi ý nhanh, ô nhập và kết quả tự động |
| `src/components/ItinerarySection.js` | Tổng quan chuyến đi, ngày, hoạt động, ngân sách, PDF, bản đồ và thanh toán |
| `src/components/InteractiveMapModal.js` | Modal bản đồ, marker, Polyline và nút chỉ đường |
| `src/components/PaymentCheckoutModal.js` | Tạo giao dịch, chọn VietQR/Stripe và hiển thị vé |
| `src/components/ToolsSection.js` | Chuyển tiền, dịch thuật, OCR, quỹ nhóm và Booking |
| `src/constants/api.js` | Tự phát hiện backend URL và gọi REST API |
| `src/constants/theme.js` | Bảng màu giao diện sáng/tối |
| `src/constants/translations.js` | Chuỗi giao diện tiếng Việt, Anh, Pháp và Nhật |

### 5.4. Backend

| File hoặc thư mục | Công dụng |
|---|---|
| `backend/app/main.py` | Khởi tạo FastAPI, CORS, lifespan, router và health endpoint |
| `backend/app/database.py` | Khai báo model SQLAlchemy cho user, session, trip, booking, payment, expense và vote |
| `backend/app/ai/date_parser.py` | Trích xuất điểm đi, điểm đến, ngày, ngân sách, tiền tệ và sở thích |
| `backend/app/ai/state.py` | Định nghĩa state dùng trong quy trình LangGraph |
| `backend/app/ai/nodes.py` | Các node xử lý của pipeline lập lịch trình |
| `backend/app/ai/graph.py` | Xây dựng luồng LangGraph |
| `backend/app/ai/supervisor.py` | Điều phối phiên, lưu/khôi phục hội thoại và lịch trình |
| `backend/app/ai/parallel_search.py` | Thực hiện tìm kiếm bất đồng bộ theo luồng song song |
| `backend/app/ai/llm_service.py` | Lớp tích hợp hoặc fallback mô hình ngôn ngữ |
| `backend/app/ai/optimizer.py` | Tối ưu lịch trình và chi phí |
| `backend/app/ai/critique_agent.py` | Kiểm tra thời tiết và độ mệt mỏi |
| `backend/app/ai/multicity_planner.py` | Hỗ trợ kế hoạch đa thành phố |

### 5.5. Router backend

| File | Endpoint chính |
|---|---|
| `backend/app/routers/ai.py` | Chat, lập trip trực tiếp, lấy itinerary và lịch sử session |
| `backend/app/routers/trips.py` | Tìm bay/khách sạn, cập nhật ngày, xuất PDF và Booking |
| `backend/app/routers/auth.py` | Đăng ký, đăng nhập, xem tài khoản |
| `backend/app/routers/currency.py` | Tra tỷ giá và danh sách tiền tệ |
| `backend/app/routers/translation.py` | Dịch text, OCR, TTS và danh sách ngôn ngữ |
| `backend/app/routers/payments.py` | Tạo checkout, xác nhận, webhook và truy xuất transaction |
| `backend/app/routers/collaborative.py` | Tính chia tiền, vote, share trip và xuất ví |

### 5.6. Service backend

| File | Công dụng |
|---|---|
| `airport_db.py` | Dữ liệu sân bay, mã IATA và tọa độ |
| `flight_service.py` | Tính khoảng cách, thời gian bay và đề xuất chuyến bay |
| `hotel_service.py` | Tìm khách sạn và chi phí lưu trú |
| `places_service.py` | Tìm địa điểm, nhà hàng và hoạt động |
| `maps_service.py` | Tạo dữ liệu bản đồ và liên kết vị trí |
| `weather_service.py` | Trả dữ liệu thời tiết dùng trong phân tích rủi ro |
| `currency_service.py` | Quy đổi tiền tệ và danh sách đơn vị |
| `translation_service.py` | Dịch thuật, OCR và TTS |
| `rag_service.py` | Tìm kiến thức bằng vector embedding |
| `ota_provider.py` | Chuẩn hóa kết quả dịch vụ OTA/GDS |
| `expense_splitter.py` | Tính số tiền cần bù trừ trong nhóm |
| `payment_service.py` | Tạo transaction, kiểm tra chữ ký, xác nhận thanh toán |
| `pdf_service.py` | Xuất lịch trình sang PDF |
| `wallet_service.py` | Tạo dữ liệu vé/PKPass tham chiếu ví |

### 5.7. Tệp dữ liệu, triển khai và kiểm thử

| File hoặc thư mục | Công dụng |
|---|---|
| `backend/travel_agent.db` | SQLite lưu dữ liệu runtime local |
| `backend/chroma_db/` | Cơ sở dữ liệu vector ChromaDB khi được sử dụng |
| `backend/.jwt_secret` | File bí mật JWT local cần giữ riêng |
| `backend/.payment_secrets.json` | Cấu hình bí mật cổng thanh toán local |
| `backend/requirements.txt` | Dependency Python |
| `backend/Dockerfile` | Đóng gói backend bằng Python 3.11 |
| `backend/docker-compose.yml` | Khởi chạy Nginx, API, PostgreSQL, Redis, Qdrant, Prometheus và Grafana |
| `backend/nginx.conf` | Cấu hình reverse proxy |
| `backend/prometheus.yml` | Cấu hình thu thập metric |
| `backend/tests/test_api.py` | Kiểm thử API, parser, chuyến bay, PDF, chi tiêu, thanh toán và auth |
| `.gitignore` | Loại dependency, build cache và thư mục native khỏi Git |
| `LICENSE` | Giấy phép phân phối mã nguồn |
| `AGENTS.md` | Hướng dẫn làm việc của agent trong workspace |

---

## 6. Sơ đồ Dataflow kiến trúc hệ thống

```mermaid
flowchart LR
    U["Người dùng Android / iOS / Web"]

    subgraph FE["Frontend Expo / React Native"]
        C["ChatSection"]
        I["ItinerarySection"]
        M["InteractiveMapModal"]
        T["ToolsSection"]
        API["api.js"]
        ST["AsyncStorage"]
    end

    subgraph BE["Backend FastAPI"]
        AUTH["Auth Router"]
        AIR["AI Router"]
        CUR["Currency Router"]
        TRA["Translation Router"]
        TRI["Trip Router"]
        PAY["Payment Router"]
        COL["Collaborative Router"]
        SUP["Travel Supervisor"]
    end

    subgraph AI["Luồng lập kế hoạch AI"]
        PAR["Trích xuất yêu cầu"]
        FS["Tìm chuyến bay"]
        HS["Tìm khách sạn"]
        PS["Tìm địa điểm"]
        OPT["Tối ưu lịch trình"]
        CRI["Kiểm tra thời tiết / mệt mỏi"]
    end

    subgraph DATA["Dữ liệu & dịch vụ"]
        DB[("SQLAlchemy DB<br/>SQLite / PostgreSQL")]
        CH[("ChromaDB / Qdrant")]
        PDF["ReportLab PDF"]
        MAP["Google Maps / tọa độ"]
        EXT["Tỷ giá / dịch thuật / TTS"]
    end

    U --> C
    U --> I
    U --> M
    U --> T
    C --> API
    I --> API
    T --> API
    API --> AUTH
    API --> AIR
    API --> CUR
    API --> TRA
    API --> TRI
    API --> PAY
    API --> COL

    AIR --> SUP
    SUP --> PAR
    PAR --> FS
    PAR --> HS
    PAR --> PS
    FS --> OPT
    HS --> OPT
    PS --> OPT
    OPT --> CRI
    CRI --> SUP

    SUP --> DB
    AUTH --> DB
    TRI --> DB
    PAY --> DB
    COL --> DB
    SUP --> CH
    TRI --> PDF
    M --> MAP
    CUR --> EXT
    TRA --> EXT
    API <-->|Mã session| ST
```

Luồng dữ liệu chính:

1. Người dùng nhập yêu cầu hoặc chọn công cụ trên frontend.
2. `api.js` gửi HTTP request tới FastAPI.
3. Router kiểm tra dữ liệu, quyền truy cập tùy endpoint và chuyển sang supervisor/service.
4. AI parser phân tích yêu cầu; các service tìm kiếm lấy chuyến bay, khách sạn và địa điểm.
5. Optimizer tổng hợp lịch trình; critique agent thêm cảnh báo.
6. Dữ liệu được lưu session/itinerary vào SQLAlchemy DB và vector kiến thức vào ChromaDB/Qdrant.
7. Frontend nhận JSON, cập nhật màn hình và cho phép xuất PDF, xem bản đồ hoặc thanh toán.

---

## 7. Hướng dẫn cài đặt và chạy ứng dụng

### 7.1. Yêu cầu

- Windows 10/11 hoặc máy hỗ trợ PowerShell.
- Node.js 18 trở lên.
- npm hoặc Bun.
- Python 3.10 trở lên; khuyến nghị Python 3.11.
- Điện thoại có Expo Go hoặc trình duyệt web.
- Điện thoại và máy tính phải cùng mạng Wi-Fi.
- Google Maps API key chỉ cần khi muốn hiển thị bản đồ native Android.

### 7.2. Cài đặt nhanh bằng Windows

Mở PowerShell tại thư mục dự án:

```powershell
cd D:\Final_Project_MobileAppDeveloper
npm install

cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cd ..
```

Nếu PowerShell chặn script môi trường:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 7.3. Cấu hình backend URL

Frontend có thể lấy URL backend theo thứ tự:

1. Biến môi trường `EXPO_PUBLIC_API_URL`.
2. IP của máy chủ Expo đang chạy.
3. `10.0.2.2:8000` cho Android Emulator.
4. IP mặc định trong code.

PowerShell có thể truyền URL thủ công:

```powershell
$env:EXPO_PUBLIC_API_URL = "http://192.168.1.100:8000"
npm start
```

### 7.4. Cấu hình Google Maps

```powershell
$env:GOOGLE_MAPS_API_KEY = "your-restricted-google-maps-key"
npm start
```

Nếu không có API key, frontend web và Android có thể sử dụng giao diện dự phòng và liên kết Google Maps thay cho bản đồ native.

### 7.5. Chạy bằng một lệnh

```powershell
npm start
```

Hoặc:

```bat
run_all.bat
```

Script sẽ:

- Khởi động FastAPI tại `http://localhost:8000`.
- Khởi động Expo tại cổng `8081`.
- Hiển thị Swagger tại `http://localhost:8000/docs`.
- Tạo mã QR Expo Go theo địa chỉ IP LAN.

### 7.6. Chạy từng phần

Backend:

```powershell
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Frontend Expo:

```powershell
npx expo start
```

### 7.7. Chạy trên điện thoại

1. Cài Expo Go trên Android hoặc iOS.
2. Đảm bảo máy tính và điện thoại cùng mạng.
3. Chạy `npm start`.
4. Android quét mã QR bằng Expo Go.
5. iOS quét mã QR bằng Camera hoặc Expo Go.

### 7.8. Chạy trên trình duyệt

```powershell
npx expo start --web
```

Hoặc bấm `w` trong terminal Expo đang chạy.

### 7.9. Chạy bằng Docker

```powershell
cd backend
docker compose up --build
```

Sau khi khởi động:

- API: `http://localhost:8000`
- Nginx: `http://localhost`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3001`
- PostgreSQL: cổng `5432`

Thay mật khẩu PostgreSQL mặc định và các bí mật trước khi dùng Docker trong môi trường thực tế.

### 7.10. Kiểm thử

Chạy toàn bộ test backend:

```powershell
cd backend
$env:PYTHONPATH = "."
pytest -v
```

Hoặc:

```bat
test_all.bat
```

Chạy lint frontend:

```powershell
npm run lint
```

---

## 8. Hướng dẫn dành cho người không rành công nghệ

### 8.1. Cách mở ứng dụng lần đầu

1. Cài **Expo Go** từ Google Play hoặc App Store.
2. Nhờ người đã cài đặt dự án mở terminal và chạy `npm start`.
3. Dùng điện thoại quét mã QR xuất hiện trong terminal.
4. Chờ ứng dụng tải và chọn **Cho phép** các quyền cần thiết nếu ứng dụng hỏi.

### 8.2. Cách lập lịch trình

1. Mở tab **Khung Chat AI**.
2. Gửi câu mô tả chuyến đi, ví dụ:
   ```text
   Tôi muốn đi từ TP. Hồ Chí Minh đến Liverpool từ ngày 25/7 đến 5/8,
   ngân sách 10.000 GBP, thích ăn uống và văn hóa.
   ```
3. Chờ AI phản hồi.
4. Khi hệ thống báo có lịch trình, bấm nút xem đề xuất.

### 8.3. Cách xem lịch trình

1. Mở tab **Đề Xuất & Lịch Trình**.
2. Xem tổng quan bay, khách sạn, số ngày và ngân sách.
3. Chạm vào từng ngày để xem hoạt động.
4. Bấm **Xuất PDF** để xem hoặc tải hồ sơ chuyến đi.
5. Bấm **Bản Đồ GPS** để xem điểm đến hoặc **Chỉ đường** để mở Google Maps.
6. Bấm hoạt động có thể sửa để thay đổi giờ, tên hoặc địa chỉ.

### 8.4. Cách đổi tiền

1. Mở tab **Tiện Ích & Công Cụ**.
2. Chọn **Tiền Tệ**.
3. Nhập số tiền.
4. Chọn loại tiền cần đổi từ và loại tiền cần đổi sang.
5. Bấm **Tính Tỷ Giá Ngay**.

### 8.5. Cách dịch văn bản

1. Chọn tab **Tiện Ích & Công Cụ**.
2. Chọn **Dịch Thuật**.
3. Chọn **Nhập Văn Bản**.
4. Gõ câu cần dịch.
5. Chọn ngôn ngữ đích.
6. Bấm dịch để xem bản dịch và nghe phát âm nếu tính năng được hỗ trợ.

### 8.6. Cách dịch biển hiệu bằng ảnh

1. Chọn **Dịch Thuật**.
2. Chọn **Quét Ảnh & Camera**.
3. Chụp biển hiệu hoặc chọn ảnh trong thư viện.
4. Chờ ứng dụng nhận chữ.
5. Xem nội dung gốc, bản dịch và phiên âm.

### 8.7. Cách chia chi phí nhóm

1. Mở **Tiện Ích & Công Cụ**.
2. Chọn **Quỹ Nhóm**.
3. Nhập tên mọi người tham gia.
4. Nhập người đã trả tiền, số tiền và loại chi tiêu.
5. Bấm tính toán để xem ai cần trả cho ai.

### 8.8. Cách bật/tắt giao diện

Bấm biểu tượng mặt trời/mặt trăng ở góc trên màn hình để chuyển chế độ sáng/tối.

### 8.9. Cách đổi ngôn ngữ giao diện

Bấm ngôn ngữ hiển thị ở thanh tiêu đề rồi chọn tiếng Việt, tiếng Anh, tiếng Pháp hoặc tiếng Nhật.

### 8.10. Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Không kết nối backend | Kiểm tra máy tính đã chạy backend, điện thoại cùng Wi-Fi và không tắt firewall |
| Expo không quét được mã QR | Bấm mở URL Expo thủ công hoặc chạy `npx expo start --tunnel` |
| Không mở được bản đồ Android | Cấu hình Google Maps API key hợp lệ trong `.env` hoặc `app.config.js` |
| Không dịch được ảnh | Kiểm tra quyền Camera/Thư viện ảnh và kết nối backend |
| Không đăng nhập được | Kiểm tra backend đã khởi động và dữ liệu SQLite không bị khóa |
| PDF không mở | Sao chép URL PDF do ứng dụng hiển thị và mở trong trình duyệt |
| Thanh toán không được xác nhận | Chỉ dùng mã chữ ký/sandbox do backend cung cấp; không nhập thông tin thẻ thật trong môi trường demo |

### 8.11. Dừng ứng dụng

- Trên Expo: bấm `Ctrl+C` trong terminal.
- Trên Docker: chạy `docker compose down`.
- Trên điện thoại: mở Expo Go và rời ứng dụng.

---

**Phiên bản tài liệu:** 2.5.0  
**API:** `/docs` và `/api/v1/health`  
**Mục tiêu:** Trình bày rõ ràng đề tài, cấu trúc dự án, quy trình hoạt động và cách cài đặt cho cả người học lẫn người dùng cuối.
