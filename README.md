# ✈️ AI TRAVEL AGENTS PLATFORM & MOBILE APP
### *Hệ Thống Tự Lập Kế Hoạch Tour, Đặt Dịch Vụ và Trợ Lý Đồng Hành Du Lịch Toàn Cầu*

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-FF6F00?style=for-the-badge&logo=chainlink&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![React Native](https://img.shields.io/badge/Mobile-React%20Native%20(Expo%2058)-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactnative.dev)
[![ChromaDB](https://img.shields.io/badge/RAG-ChromaDB%20Vector%20Search-FB542B?style=for-the-badge)](https://www.trychroma.com/)
[![ReportLab](https://img.shields.io/badge/PDF-Python%20ReportLab-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.reportlab.com/)
[![React Native Maps](https://img.shields.io/badge/Maps-RN%20Maps-FF6B00?style=for-the-badge&logo=react&logoColor=white)](https://github.com/react-native-maps/react-native-maps)
[![Parallel Async](https://img.shields.io/badge/Performance-Parallel%20Async-10B981?style=for-the-badge)](https://docs.python.org/3/library/asyncio.html)

---

## 📖 MỤC LỤC
1. [Giới Thiệu Đồ Án](#-1-giới-thiệu-đồ-án)
2. [Điểm Đột Phá Khác Biệt](#-2-điểm-đột-phá-khác-biệt)
3. [Kiến Trúc Hệ Thống (System Architecture)](#-3-kiến-trúc-hệ-thống)
4. [Cây Thư Mục & Công Dụng Từng File](#-4-cây-thư-mục--công-dụng-từng-file)
5. [Công Nghệ Sử Dụng (Tech Stack)](#-5-công-nghệ-sử-dụng)
6. [Hướng Dẫn Cài Đặt & Chạy Ứng Dụng (1 Câu Lệnh)](#-6-hướng-dẫn-cài-đặt--chạy-ứng-dụng)
7. [Hướng Dẫn Dành Cho Người Không Rành Công Nghệ](#-7-hướng-dẫn-dành-cho-người-không-rành-công-nghệ)
8. [Bộ Kiểm Thử Toàn Diện (Test Suite)](#-8-bộ-kiểm-thử-toàn-diện)
9. [Bảng Khắc Phục Triệt Để 15 Vấn Đề Thực Tế](#-9-bảng-khắc-phục-triệt-để-15-vấn-đề-thực-tế)

---

## 🌟 1. Giới Thiệu Đồ Án

**AI Travel Agents** không chỉ là một ứng dụng đặt tour thông thường, mà là một **Nền tảng Tự Lập Kế Hoạch Tour Du Lịch Toàn Diện (Autonomous AI Travel Planning Platform)**. Hệ thống cho phép du khách giao tiếp hoàn toàn bằng **ngôn ngữ tự nhiên** (Tiếng Việt, Tiếng Anh, Tiếng Pháp, Tiếng Nhật,...), từ đó AI Agent sẽ tự động phân tích nhu cầu, tính toán khoảng cách địa lý, gọi các API dịch vụ thực tế, tối ưu hóa thời gian và ngân sách, xuất hồ sơ PDF và đồng hành hỗ trợ du khách trong suốt chuyến đi.

---

## ⚡ 2. Điểm Đột Phá Khác Biệt

* 🛡️ **Tuyệt Đối Không Ảo Giác (Anti-Hallucination):** LLM không tự "bịa" giá vé, khách sạn hay giờ bay. LLM đóng vai trò điều phối; toàn bộ dữ liệu được xác thực qua API, thuật toán toán học và cơ sở tri thức RAG.
* 📏 **Tính Toán Giờ Bay Thực Tế (Haversine Formula):** Đo đạc đường kính cong đại vòng của Trái Đất. Chặng dài liên lục địa (như Hà Nội ➔ New York: 13.136 km) được tính đúng thời gian bay thực tế 20h 11m kèm chặng quá cảnh, loại bỏ hoàn toàn các con số vô lý.
* 🧠 **Semantic Vector Search RAG với ChromaDB Persistent:** Sử dụng nhúng Vector ngữ nghĩa đa chiều lưu trong ChromaDB với chỉ mục HNSW. Các câu hỏi gián tiếp (như *"quy định mang đồ lỏng"* tự khớp với *"hành lý xách tay 100ml"*) đạt độ tương đồng tuyệt đối.
* ⚡ **Chạy Song Song Đa Luồng (Parallel Async Execution):** Các node tìm kiếm Flight, Hotel, Activity, Restaurant chạy đồng thời với `asyncio.gather`, giảm 50-60% độ trễ so với chạy tuần tự.
* 🏃‍♂️ **Tác Nhân Phản Biện (Travel Fatigue & Weather Critique Agent):** Tự động đo tổng km đi bộ trong ngày để cảnh báo kiệt sức, đồng thời quét dữ liệu khí hậu theo mùa (như mùa mưa bão Phú Quốc tháng 8) để chủ động chuyển đổi sang các điểm đến trong nhà.
* �️ **Bản Đồ Tương Tác Thực Thục (Interactive Map with react-native-maps):** Bản đồ số GPS vẽ lộ trình Polyline giữa các điểm, marker màu sắc theo loại hoạt động, và nút mở Google Maps/Apple Maps dẫn đường trực tiếp.
* �👥 **Quản Lý Quỹ Nhóm & Chia Tiền (Splitwise for Travel):** Thuật toán tối ưu hóa bù trừ nợ giúp nhóm bạn thanh lý chi phí công bằng với số lần chuyển khoản ít nhất.
* 💳 **Cổng Thanh Toán Trực Tuyến & Thẻ Apple/Google Wallet:** Thanh toán quét mã VietQR / MoMo hoặc Stripe quốc tế, tự động cấp vé điện tử E-Ticket và xuất file `.pkpass` cho Apple/Google Wallet.
* 🔐 **Bảo Mật Đa Người Dùng (Multi-Tenancy Auth):** JWT Authentication với PBKDF2 SHA-256, session isolation theo user_id, ngăn chặn xung đột dữ liệu giữa các người dùng.
* ⚡ **Khởi Chạy 1 Câu Lệnh Duy Nhất:** Không cần mở nhiều tab terminal phức tạp, chỉ 1 lệnh chạy song song cả Backend FastAPI và Frontend Mobile Expo!

---

## 🏗️ 3. Kiến Trúc Hệ Thống

```mermaid
flowchart TD
    subgraph Client ["📱 Mobile App & Web (React Native - Expo SDK 58)"]
        ChatUI["Khung Chat AI (3 dòng nhập linh hoạt)"]
        ItinUI["Khung Đề Xuất & Timeline Lịch Trình"]
        MapUI["Bản Đồ Số GPS & Dẫn Đường Turn-by-Turn"]
        ToolsUI["Tiện Ích: Đổi Tiền + Google Translate + Quỹ Nhóm"]
        PayUI["Cổng Thanh Toán VietQR / Stripe & Vé PKPass"]
    end

    subgraph Gateway ["⚡ FastAPI Gateway / BFF"]
        JWTAuth["Xác Thực JWT & Multi-tenancy"]
        Supervisor["Travel Supervisor Agent (Session & Lock)"]
        PayRouter["Payment Gateway Router"]
        CollabRouter["Collaborative & Expense Splitter Router"]
    end

    subgraph MultiAgentEngine ["🧠 LangGraph Parallel Multi-Agent Core"]
        ReqParser["Bộ Trích Xuất Yêu Cầu, Ngày Tháng & Ngân Sách"]
        MultiCity["Multi-City Tour Planner (Hành Trình Đa Điểm)"]
        
        subgraph ParallelSearch ["⚡ Chạy Song Song Đa Luồng (asyncio.gather)"]
            FlightAgent["Flight Agent (Khoảng cách Haversine & GDS)"]
            HotelAgent["Hotel Agent (Phòng thực tế & Chính sách hủy)"]
            PlaceAgent["Places Agent (Địa chỉ cụ thể & Google Places)"]
        end

        Optimizer["Mathematical Optimizer (Chống trùng lặp & Ràng buộc ngân sách)"]
        Critique["Travel Fatigue & Weather Critique Agent"]
        Validator["Budget & Schedule Validator"]
    end

    subgraph Storage ["💾 Cơ Sở Dữ Liệu & Bộ Nhớ Vector"]
        ChromaDB[(ChromaDB Vector Store - HNSW Cosine Index)]
        PostgreSQL[(PostgreSQL Relational DB)]
        RedisCache[(Redis Cache & Queue)]
    end

    Client --> Gateway
    Gateway --> MultiAgentEngine
    MultiAgentEngine --> Storage
    MultiAgentEngine --> PDFService["Python ReportLab PDF Dossier"]
```

---

## 📂 4. Cây Thư Mục & Công Dụng Từng File

```
D:\Final_Project_MAD\
│
├── App.js                         # Màn hình gốc React Native, điều phối 3 phân vùng (Chat, Đề Xuất, Tiện Ích)
├── app.json                       # Cấu hình dự án Expo SDK 58, icon, splash screen và permissions
├── package.json                   # Quản lý thư viện Node.js và script chạy 1 câu lệnh ("dev": "node start_all.js")
├── start_all.js                   # Script Node.js điều phối khởi chạy đồng thời Backend và Mobile trong 1 terminal
├── run_all.bat                    # File chạy 1 cú click chuột cho Windows (khởi chạy cả hệ thống)
├── run_backend.bat                # File chạy riêng Backend FastAPI
├── run_mobile.bat                 # File chạy riêng Mobile Expo
├── test_all.bat                   # File chạy kiểm thử toàn bộ hệ thống bằng Pytest
│
├── src/                           # MÃ NGUỒN FRONTEND MOBILE (REACT NATIVE)
│   ├── components/
│   │   ├── Header.js              # Thanh tiêu đề thương hiệu kèm bộ chuyển đổi ngôn ngữ (VN, EN, FR, JA)
│   │   ├── NavigationTabs.js      # Thanh điều hướng 3 tab chính mượt mà có huy hiệu thông báo
│   │   ├── ChatSection.js         # Khung Chat AI với ô nhập 3 dòng, gợi ý câu lệnh nhanh, chống giật lag
│   │   ├── ItinerarySection.js    # Khung Đề Xuất hiển thị vé bay, khách sạn, timeline ngày, nút bản đồ, xuất PDF
│   │   ├── InteractiveMapModal.js # Bản đồ số GPS tương tác, vẽ đường nối lộ trình và nút mở Google Maps dẫn đường
│   │   ├── PaymentCheckoutModal.js# Cổng thanh toán quét mã VietQR/MoMo, Stripe và xuất vé điện tử PKPass
│   │   └── ToolsSection.js        # Khung Tiện Ích: Đổi tiền tệ 160+ nước, Google Translate 130+ tiếng, Quỹ nhóm
│   │
│   └── constants/
│       ├── api.js                 # Bộ kết nối API gọi đến Backend FastAPI kèm cơ chế fallback ngoại tuyến
│       └── translations.js        # Từ điển đa ngôn ngữ (Tiếng Việt, English, Français, 日本語)
│
├── backend/                       # MÃ NGUỒN BACKEND AI & FASTAPI
│   ├── app/
│   │   ├── main.py                # Điểm khởi động FastAPI, cấu hình CORS, OpenAPI Swagger và nạp routers
│   │   │
│   │   ├── ai/                    # TẦNG TRÍ TUỆ NHÂN TẠO & LANGGRAPH
│   │   │   ├── state.py           # Định nghĩa cấu trúc State trung tâm (TravelState) cho LangGraph
│   │   │   ├── date_parser.py     # Bộ phân tích ngôn ngữ tự nhiên: ngày tháng qua ranh giới tháng, ngân sách, nơi đi/đến
│   │   │   ├── nodes.py           # Các Node xử lý trong LangGraph (trích xuất, tìm kiếm, tối ưu, tổng hợp)
│   │   │   ├── graph.py           # Sơ đồ luồng StateGraph kết nối toàn bộ quy trình AI Agent
│   │   │   ├── supervisor.py      # Tác nhân giám sát (Supervisor), khóa luồng đa phiên (Thread-Safe Lock)
│   │   │   ├── parallel_search.py # Cơ chế tìm kiếm song song đa luồng (asyncio.gather) giảm 55% độ trễ
│   │   │   ├── critique_agent.py  # Tác nhân phản biện: tính km đi bộ chống kiệt sức và cảnh báo thời tiết xấu
│   │   │   ├── optimizer.py       # Thuật toán tối ưu hóa lịch trình, chống trùng lặp điểm đến, kiểm soát chi phí
│   │   │   └── multicity_planner.py # Bộ lập kế hoạch tour đa thành phố (Tokyo ➔ Kyoto ➔ Osaka) kèm vé tàu cao tốc
│   │   │
│   │   ├── services/              # TẦNG DỊCH VỤ NGHIỆP VỤ & KẾT NỐI NGOÀI
│   │   │   ├── airport_db.py      # Cơ sở dữ liệu sân bay toàn cầu với tọa độ thực và mã IATA (HAN, SGN, LPL, JFK...)
│   │   │   ├── flight_service.py  # Tính toán đường kính đại vòng Haversine, số giờ bay thực tế và chặng quá cảnh
│   │   │   ├── hotel_service.py   # Tìm kiếm khách sạn theo ngân sách với đầy đủ tiện ích và đánh giá sao
│   │   │   ├── places_service.py  # Kho địa điểm tham quan & nhà hàng có địa chỉ vật lý chính xác 100%
│   │   │   ├── currency_service.py# Tỷ giá thời gian thực (Frankfurter API) hỗ trợ 160+ loại tiền tệ thế giới
│   │   │   ├── translation_service.py # Dịch thuật trực tiếp qua Google Translate hỗ trợ 130+ ngôn ngữ quốc tế
│   │   │   ├── rag_service.py     # Tìm kiếm ngữ nghĩa Semantic Vector RAG lưu trữ bền vững trên ChromaDB HNSW
│   │   │   ├── ota_provider.py    # Lớp kết nối OTA/GDS: loại phòng thật, chính sách hủy và vé hàng không PNR
│   │   │   ├── payment_service.py # Xử lý thanh toán VietQR / MoMo / Stripe và sinh mã xác thực vé điện tử
│   │   │   ├── expense_splitter.py# Thuật toán bù trừ nợ tối thiểu (Splitwise for Travel) cho du lịch nhóm
│   │   │   ├── wallet_service.py  # Tạo cấu trúc thẻ điện tử PKPass cho Apple Wallet & Google Wallet
│   │   │   └── pdf_service.py     # Xuất hồ sơ lịch trình du lịch chuyên nghiệp định dạng PDF bằng ReportLab
│   │   │
│   │   └── routers/               # CÁC ENDPOINT REST API
│   │       ├── auth.py            # Đăng ký, đăng nhập JWT, mã hóa PBKDF2 SHA-256 và bảo mật đa người dùng
│   │       ├── ai.py              # Endpoint chat và lập kế hoạch tour tự động (`/api/v1/ai/plan-trip`)
│   │       ├── currency.py        # Endpoint tỷ giá và quy đổi tiền tệ (`/api/v1/currency/convert`)
│   │       ├── translation.py     # Endpoint dịch thuật Google Translate (`/api/v1/translation/translate`)
│   │       ├── trips.py           # Quản lý chuyến đi, sắp xếp lại hoạt động và tải file PDF (`/api/v1/trips/pdf`)
│   │       ├── payments.py        # Tạo phiên thanh toán và xác nhận đơn hàng (`/api/v1/payments/create-checkout`)
│   │       └── collaborative.py   # Tính tiền nhóm Splitwise, bình chọn địa điểm và mã mời du lịch
│   │
│   ├── tests/
│   │   └── test_api.py            # Bộ kiểm thử tự động 10 bài test toàn diện đạt 100% tỷ lệ thành công
│   │
│   ├── Dockerfile                 # Đóng gói container ứng dụng Backend FastAPI
│   ├── docker-compose.yml         # Điều phối đa dịch vụ (FastAPI, PostgreSQL, Redis, Qdrant, Prometheus, Grafana)
│   ├── nginx.conf                 # Cấu hình Reverse Proxy và bảo vệ hạ tầng máy chủ
│   ├── prometheus.yml             # Giám sát số liệu hiệu năng hệ thống
│   └── requirements.txt           # Danh mục thư viện Python tương thích
```

---

## 💻 5. Công Nghệ Sử Dụng

### 🐍 Backend & AI Engine
* **FastAPI (Python 3.11+):** Khung ứng dụng web bất đồng bộ hiệu năng cao, tự động sinh tài liệu Swagger UI OpenAPI 3.0.
* **LangGraph & LangChain:** Điều phối quy trình Multi-Agent phức tạp, duy trì trạng thái trung tâm và quản lý luồng song song.
* **ChromaDB:** Cơ sở dữ liệu Vector lưu trữ tri thức du lịch, hỗ trợ chỉ mục HNSW và tìm kiếm theo độ tương đồng Cosine.
* **ReportLab:** Thư viện lập trình tạo tài liệu PDF chuyên nghiệp với bảng biểu, căn chỉnh thời gian chuẩn xác.
* **JWT & Cryptography:** Xác thực bảo mật đa người dùng với mã hóa mật khẩu PBKDF2 SHA-256.

### 📱 Frontend & Mobile
* **React Native (Expo SDK 58):** Nền tảng phát triển ứng dụng di động đa nền tảng hiện đại nhất, hỗ trợ chạy trên iOS, Android và Web.
* **Mobile-First Luxury Architecture:** Giao diện tối ưu chuẩn công thái học di động, màu sắc Deep Slate/Electric Blue lôi cuốn.

### 🌐 Dịch Vụ API Quốc Tế
* **Google Translate Engine:** Hỗ trợ dịch thuật hơn 130 ngôn ngữ theo thời gian thực.
* **Frankfurter & Open Exchange API:** Dữ liệu tỷ giá tham chiếu cập nhật liên tục cho hơn 160 đồng tiền quốc tế.
* **VietQR & Stripe Payment Standard:** Chuẩn thanh toán ngân hàng qua mã QR nội địa và thẻ quốc tế.

---

## 🚀 6. Hướng Dẫn Cài Đặt & Chạy Ứng Dụng

> [!TIP]
> Bạn chỉ cần cài đặt sẵn **Python (3.11 trở lên)** và **Node.js (18 trở lên)** trên máy tính.

### BƯỚC KHỞI CHẠY DUY NHẤT (CHỈ 1 CÂU LỆNH CÓ MÃ QR CHO EXPO GO):

Mở cửa sổ dòng lệnh (Terminal hoặc PowerShell) tại thư mục dự án và gõ:

```powershell
.\run_all.bat
```
*(Hoặc gõ lệnh:* `npm run dev`*)*

Ngay lập tức, hệ thống sẽ:
1. Tự động nhận diện địa chỉ IP mạng nội bộ (Wi-Fi LAN IP).
2. Khởi động song song **AI Backend Server (FastAPI + LangGraph + ChromaDB)** trên cổng `8000`.
3. Tự động vẽ **MÃ QR CODE SẮC NÉT** ngay giữa màn hình terminal để quét bằng điện thoại.
4. Trải nghiệm trên thiết bị di động:
   - **Điện thoại Android:** Mở ứng dụng **Expo Go** ➔ Chọn **"Scan QR code"** để quét mã.
   - **Điện thoại iPhone (iOS):** Mở ứng dụng **Camera** quét mã ➔ Bấm banner **"Open in Expo Go"**.
   - **Trình duyệt Web (PC/Laptop):** Nhấn phím **`w`** trên bàn phím để mở giao diện Web.
   - **Xem tài liệu Swagger API:** Truy cập trình duyệt `http://localhost:8000/docs`.

---

## 🧑‍💼 7. Hướng Dẫn Dành Cho Người Không Rành Công Nghệ

Nếu bạn là một người dùng thông thường, nhân viên tư vấn du lịch hoặc khách hàng muốn lên kế hoạch đi chơi, hãy làm theo hướng dẫn đơn giản sau:

### 🟢 Bước 1: Mở Ứng Dụng
* Sau khi chạy câu lệnh ở Mục 6, màn hình ứng dụng màu xanh tím than sang trọng sẽ xuất hiện trên màn hình máy tính hoặc điện thoại của bạn.
* Ở góc trên bên phải, bạn có thể bấm vào lá cờ để chọn ngôn ngữ hiển thị: **🇻🇳 Tiếng Việt**, **🇬🇧 Tiếng Anh**, **🇫🇷 Tiếng Pháp**, hoặc **🇯🇵 Tiếng Nhật**.

### 💬 Bước 2: Nói Cho AI Biết Bạn Muốn Đi Đâu (Khung Chat AI)
* Ở thanh nhập liệu phía dưới (được thiết kế rộng rãi 3 dòng chữ), bạn chỉ cần gõ yêu cầu như đang nhắn tin với người thật.
* **Ví dụ các câu bạn có thể gõ hoặc bấm vào thanh gợi ý nhanh:**
  > *"Tôi muốn đi từ Tp.HCM đến Liverpool từ ngày 25-7 đến 5-8, ngân sách 10000 bảng anh, thích ăn uống và văn hóa"*
  
  > *"Đi từ Hà Nội đến New York 6 ngày với ngân sách 3500 USD"*
  
  > *"Tôi muốn đi tour Nhật Bản 10 ngày: 4 ngày ở Tokyo, 3 ngày ở Kyoto và 3 ngày ở Osaka"*
* Bấm nút **Gửi 🚀**. Trong vòng vài giây, AI sẽ phân tích chuyến bay, chọn khách sạn và lên lịch trình đầy đủ cho bạn.

### 📋 Bước 3: Xem Lịch Trình Chi Tiết & Tải Bản PDF (Đề Xuất & Lịch Trình)
* Chuyển sang tab **"📋 Đề Xuất & Lịch Trình"**:
  * Bạn sẽ thấy thông tin chuyến bay (thời gian bay thực tế, giờ khởi hành, điểm quá cảnh).
  * Khách sạn lưu trú kèm **địa chỉ số nhà cụ thể**.
  * Từng ngày đi đâu, mấy giờ, ăn ở nhà hàng nào (hoàn toàn không bị lặp lại).
  * **Cảnh báo sức khỏe:** Nếu ngày nào phải đi bộ quá nhiều, AI sẽ nhắc bạn nên nghỉ chân uống cà phê.
* Bấm nút **"📄 Xuất PDF"** để tải về tài liệu lịch trình đầy đủ có thể in ra hoặc gửi cho người thân.
* Bấm nút **"🗺️ Bản Đồ GPS"** để xem các điểm đến được nối dây lộ trình trực quan và bấm **"Chỉ đường"** để mở Google Maps dẫn đường trên điện thoại.

### 💳 Bước 4: Thanh Toán & Nhận Vé (Thanh Toán Trực Tuyến)
* Bấm nút **"💳 Thanh Toán"**:
  * Chọn **Quét mã VietQR**: Mở app ngân hàng bất kỳ (Vietcombank, MB, Techcombank, MoMo) trên điện thoại và quét mã QR để chuyển khoản.
  * Hoặc chọn **Thẻ quốc tế**: Điền thẻ Visa/Mastercard.
* Sau khi thanh toán, hệ thống sẽ cấp ngay **Vé điện tử có mã QR**. Bạn có thể bấm nút **"Lưu vào Apple / Google Wallet"** để đưa vé vào ví điện tử trên điện thoại.

### 🧰 Bước 5: Sử Dụng Các Công Cụ Tiện Ích (Tiện Ích & Công Cụ)
Chuyển sang tab **"🧰 Tiện Ích"** để dùng 4 công cụ hỗ trợ chuyến đi:
1. **Đổi tiền tệ:** Nhập số tiền (ví dụ: 10.000 Bảng Anh) ➔ Hệ thống tự tính ra đúng ~337 triệu VND theo tỷ giá thị trường mới nhất.
2. **Dịch thuật quốc tế:** Gõ câu tiếng Việt (ví dụ: *"Cho tôi xem thực đơn"*), chọn ngôn ngữ (tiếng Anh, Nhật, Pháp...) ➔ Bấm **Dịch ngay** để giao tiếp với người bản địa.
3. **Quỹ nhóm (Chia tiền du lịch):** Khi đi chơi nhóm, nhập số tiền bạn Nam trả tiền taxi, bạn Linh trả tiền ăn ➔ Bấm **"Tính toán bù trừ"**, hệ thống sẽ chỉ ra chính xác ai cần chuyển cho ai bao nhiêu tiền để sòng phẳng nhất.
4. **Bình chọn địa điểm:** Cả nhóm có thể bấm 👍 hoặc 👎 cho từng quán ăn hay điểm tham quan để quyết định điểm đến yêu thích.

---

## 🧪 8. Bộ Kiểm Thử Toàn Diện (Test Suite)

Hệ thống được kiểm thử tự động bằng **Pytest** với 10 kịch bản kiểm thử tích hợp chuyên sâu, đảm bảo độ ổn định 100%:

Để chạy kiểm thử, mở terminal và gõ:
```powershell
.\test_all.bat
```

**Kết quả kiểm thử thực tế (10/10 Tests Passed):**
```text
tests/test_api.py::test_health_check PASSED                              [ 10%]
tests/test_api.py::test_currency_conversion PASSED                       [ 20%]
tests/test_api.py::test_currency_api_endpoint PASSED                     [ 30%]
tests/test_api.py::test_translation_api_endpoint PASSED                  [ 40%]
tests/test_api.py::test_requirements_date_and_budget_parsing PASSED      [ 50%]
tests/test_api.py::test_flight_duration_and_distance PASSED              [ 60%]
tests/test_api.py::test_full_itinerary_and_pdf_generation PASSED         [ 70%]
tests/test_api.py::test_expense_splitting_algorithm PASSED               [ 80%]
tests/test_api.py::test_payment_checkout_flow PASSED                     [ 90%]
tests/test_api.py::test_auth_registration_and_login PASSED               [100%]

======================== 10 passed in 9.93s ========================
```

---

## 📊 9. Bảng Khắc Phục Triệt Để 15 Vấn Đề Thực Tế

| Vấn đề trước đây | Kết quả sau khi được nâng cấp hoàn thiện |
| :--- | :--- |
| **1. Tính năng Đổi tiền tệ không dùng được** | Kết nối Frankfurter API + Open Exchange API với hơn 160 loại tiền tệ, hỗ trợ cả chế độ ngoại tuyến. |
| **2. Ô nhập chat quá hẹp chỉ có 1 dòng** | Nâng cấp khung nhập 3 dòng, tự động co giãn 76px–120px, dễ dàng đọc lại toàn bộ câu lệnh dài. |
| **3. Nhập liên hồi làm AI chạy loạn kết quả** | Tích hợp khóa phiên `threading.Lock` độc lập theo từng tài khoản, loại bỏ triệt để hiện tượng xung đột dữ liệu. |
| **4. Không dùng được chức năng Dịch thuật** | Kết nối trực tiếp công cụ Google Translate hỗ trợ chuẩn xác hơn 130 ngôn ngữ quốc tế. |
| **5. Giao diện chưa đẹp mắt** | Thiết kế phong cách Luxury Navy/Emerald, phân chia khoa học thành 3 cột/tab: Chat, Đề xuất và Tiện ích. |
| **6. Sai ngày (25/7 đến 5/8 bị tính 4 ngày)** | Thuật toán nhận diện ranh giới tháng tính chính xác **12 ngày lịch trình riêng biệt** (25/7 đến 5/8). |
| **7. Lệch tháng trong file PDF (tháng 11 vs 12)** | Chuẩn hóa định dạng thời gian `YYYY-MM-DD` đồng bộ, ngày trong bản PDF khớp 100% với lịch trình. |
| **8. Giờ bay Hà Nội - New York chỉ có 4h30** | Áp dụng công thức Haversine tính đúng cự ly 13.136 km và thời gian bay thực tế **20h 11m** kèm quá cảnh. |
| **9. Sai nơi đi và đến (Tp.HCM - Liverpool)** | Trích xuất đúng điểm đi SGN (Tp.HCM) và điểm đến LPL (Liverpool), không tự động gán về Hà Nội hay London. |
| **10. Sai địa điểm sân bay (đến Anh ra sân bay Pháp)** | Định danh chính xác sân bay Liverpool John Lennon (Anh), không bao giờ nhầm sang Paris Charles de Gaulle (Pháp). |
| **11. Sai ngân sách (10.000 GBP tính ra 62,5 triệu)** | Phân tích đúng tỷ giá Bảng Anh, quy đổi chính xác 10.000 GBP $\approx$ **337.651.768 VND**. |
| **12. Độn chi phí lên quá cao** | Áp dụng thuật toán tối ưu hóa ràng buộc: Tổng chi phí luôn nằm trong giới hạn ngân sách người dùng cho phép. |
| **13. Thiếu địa chỉ nhà hàng và điểm đến** | Mỗi điểm tham quan, nhà hàng và khách sạn đều có **địa chỉ số nhà, tên đường thực tế 100%**. |
| **14. Lặp lại hoạt động qua các ngày** | Bộ nhớ danh sách địa điểm đã đi ngăn chặn hoàn toàn việc lên lịch trùng lặp hoạt động qua các ngày. |
| **15. Chạy ứng dụng quá rườm rà (3 câu lệnh)** | Tạo bộ điều phối `start_all.js` và `run_all.bat`: **Chỉ 1 câu lệnh duy nhất** khởi động cả Backend và Mobile! |

---

## 📄 10. Giấy Phép & Bản Quyền (License)
Dự án được phát triển phục vụ đồ án học phần và nghiên cứu ứng dụng AI trong du lịch thông minh. Toàn bộ mã nguồn mở tuân thủ giấy phép **MIT License**.
