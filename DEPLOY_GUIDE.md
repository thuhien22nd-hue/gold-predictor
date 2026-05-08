# 🚀 Hướng dẫn Deploy lên GitHub Pages (Public URL, miễn phí, tự update mỗi ngày)

## 📋 Mày sẽ có gì sau khi setup xong

✅ Public URL dạng `https://<username>.github.io/gold-predictor/`  
✅ Tự update mỗi ngày 8h sáng UTC (15h chiều Việt Nam)  
✅ Truy cập từ mọi nơi, mọi thiết bị (PC, mobile)  
✅ Không cần Mac mày bật, GitHub server chạy thay  
✅ 100% miễn phí (GitHub Free tier đủ dùng)  
✅ History đầy đủ — xem được prediction các ngày trước qua git log

---

## ✅ Yêu cầu trước

1. Tài khoản **GitHub** (miễn phí). Chưa có → đăng ký tại [github.com](https://github.com)
2. **Git** cài trên Mac. Check:
   ```zsh
   git --version
   ```
   Nếu chưa có → Mac sẽ tự popup hỏi cài Xcode Command Line Tools, bấm OK đợi 5 phút.

3. Code đã chạy được local (mày đã làm được rồi)

---

## 🎬 Setup A-Z (15 phút)

### Bước 1: Tạo repo mới trên GitHub

1. Vào https://github.com/new
2. **Repository name**: `gold-predictor` (hoặc tên gì mày thích)
3. **Public** ✓ (BẮT BUỘC public để dùng GitHub Pages free, hoặc Private nếu mày có GitHub Pro)
4. **KHÔNG** tick "Add README" (mình đã có rồi)
5. Bấm **Create repository**

GitHub sẽ show 1 trang với hướng dẫn — mày bỏ qua, làm theo bước 2 dưới đây.

### Bước 2: Push code lên GitHub

Mở Terminal trong folder project:

```zsh
cd ~/Downloads/files/gold_predictor

# Init git nếu chưa có
git init
git branch -M main

# Add remote (THAY <username> BẰNG TÊN GITHUB CỦA MÀY)
git remote add origin https://github.com/<username>/gold-predictor.git

# Add code
git add .
git commit -m "Initial commit: gold predictor system"

# Push lên GitHub
git push -u origin main
```

**Nếu Git hỏi login lần đầu:**
- Username: tên GitHub của mày
- Password: KHÔNG dùng password thường được nữa, phải dùng **Personal Access Token**:
  1. Vào https://github.com/settings/tokens/new
  2. Note: `gold-predictor`
  3. Expiration: 90 days
  4. Tick scope: `repo` (full)
  5. Generate token → copy chuỗi `ghp_xxxx...`
  6. Paste làm password khi git hỏi

Hoặc dùng GitHub CLI cho gọn:
```zsh
brew install gh
gh auth login
# follow prompts, chọn HTTPS, login qua browser
```

### Bước 3: Bật GitHub Pages

1. Vào repo trên GitHub.com (`https://github.com/<username>/gold-predictor`)
2. Tab **Settings** (góc trên phải)
3. Sidebar trái → **Pages**
4. Section "Build and deployment":
   - **Source**: chọn **GitHub Actions** (KHÔNG phải "Deploy from branch")
5. Lưu

### Bước 4: Bật permissions cho Actions

1. Vẫn trong **Settings**
2. Sidebar trái → **Actions** → **General**
3. Section "Workflow permissions":
   - Tick **Read and write permissions** ✓
   - Tick **Allow GitHub Actions to create and approve pull requests** ✓
4. Bấm **Save**

### Bước 5: Trigger lần chạy đầu tiên

Workflow đã setup tự chạy lúc 8h sáng UTC mỗi ngày. Để chạy NGAY lập tức lần đầu:

1. Tab **Actions** trên repo
2. Sidebar trái: **Daily Gold Prediction Update**
3. Bên phải: **Run workflow** dropdown → **Run workflow** (xanh)

Workflow sẽ chạy ~3-5 phút. Theo dõi:
- Màn hình hiện job đang chạy → bấm vào xem log realtime
- Status chuyển từ 🟡 (running) → 🟢 (success)

### Bước 6: Mở dashboard public của mày 🎉

Sau khi Action chạy xong, dashboard live tại:

```
https://<username>.github.io/gold-predictor/
```

Mất khoảng 1-2 phút sau khi Action xong để Pages deploy. Refresh nếu chưa thấy.

---

## 🔑 (Optional) Dùng NewsAPI thật thay demo data

Mặc định pipeline dùng demo articles. Để dùng tin thật:

1. Đăng ký free tại https://newsapi.org/register (100 req/ngày miễn phí)
2. Copy API key được cấp
3. Vào repo → **Settings** → **Secrets and variables** → **Actions**
4. **New repository secret**:
   - Name: `NEWSAPI_KEY`
   - Secret: paste API key
5. Save

Lần Action chạy tới sẽ tự dùng NewsAPI key này.

---

## 📅 Đổi giờ chạy

Mặc định: 8h UTC = 15h Việt Nam.

Mở `.github/workflows/daily_update.yml`, sửa dòng:
```yaml
- cron: '0 8 * * *'    # phút giờ ngày tháng day-of-week
```

Ví dụ chạy 6h sáng VN (= 23h UTC hôm trước):
```yaml
- cron: '0 23 * * *'
```

Chạy 2 lần/ngày (sáng + chiều VN):
```yaml
- cron: '0 23 * * *'   # 6h sáng VN
- cron: '0 11 * * *'   # 18h chiều VN
```

[Tool tính cron expression](https://crontab.guru/)

Commit & push:
```zsh
git add .github/workflows/daily_update.yml
git commit -m "Update schedule"
git push
```

---

## 🐛 Troubleshooting

### "Workflow file is invalid"
Chạy local check:
```zsh
cat .github/workflows/daily_update.yml
```
Nếu file rỗng/sai format → tạo lại từ template.

### Action fail với "permission denied"
Quay lại **Bước 4** check permissions.

### Action chạy được nhưng Pages 404
- Đợi thêm 2-3 phút sau Action thành công
- Check **Settings → Pages** có dòng "Your site is live at https://..."
- Verify file `docs/index.html` đã có trên repo (tab **Code**)

### Yahoo Finance fail trên CI
Hiếm khi xảy ra (CI server có IP sạch hơn home network). Nếu fail:
- Mở Action log → tìm "→ Dùng synthetic data"
- Pipeline tự fallback → vẫn deploy được

### Muốn xem dashboard offline / local
File `docs/index.html` cũng là full standalone HTML, mày clone về open trực tiếp được:
```zsh
open docs/index.html
```

---

## 💰 Chi phí

| Service | Free tier | Mày dùng |
|---|---|---|
| GitHub Pages | 100 GB bandwidth/tháng | < 1 MB/ngày |
| GitHub Actions | 2000 phút/tháng (free repo) hoặc unlimited (public repo) | ~5 phút/ngày × 30 = 150 phút |
| Storage | 500 MB free | < 50 MB |

→ **Hoàn toàn miễn phí** dù mày dùng quanh năm.

---

## 🔄 Quy trình hàng ngày của mày sau khi setup

**Không cần làm gì cả.** Mỗi 8h UTC, GitHub tự:
1. Pull code mới nhất
2. Cài thư viện (cached, nhanh)
3. Chạy `python predict_pipeline.py`
4. Update dashboard.html
5. Commit auto vào repo
6. Deploy lên Pages

Mày chỉ cần mở URL `https://<username>.github.io/gold-predictor/` xem prediction mới.

---

## 📝 Update code sau này

Khi mày sửa code (tune model, thêm features, v.v.):

```zsh
# Sửa code...
git add .
git commit -m "Improve sentiment analyzer"
git push
```

Push xong workflow sẽ tự trigger build lại.

---

## 🎁 Bonus: Custom domain

Nếu mày có domain riêng (ví dụ `goldai.example.com`):
1. **Settings → Pages → Custom domain** → nhập domain
2. Ở DNS provider của domain, add CNAME trỏ về `<username>.github.io`
3. Đợi DNS propagate (~10 phút - 1 giờ)
4. Tick **Enforce HTTPS**

---

## 🙋 Cần help?

Mở repo → tab **Actions** → click vào run gần nhất → expand step bị fail → đọc error log. 90% lỗi là sai permission hoặc syntax workflow file.
