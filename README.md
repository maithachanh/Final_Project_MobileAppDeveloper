# AI Travel Agent - Nen Tang Lap Ke Hoach Va Dong Hanh Du Lich Thong Minh

Ung dung di dong da nen tang giup nguoi dung lap lich trinh du lich bang ngon ngu tu nhien, quan ly chi phi nhom, doi tien te, dich van ban va hinh anh, xem ban do, thanh toan va xuat ho so lich trinh PDF.

---

## Muc luc

1. [Ten de tai va gioi thieu](#1-ten-de-tai-va-gioi-thieu)
2. [Cong nghe su dung](#2-cong-nghe-su-dung)
3. [Chuc nang va diem dot pha khac biet](#3-chuc-nang-va-diem-dot-pha-khac-biet)
4. [Cay thu muc va cong dung tung file](#4-cay-thu-muc-va-cong-dung-tung-file)
5. [Dataflow va kien truc he thong](#5-dataflow-va-kien-truc-he-thong)
6. [Huong dan cai dat va chay ung dung](#6-huong-dan-cai-dat-va-chay-ung-dung)
7. [Huong dan danh cho nguoi khong ranh cong nghe](#7-huong-dan-danh-cho-nguoi-khong-ranh-cong-nghe)
8. [Kiem thu va cac lenh hay dung](#8-kiem-thu-va-cac-lenh-hay-dung)

---

## 1. Ten de tai va gioi thieu

**Ten de tai: AI Travel Agent - He thong lap ke hoach va dong hanh du lich thong minh tren di dong**

AI Travel Agent la du an ung dung React Native/Expo ket hop backend FastAPI va LangGraph. He thong khong chi tra loi cau hoi du lich; no phan tich yeu cau, trich xuat diem xuat phat - diem den - ngay di - so ngay - ngan sach - so hanh khach - so thich, sau do:

- Tim thong tin chuyen bay va khach san;
- Tim dia diem tham quan va nha hang phu hop;
- Lay du bao thoi tiet cho lich trinh;
- Tao lich theo tung ngay va toi uu chi phi;
- Phan tich moi nguy ve met moi, thoi tiet va lich trinh qua sach;
- Giu lai lich su hoi thoai va lich trinh da tao;
- Cho phep nguoi dung sua lich, sap xep lai hoat dong, xem ban do va xuat PDF;
- Ho tro dich tien te, dich ngon ngu, OCR dich hinh anh va phat am thanh;
- Ho tro chia chi phi nhom, thanh toan thu nghiem va ve dien tu.

Backend co che do heuristic/grounded NLP khi chua cau hinh OpenAI va co the dung OpenAI Structured Outputs khi co khoa API. Cach tiep can nay giup ung dung van phan hoi o che do giam thieu du lieu gia va giu nguyen lich trinh hien tai khi nguoi dung hoi ve thoi tiet, tien te, dich thuat hoac cẩm nang du lich.

Du an hoat dong tren Android, iOS va web. Tren thiet bi vat ly, Expo Lay ma IP cua may trong mang LAN de app mobile ket noi backend qua cong 8000. Tren Android emulator, ung dung su dung dia chi 10.0.2.2 mac dinh neu khong can cau hinh day du.

---

## 2. Cong nghe su dung

### Frontend mobile va web

| Cong nghe | Vai tro |
|---|---|
| React 19.3 va React Native 0.88.1 | Xay dung giao dien da nen tang |
| Expo SDK 58 | Chay va dong goi ung dung Android, iOS va Web |
| Expo Router patterns / React component entry | App.js la entry point hien tai; dieu huong chinh la state theo 3 tab |
| Expo AsyncStorage | Luu ID phien truy cap tren thiet bi |
| Expo Crypto | Tao session ID ngau nhien |
| Expo Location | Hieu loc va xin quyen vi tri tren ung dung |
| Expo Image Picker | Chon anh cho tinh nang OCR dich hinh |
| Expo Speech | Phat am ket qua dich tren thiet bi |
| Expo Constants | Xac dinh Expo host va dia chi backend |
| React Native Maps | Hien ban do va polyline lich trinh |
| React Native WebView | Ho tro cac thanh phan trinh bay can nhung |
| ESLint | Kiem tra chat luong ma nguon JavaScript |

### Backend va AI

| Cong nghe | Vai tro |
|---|---|
| Python 3.11+ | Ngon ngu backend |
| FastAPI va Uvicorn | REST API, validation va Swagger/OpenAPI |
| Pydantic | Dinh nghia request/response |
| SQLAlchemy 2.x | ORM va luu tru persistent |
| SQLite | Co so du lieu mac dinh cho phat trien |
| PostgreSQL | Co so du lieu khi chay Docker/production |
| LangGraph | To chuc pipeline phan tich va sinh lich trinh |
| OpenAI API | Hieu y dinh va tong hop cau tra loi theo JSON khi co API key |
| ChromaDB | Persistent vector store cho cẩm nang va RAG |
| HNSW/Cosine search trong ChromaDB | Tim kiem thong tin du lich theo ngu nghia |
| asyncio va ThreadPoolExecutor | Chay song song cac tim kiem |
| ReportLab | Tao ho so lich trinh PDF |
| Google Translate endpoints | Dich van ban va am thanh fallback |
| RapidOCR/ONNX Runtime, Pillow | Kiem soat OCR hinh anh |
| edge-tts/gTTS | Phat am va dinh dang gioi thieu am thanh |
| JWT, PBKDF2/passlib | Dang ky, dang nhap va bao mat phien |
| HMAC-SHA512/SHA256 | Xac minh callback thanh toan |

### DevOps va toi uu

| Cong nghe | Vai tro |
|---|---|
| Docker va Docker Compose | Dong goi backend va he sinh thai dich vu |
| Nginx | Reverse proxy cho moi truong container |
| Redis | Dich vu cache/queue trong bo cau hinh production |
| Qdrant | Dich vu vector trong bo cau hinh Docker |
| Prometheus va Grafana | Theo doi va quan sat dich vu |
| Pytest va TestClient | Unit/integration test backend |
| Node.js | Runner gom backend va Expo thanh mot lenh |
| Batch scripts cho Windows | Mo nhanh cac tinh nang tren may Windows |

---

## 3. Chuc nang va diem dot pha khac biet

### Cac chuc nang chinh

- **Chat bang ngon ngu tu nhien:** dat cau hoi ve lich trinh, thoi tiet, hanh ly, visa, tien te hoac ngan sach.
- **Lap lich trinh da ngay:** tao hanh trinh chi tiet theo diem xuat phat, diem den, ngay, so khach va san bay.
- **Du lich lien thanh pho:** nhan dien va tao route qua nhieu diem dung, ke ca ho so theo tung thanh pho.
- **Tim chuyen bay va khach san:** chuan hoa san bay, tinh khoang cach Haversine, quan ly diem dung va chi phi.
- **Tim dia diem va nha hang:** dua dia chi, toa do va lien ket Google Maps vao hoat dong.
- **Kiểm tra thoi tiet:** lay du bao ngan han va canh bao dac diem theo mua.
- **Sua va sap xep lich:** thay doi noi dung tung ngay, them/bot/sua hoat dong va sap xep lai timeline.
- **Replanning:** xu ly yeu cau giam met moi, doi hoat dong trong nha hoac thay doi lich trinh hien tai.
- **Luu lich su va lich trinh:** SQLite/PostgreSQL luu session, trip, booking, thanh toan va group expense.
- **Xuat PDF:** tao ho so Unicode cho lich trinh hoan chinh bang ReportLab.
- **Doi tien te:** ho tro nhieu tien te va fallback ty gia noi bo khi dich vu ngoai manh mach.
- **Dich van ban va hinh anh:** dich text, OCR mau, phat am va tra ve bang chu cai.
- **Chu de sang/tối:** dong bo giao dien tren toan bo tab.
- **Da ngon ngu giao dien:** Viet, English, French va Japanese.
- **Quan ly nhom:** ghi hoat dong chi tiêu, tinh net balance va de xuat so lan thanh toan can thiet.
- **Thanh toan va ve dien tu:** co checkout sandbox, xac minh chu ky, E-Ticket va mo ta pass wallet.
- **Binh chon hoat dong nhom:** luu upvote/downvote theo trip va item.
- **Dang ky va dang nhap:** JWT + PBKDF2; session co the scope theo user/session.

### Diem dot pha khac biet

1. **Bo dieu phoi tong hop thay vi chatbot chi tra loi**
   He thong phan tich y dinh, trich slot, goi parallel search, toi uu lich trinh, phan bien va tong hop dap an.

2. **Cau truc multi-agent bang LangGraph**
   Cac node doc lap xu ly yeu cau nguoi dung, trich yeu cau, RAG, tim kiem song song, toi uu va validation.

3. **Tim kiem 5 nguon song song**
   Chuyen bay, khach san, dia diem tham quan, nha hang va thoi tiet duoc goi qua `asyncio.gather`/thread executor thay vi chay lan luot.

4. **No anti-hallucination qua du lieu ground**
   Phan tich du lieu gia duoc gan hang rang, dang so huu san bay va co the dung he heuristic neu khong co OpenAI API. No tranh xoa lich trinh dang mo khi nguoi dung thay doi yeu cau thong tin.

5. **Tinh toan thuc te thay vi cong thuc bia dat**
   Khoang cach giua hai san bay dung Haversine; lich trinh co thoi gian bay, diem dung, dia chi va toa do cham dung.

6. **Travel critique agent**
   Kiem tra tai nang van dong, tong do di bo va rui ro thoi tiet de dua ra canh bao/lo trinh thay the.

7. **Bản đồ va PDF duoc lien ket truc tiep voi lich trinh**
   Tung diem co link Google Maps, toa do va du lieu su dung trong file PDF.

8. **Ho tro du lich nhom goc**
   Khong chi lap lich; app con chia hoa don, ghi vote va xuat pass mua dich.

9. **Khởi dong du an mot cua so**
   `node start_all.js` khoi dong FastAPI va Expo dong thoi, cung in ma QR va dia chi LAN.

---

## 4. Cay thu muc va cong dung tung file

```text
Final_Project_MobileAppDeveloper/
├── App.js                         # Entry point React Native: session, theme, ngon ngu, 3 tab va giao tiep API
├── index.js                       # Dang ky ung dung voi Expo/React Native
├── app.json                       # Cau hinh Expo, icon, splash, package/bundle, quyen vi tri
├── app.config.js                  # Cau hinh dong bo Google Maps API tu bien moi truong
├── package.json                   # Dependency va scripts Node/Expo
├── package-lock.json              # Khoa exact version cua package Node
├── eslint.config.js               # Cau hinh ESLint cua du an
├── LICENSE                        # Giay phep phan phoi
├── README.md                      # Tai lieu huong dan du an
├── start_all.js                   # Khoi dong backend va Expo, tao QR cho dien thoai
├── run_all.bat                    # Khoi dong toan he thong tren Windows
├── run_backend.bat                # Khoi dong rieng FastAPI
├── run_mobile.bat                 # Khoi dong rieng Expo
├── test_all.bat                   # Chay pytest backend tren Windows
├── AGENTS.md                      # Huong dan lam viec/code trong workspace
├── assets/
│   ├── icon.png                   # Icon ung dung
│   ├── splash-icon.png            # Icon man hinh splash
│   ├── favicon.png                # Favicon khi chay web
│   ├── android-icon-*.png         # Bo icon adaptive Android
│   └── android-icon-monochrome.png
├── src/
│   ├── components/
│   │   ├── Header.js              # Ten ung dung, lua ngon ngu va chuyen sang/tui
│   │   ├── NavigationTabs.js      # Dieu huong Chat/Lich trinh/Tien ich
│   │   ├── ChatSection.js         # Khung chat, gui tin va loading
│   │   ├── ItinerarySection.js    # Xem, sua, tai PDF va thanh toan lich trinh
│   │   ├── InteractiveMapModal.js # Hien ban do, marker, polyline va nut Google Maps
│   │   ├── PaymentCheckoutModal.js# Tao checkout, QR, mock payment va ve
│   │   └── ToolsSection.js        # Doi tien, dich text/anh/OCR, chi phi nhom
│   └── constants/
│       ├── api.js                 # Resolve backend URL va cac ham goi REST
│       ├── theme.js               # Cau hinh mau sang/toi
│       └── translations.js        # Chuoi giao dien da ngon ngu
└── backend/
    ├── Dockerfile                 # Image production cho backend
    ├── docker-compose.yml         # FastAPI, Nginx, DB, Redis, Qdrant, monitoring
    ├── nginx.conf                 # Reverse proxy va phan luong HTTP
    ├── prometheus.yml             # Cau hinh thu thap metrics
    ├── requirements.txt           # Thu vien Python
    ├── travel_agent.db            # SQLite du lieu runtime mac dinh
    ├── travel_agent.db-wal        # Write-ahead log cua SQLite
    ├── travel_agent.db-shm        # Shared memory cua SQLite WAL
    ├── chroma_db/
    │   ├── chroma.sqlite3         # Metadata va cau truc persistent store
    │   └── <collection-uuid>/     # Du lieu vector, index HNSW va segment
    ├── tests/
    │   ├── test_api.py            # Test health, currency, translation, OCR, route, PDF, payment, auth
    │   └── __pycache__/           # Cache bytecode do Python tao
    └── app/
        ├── __init__.py            # Khai bao Python package
        ├── main.py                # Khoi tao FastAPI, CORS, lifespan va router
        ├── database.py            # SQLAlchemy models, SQLite/PostgreSQL, session DB
        ├── ai/
        │   ├── __init__.py
        │   ├── state.py           # State Graph cua LangGraph
        │   ├── graph.py           # Tap hop cac node thanh pipeline
        │   ├── llm_service.py     # Hybrid OpenAI + heuristic/NLP
        │   ├── supervisor.py       # Dieu phoi chat, session, replan va intent
        │   ├── nodes.py           # Node trich yeu cau, RAG, optimizer, synthesize
        │   ├── parallel_search.py # Chay song song chuyen bay/khach san/place/weather
        │   ├── optimizer.py       # Sinh va toi uu lich trinh tung ngay
        │   ├── critique_agent.py  # Kiem tra met moi va rui ro thoi tiet
        │   ├── multicity_planner.py# Lap lich lien thanh pho
        │   └── date_parser.py     # Trich ngay, ngan sach, so khach va diem den
        ├── routers/
        │   ├── __init__.py
        │   ├── ai.py              # Chat va lich su/session
        │   ├── auth.py            # Dang ky, dang nhap, JWT va user
        │   ├── trips.py           # Tim ve, sua ngay, booking va PDF
        │   ├── payments.py        # Checkout, webhook va E-Ticket
        │   ├── collaborative.py   # Group expense, vote va share link
        │   ├── currency.py        # API doi tien te
        │   └── translation.py     # Dich text, OCR va text-to-speech
        └── services/
            ├── __init__.py
            ├── airport_db.py      # San bay, thanh pho va toa do
            ├── flight_service.py  # Tim chuyen bay va tinh Haversine
            ├── hotel_service.py   # Tim va loc khach san
            ├── places_service.py   # Dia diem tham quan va nha hang
            ├── maps_service.py     # Google Maps URL va du lieu ban do
            ├── weather_service.py  # Du bao/seasonal weather
            ├── rag_service.py      # ChromaDB va cẩm nang du lich
            ├── currency_service.py # Ty gia va quy doi tien te
            ├── translation_service.py # Dich va OCR backend
            ├── ota_provider.py     # Mo hinh nha cung cap OTA
            ├── expense_splitter.py # Giai thuat chia tien nhom
            ├── payment_service.py  # Giao dich thanh toan va signature
            ├── pdf_service.py      # Tao PDF Unicode
            └── wallet_service.py   # Mo ta pass cho wallet
```

> Thu muc `__pycache__`, `chroma_db/<collection-uuid>` va file WAL cua SQLite la du lieu sinh boi runtime. Khong nen sua tay cac file nay. Cac file khoa bi mat dung rieng cho development; truoc khi public can dat lai secret va khong commit gia tri bi mat.

---

## 5. Dataflow va kien truc he thong

```mermaid
flowchart LR
    U["Nguoi dung\nAndroid/iOS/Web"]

    subgraph FE["React Native - Expo SDK 58"]
        C["ChatSection"]
        I["ItinerarySection"]
        M["InteractiveMapModal"]
        T["ToolsSection"]
        P["PaymentCheckoutModal"]
        A["App.js\nSession + Theme + Language"]
    end

    subgraph API["FastAPI API Gateway"]
        AUTH["Auth / JWT"]
        AI["AI Chat Router"]
        TRIP["Trip / Booking / PDF"]
        TOOL["Currency / Translation"]
        PAY["Payment / Wallet"]
        COLL["Collaborative / Expense"]
    end

    subgraph AGENT["LangGraph Travel Engine"]
        AN["Analyze User Request"]
        RE["Extract Date / Budget / Destination"]
        RAG["ChromaDB RAG"]
        PAR["Parallel Search\nFlight + Hotel + Places + Restaurant + Weather"]
        OPT["Itinerary Optimizer"]
        CRT["Fatigue / Weather Critique"]
        VAL["Validate & Synthesize"]
    end

    subgraph DATA["Persistent Data"]
        SQL[("SQLite / PostgreSQL")]
        CHROMA[("ChromaDB Vector Store")]
    end

    EXT1["OpenAI API"]
    EXT2["Google Translate / TTS"]
    EXT3["Weather / Maps / OTA providers"]
    PDF["ReportLab PDF"]

    U --> A
    A --> C
    A --> I
    A --> T
    C --> AI
    I --> TRIP
    I --> M
    I --> P
    T --> TOOL
    P --> PAY

    AI --> AN --> RE
    RE --> RAG
    RAG --> CHROMA
    RE --> PAR
    PAR --> EXT3
    PAR --> OPT
    OPT --> CRT
    CRT --> VAL
    VAL --> SQL
    AUTH --> SQL
    TRIP --> SQL
    PAY --> SQL
    COLL --> SQL
    AI --> EXT1
    TOOL --> EXT2
    TRIP --> PDF

    SQL -->|"Restore session / itinerary"| AI
```

### Luong chat lap lich

1. App tao hoac lay `sessionId` va gui tin nhan toi `/api/v1/ai/chat`.
2. Router scope session theo JWT neu co; supervisor tai lich su va lich trinh hien tai.
3. LLM/heuristic phan loai intent va trich yeu cau.
4. Neu intent la weather/currency/translation/RAG/replan thi xu ly rieng va giu lich trinh cu neu phu hop.
5. Neu la lenh lap lich moi thi LangGraph trich slot, truy xuat RAG va chay 5 tim kiem song song.
6. Optimizer tao lich tung ngay va critique agent canh bao rui ro.
7. Session va Trip duoc luu vao SQLAlchemy database.
8. App cap nhat tab Chat va tab De Xuat/Lich Trinh.

---

## 6. Huong dan cai dat va chay ung dung

### Yeu cau

- Windows 10/11; macOS/Linux cung co the chay neu thay cac `.bat` bang lenh terminal tuong ung.
- Node.js 18+ va npm.
- Python 3.11+.
- Android Studio emulator hoac Expo Go tren dien thoai.
- Khuyen nghi 4 GB RAM tro len.
- Cho ca backend va Expo tren cung mot mang Wi-Fi neu dung dien thoai vat ly.

### Cach 1: chay mot lenh tren Windows

Mo PowerShell hoac Command Prompt tai thu muc goc:

```powershell
cd D:\Final_Project_MobileAppDeveloper
npm install
python -m pip install -r backend\requirements.txt
npm start
```

`npm start` chay `node start_all.js`, khởi dong:

- FastAPI tai `http://localhost:8000`;
- Swagger tai `http://localhost:8000/docs`;
- Expo tai cong `8081`;
- Ma QR cho Expo Go.

Quet ma QR bang Expo Go tren Android hoac Camera + Expo Go tren iOS. Dien thoai va may tinh phai cung wifi.

### Cach 2: chay hai cua so terminal

Terminal 1 - backend:

```powershell
cd D:\Final_Project_MobileAppDeveloper\backend
python -m pip install -r requirements.txt
set PYTHONPATH=.
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Terminal 2 - Expo:

```powershell
cd D:\Final_Project_MobileAppDeveloper
npm install
npx expo start
```

Hoac dung cac file Windows:

```text
run_backend.bat
run_mobile.bat
run_all.bat
```

### Cau hinh bien moi truong tuy chon

**OpenAI:**

```powershell
$env:OPENAI_API_KEY="..."
$env:OPENAI_MODEL="gpt-4o-mini"
$env:OPENAI_BASE_URL="..."
```

Neu khong co khoa API, app van dung heuristic ground va khong yeu cau key de khoi dong.

**Dia chi backend tren Expo:**

```powershell
$env:EXPO_PUBLIC_API_URL="http://192.168.1.108:8000"
npx expo start
```

Neu khong dat bien nay, `src/constants/api.js` tu xac dinh dia chi theo web, Expo host, Android emulator hoac IP fallback.

**Google Maps Android:**

```powershell
$env:GOOGLE_MAPS_API_KEY="..."
npx expo start
```

Neu khong co key, app van mo duoc giao dien fallback va lien ket Google Maps tuy theo tung truong hop.

**SQLAlchemy/PostgreSQL:**

```powershell
$env:DATABASE_URL="postgresql://travel_user:travel_pass@localhost:5432/travel_db"
```

Neu khong co `DATABASE_URL`, backend dung SQLite tai `backend/travel_agent.db`.

**JWT va payment secret:**

Ung dung co cac co che secret rieng cho development. Tuyet doi khong commit khoa API, private key, secret JWT/payments len Git. Xem lai `.gitignore` va tao gia tri moi truoc khi deploy public.

### Chay bang Docker

```powershell
cd D:\Final_Project_MobileAppDeveloper\backend
docker compose up --build
```

Docker Compose khoi tao FastAPI, Nginx, PostgreSQL, Redis, Qdrant, Prometheus va Grafana. Kiem tra port:

| Dich vu | Dia chi |
|---|---|
| FastAPI qua 8000 | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |
| Qdrant | http://localhost:6333 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3001 |
| Nginx | http://localhost:80 |

Dung de kiem tra môi truong container; cap nhat bien production va mat khau mac dinh truoc khi public.

---

## 7. Huong dan danh cho nguoi khong ranh cong nghe

### Cach mo ung dung

1. Mo Expo Go tren dien thoai.
2. Nguoi da cai dat mo terminal va chay `run_all.bat`.
3. Giữ laptop va dien thoai cung mot Wifi.
4. Quet ma QR do man hinh laptop hien ra.
5. Cho ung dung tai xong, khong dong terminal khi dang su dung.

### Cach lap lich

1. Chon tab **Chat**.
2. Go lenh tu nhien, vi du:

```text
Tôi muốn đi từ TP.HCM đến Đà Lạt từ 25/12 đến 28/12,
2 người, ngân sách 10 triệu đồng, thích văn hóa và ăn uống.
```

3. Doc cau tra loi.
4. Chon tab **Đề Xuất & Lịch Trình** de xem lich tung ngay.
5. Bam vao ban do neu muon mo Google Maps.
6. Bam tai PDF neu muon luu ho so lich trinh.

### Cach hoi cac cau hoi khac

- `Thời tiết ở Đà Lạt vào 25/12 thế nào?`
- `Đổi 10 triệu VND sang đô la Mỹ`
- `Quy định mang đồ lỏng lên máy bay`
- `Dịch Xin chào sang tiếng Nhật`
- `Thêm hoạt động ẩm thực vào ngày 2`
- `Bỏ hoạt động leo núi vì tôi không muốn đi bộ nhiều`

Ung dung se giu lich trinh hien tai neu yeu cau chi la hoi thong tin hoac thay doi nho.

### Cach dung tien ich

1. Chon tab **Tiện Ích**.
2. **Doi tien:** nhap so tien va doi tu/can sang tien te khac.
3. **Dich:** nhap doan van ban; chon ngon ngu dich va bam dich.
4. **Camera:** chup hoac chon anh co chu de OCR dich.
5. **Chi phi nhom:** chon nguoi tra, so tien, nguoi cung tra, sau do xem so tien can thanh toan lai lan nhau.

### Ket noi app voi backend

Neu app khong ket noi duoc:

- Kiem tra backend co dang chay tai `http://localhost:8000/docs`;
- Kiem tra laptop/dien thoai cung mot Wifi;
- Tat VPN neu khong co ly do su dung;
- Mo http://<IP_MAY_TINH>:8000 tren trinh duyet dien thoai de thu ket noi;
- Dat `EXPO_PUBLIC_API_URL` bang IP do;
- Khong dung dia chi 127.0.0.1 tren dien thoai that vi dia chi nay tro ve chinh dien thoai.

---

## 8. Kiem thu va cac lenh hay dung

### Chay test backend

```powershell
cd D:\Final_Project_MobileAppDeveloper\backend
set PYTHONPATH=.
python -m pytest -v
```

Hoac tren Windows:

```powershell
test_all.bat
```

Bo test hien tai bao gom:

- Health check;
- Ty gia va currency API;
- Dich van ban va OCR mau;
- Parser ngay/than mang;
- Khoang cach va thoi gian bay;
- Lap lich va xuat PDF;
- Chia chi phi nhom;
- Tao va xac minh thanh toan;
- Dang ky/dang nhap JWT.

### Chay lint frontend

```powershell
cd D:\Final_Project_MobileAppDeveloper
npx expo lint
```

### Lenh Expo

```powershell
npx expo start
npx expo start --android
npx expo start --ios
npx expo start --web
npx expo install --fix
npx expo-doctor
```

### Don dep cache runtime neu gap loi

```powershell
cd D:\Final_Project_MobileAppDeveloper
npx expo start --clear
```

Khong xoa thu cong SQLite, ChromaDB hoac cache Python neu khong chac; hay dong ung dung, tao backup va chi xoa du lieu khi muon reset toan bo demo.
