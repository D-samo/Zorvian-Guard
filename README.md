# Zorvian Guard 🔒

Zorvian Guard is a lightweight, Python-based biometric security architecture designed to protect your sensitive folders. By utilizing computer vision, it prevents unauthorized local access and locks down specific directories using Windows system-level permissions.

### 🚀 Key Features
* **Biometric Access Control:** Real-time face detection and matching powered by optimized OpenCV LBPH algorithms.
* **Hardware Anti-Spoofing:** Built-in Laplacian edge variance analysis to detect and block fake bypass attempts using photos or mobile screens.
* **Telegram Security Integration:** Instantly dispatches a security alert with a webcam snapshot of the intruder to your private Telegram bot.
* **Remote Commands:** Allows you to remotely bypass/unlock the vault or securely shut down the system via Telegram.
* **Strict Mutex Enforcement:** Ensures only a single instance of the guard runs in the background.

---

# Zorvian Guard 🔒

Zorvian Guard, hassas klasörlerinizi korumak için tasarlanmış, Python tabanlı ve hafif bir biyometrik güvenlik mimarisidir. Bilgisayarlı görü (computer vision) teknolojisini kullanarak yetkisiz yerel erişimleri engeller ve Windows sistem seviyesi izinleriyle belirli dizinleri tam korumaya alır.

### 🚀 Öne Çıkan Özellikler
* **Biyometrik Erişim Kontrolü:** Optimize edilmiş OpenCV LBPH algoritmalarıyla güçlendirilmiş gerçek zamanlı yüz tespiti ve eşleştirme.
* **Donanımsal Anti-Spoofing (Fotoğraf Engelleme):** Fotoğraf veya telefon ekranı kullanılarak yapılan sahte geçiş girişimlerini tespit eden ve engelleyen Laplacian kenar varyansı analizi.
* **Telegram Güvenlik Entegrasyonu:** Sisteme izinsiz müdahale edildiğinde, davetsiz misafirin kameradaki anlık fotoğrafını özel Telegram botunuza güvenlik uyarısı olarak gönderir.
* **Uzaktan Komut Yönetimi:** Telegram üzerinden kasayı uzaktan açmanıza veya sistemi güvenli bir şekilde kapatmanıza olanak tanır.
* **Sıkı Mutex Koruması:** Arka planda uygulamanın yalnızca tek bir kopyasının çalışmasını zorunlu kılar.

---

## 🤖 Telegram Bot Configuration (Token & Chat ID Guide)

In order for Zorvian Guard to dispatch instant security alerts and accept remote commands, you must link your own private Telegram bot. Follow the steps below:

### 1. Creating a Telegram Bot (Obtaining Token)
1. Open Telegram and search for `@BotFather` (the official bot creator).
2. Click **Start** or send the `/start` command.
3. Send the `/newbot` command to initiate creation.
4. Choose a display name for your bot (e.g., `Zorvian Guard`).
5. Choose a unique username that **MUST** end with `_bot` (e.g., `zorvian_guard_bot`).
6. Upon successful creation, BotFather will provide an **`HTTP API Token`** (e.g., `123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ`). Copy this token.

### 2. Retrieving Your Personal Chat ID
To ensure the bot transmits data exclusively to your account, you must fetch your unique User ID:
1. Search for `@userinfobot` or `@RawDataBot` in Telegram and click **Start**.
2. The bot will automatically respond with your account profile metadata.
3. Copy the numeric values listed next to **`Id`** or `chat -> id` (e.g., `987654321`).

### 3. Activating the Gateway (Crucial Step)
* **CRITICAL:** You must initiate the first conversation with your bot. Click the link provided by BotFather to access your newly created bot and click the **Start** button inside. Without this initialization, the API cannot send you messages.

### 4. Deploying the Credentials
Run the project's installer interface (`installer.py`). Paste your copied **Telegram Token** and **Chat ID** directly into the setup wizard fields. The infrastructure will automatically bundle, partition, and write these credentials securely into the generated environment.

---

## 🤖 Telegram Bot Kurulumu (Token & Chat ID Alma)

Zorvian Guard'ın güvenlik uyarılarını anlık olarak telefonunuza gönderebilmesi ve uzaktan komut alabilmesi için kendinize ait bir Telegram botu bağlamanız gerekir. Kurulum için aşağıdaki adımları sırasıyla takip edin:

### 1. Telegram Botu Oluşturma (Token Alma)
1. Telegram uygulamasını açın ve arama kısmına `@BotFather` yazarak resmi bota girin.
2. Botu başlatmak için `/start` komutunu gönderin.
3. Yeni bir bot oluşturmak için `/newbot` komutunu yazın.
4. Botunuza bir isim verin (Örn: `Zorvian Guard`).
5. Botunuza sonu mutlaka `_bot` ile biten benzersiz bir kullanıcı adı (username) verin (Örn: `zorvian_guard_bot`).
6. İşlem bittiğinde BotFather size **`HTTP API Token`** verecektir (Örn: `123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ`). Bu tokenı kopyalayın.

### 2. Kendi Chat ID Numaranızı Alma
Botun mesajları doğrudan size iletebilmesi için kendi benzersiz Telegram ID numaranızı bulmanız gerekir:
1. Telegram arama çubuğuna `@userinfobot` veya `@RawDataBot` yazın ve botu başlatın.
2. Bot size anında profil bilgilerinizi içeren bir mesaj atacaktır.
3. Mesajdaki **`Id`** veya `chat -> id` değerinin karşısındaki rakamları kopyalayın (Örn: `987654321`).

### 3. Sistemi Aktif Etme (Botu Başlatma)
* **ÇOK KRİTİK ADIM:** Aldığınız bota ilk mesajı sizin atmanız gerekir. `@BotFather`'ın size verdiği bot linkine tıklayarak kendi oluşturduğunuz bota girin ve içeride `/start` butonuna basın. (Bu adımı yapmazsanız sistem size mesaj gönderemez).

### 4. Bilgileri Projeye Bağlama
Projenin kurulum arayüzünü (`installer.py`) çalıştırın. Kopyaladığınız **Telegram Token** ve **Chat ID** bilgilerini kurulum sihirbazındaki ilgili alanlara doğrudan yapıştırın. Sistem, bu bilgileri arka planda otomatik olarak işleyecek ve güvenli bir şekilde yapılandıracaktır.
