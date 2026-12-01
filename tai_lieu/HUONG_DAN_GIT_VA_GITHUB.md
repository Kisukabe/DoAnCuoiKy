# Hướng dẫn Tạo tài khoản GitHub, Cài đặt Git và Sử dụng Cơ bản

> Tài liệu này dành cho thành viên mới bắt đầu làm quen với **Git** và **GitHub** để tham gia làm việc nhóm trên repository của đồ án (`https://github.com/Kisukabe/DoAnCuoiKy`).

---

## 0. Phân biệt nhanh: Git và GitHub là gì?

- **Git**: Phần mềm cài trên máy tính cá nhân giúp lưu lại lịch sử thay đổi của code (giống như nút "Save nhiều phiên bản" để có thể quay lại bất cứ lúc nào).
- **GitHub**: Trang web lưu trữ code trực tuyến sử dụng Git, giúp nhiều người cùng tải code về, làm việc song song và ghép code lại với nhau.

---

## 1. Tạo tài khoản GitHub

1. Truy cập trang chủ: [https://github.com](https://github.com) và nhấn nút **Sign up** (góc trên bên phải).
2. Nhập đầy đủ thông tin:
   - **Email**: Dùng email cá nhân hay dùng (nên dùng email trường hoặc Gmail chính để nhận thông báo và lấy lại mật khẩu).
   - **Password**: Mật khẩu mạnh (ít nhất 8 ký tự gồm chữ, số, ký tự đặc biệt hoặc ≥ 15 ký tự).
   - **Username**: Tên hiển thị trên GitHub (viết liền, không dấu, nên đặt chuyên nghiệp để dễ nhận diện khi làm nhóm, ví dụ: `nguyenvana` hoặc `vana-dev`).
3. Giải captcha xác minh bạn không phải robot, sau đó nhấn **Create account**.
4. Mở hộp thư email, nhập **mã xác nhận (OTP)** gồm 8 chữ số mà GitHub gửi về.
5. Hoàn tất các câu hỏi khảo sát nhanh (có thể nhấn **Skip personalization** ở dưới cùng để bỏ qua).

> [!IMPORTANT]
> **Bật bảo mật 2 lớp (2FA):** GitHub yêu cầu hầu hết tài khoản phải bật xác thực 2 lớp (qua app như Google Authenticator / Microsoft Authenticator hoặc SMS). Bạn có thể vào **Settings → Password and authentication → Enable two-factor authentication** để bật sớm, tránh bị khóa quyền thao tác sau này.

---

## 2. Cài đặt Git trên máy tính

### Trên Windows
1. Tải bộ cài tại: [https://git-scm.com/download/win](https://git-scm.com/download/win) (chọn bản **64-bit Git for Windows Setup**).
2. Mở file vừa tải, nhấn **Next** liên tục giữ nguyên các tùy chọn mặc định cho đến **Install**.
3. Sau khi cài xong, mở **Git Bash** (tìm trong Start Menu) hoặc Terminal trong VS Code để gõ lệnh.

### Trên macOS
Mở ứng dụng **Terminal** và chạy một trong hai cách:
- Nếu đã cài Homebrew:
  ```bash
  brew install git
  ```
- Hoặc cài Command Line Tools của Apple:
  ```bash
  xcode-select --install
  ```

### Kiểm tra cài đặt thành công
Gõ lệnh sau vào Terminal / Git Bash:
```bash
git --version
```
Nếu hiện ra phiên bản (ví dụ `git version 2.45.0`) là đã cài thành công.

---

## 3. Cấu hình Git lần đầu (Bắt buộc)

Bạn cần khai báo **tên** và **email** cho Git trên máy để mỗi lần đẩy code lên, GitHub biết commit đó là của bạn (và tính đúng số lượng đóng góp).

Chạy 2 lệnh sau (thay bằng tên và **đúng email bạn đã dùng để đăng ký GitHub**):

```bash
git config --global user.name "Ten Cua Ban"
git config --global user.email "email_dang_ky_github@gmail.com"
```

Kiểm tra lại xem đã lưu đúng chưa:
```bash
git config --list
```
*(Nếu thấy `user.name=...` và `user.email=...` đúng thông tin của mình là xong.)*

---

## 4. Kết nối máy tính với GitHub (Để Push/Pull code)

Khi tải code công khai về (`clone`) thì không cần đăng nhập, nhưng khi **đẩy code lên (`push`)** bạn cần xác thực tài khoản. GitHub **không cho dùng mật khẩu đăng nhập web** trong terminal nữa, mà dùng một trong các cách sau:

### Cách 1: Đăng nhập qua trình duyệt (Khuyên dùng cho người mới)
- **Trên Windows**: Khi bạn chạy `git push` lần đầu, Git for Windows sẽ tự bật cửa sổ **GitHub Sign In**. Bạn chỉ cần bấm **Sign in with your browser** và nhấn **Authorize** trên trình duyệt là xong.
- **Trên macOS / Linux / Windows (dùng GitHub CLI)**:
  1. Cài `gh` (macOS: `brew install gh`, Windows: tải tại [cli.github.com](https://cli.github.com/)).
  2. Chạy lệnh:
     ```bash
     gh auth login
     ```
  3. Chọn lần lượt: `GitHub.com` → `HTTPS` → `Yes` (Authenticate Git with your GitHub credentials) → `Login with a web browser`.
  4. Copy mã hiện trên màn hình, nhấn Enter để mở trình duyệt, dán mã vào và xác nhận.

### Cách 2: Dùng Personal Access Token (PAT)
Nếu terminal hỏi `Username` và `Password` khi `git push`:
1. Trên web GitHub, bấm vào ảnh đại diện (góc trên phải) → **Settings**.
2. Kéo xuống cuối thanh menu bên trái → **Developer settings** → **Personal access tokens** → **Tokens (classic)**.
3. Nhấn **Generate new token (classic)** → đặt tên (ví dụ `MyLaptop`) → tích vào ô **`repo`** → nhấn **Generate token**.
4. **Copy đoạn mã `ghp_...` ngay lập tức** (vì đóng trang sẽ không xem lại được).
5. Khi terminal hỏi `Password`, hãy **dán đoạn mã `ghp_...` này vào** (lưu ý: khi dán mật khẩu trong terminal sẽ không hiện ký tự, cứ dán rồi nhấn Enter).

---

## 5. Quy trình sử dụng Git & GitHub khi làm việc nhóm

### Bước 1: Chấp nhận lời mời vào Repo nhóm
1. Trưởng nhóm (owner) thêm username GitHub của bạn vào mục **Collaborators** của repository.
2. Bạn kiểm tra email hoặc vào [github.com/notifications](https://github.com/notifications) → nhấn **Accept invitation**.

### Bước 2: Tải dự án về máy (`git clone`) — Chỉ làm 1 lần đầu
Mở Terminal / Git Bash tại thư mục bạn muốn lưu code (ví dụ `Desktop` hoặc `Documents`), chạy:
```bash
git clone https://github.com/Kisukabe/DoAnCuoiKy.git
cd DoAnCuoiKy
```
*(Nếu làm trên VS Code, bạn có thể mở luôn thư mục `DoAnCuoiKy` vừa tải về.)*

### Bước 3: Cập nhật code mới nhất & tạo nhánh riêng trước khi làm việc
**Nguyên tắc vàng:** Không bao giờ code trực tiếp trên nhánh `main`. Mỗi tính năng/nhiệm vụ hãy tạo một nhánh riêng.

```bash
# 1. Chuyển về nhánh chính
git checkout main

# 2. Kéo code mới nhất của cả nhóm về máy
git pull origin main

# 3. Tạo và chuyển sang nhánh mới của bạn (đặt tên ngắn gọn, không dấu)
git checkout -b feat/phan-viec-cua-ban
```
*Ví dụ:* `git checkout -b feat/phan-tich` hoặc `git checkout -b feat/bieu-do`.

### Bước 4: Code, kiểm tra và lưu phiên bản (`add` → `commit`)
Sau khi bạn chỉnh sửa hoặc tạo file mới xong, hãy kiểm tra trạng thái:
```bash
# Xem những file nào vừa được sửa / thêm mới
git status
```

Đưa file vào danh sách chuẩn bị lưu và tạo commit:
```bash
# Thêm toàn bộ file đã thay đổi (hoặc thay dấu . bằng tên file cụ thể)
git add .

# Lưu lại một phiên bản kèm mô tả ngắn gọn, rõ ràng
git commit -m "feat: them bieu do xu huong 2022-2026"
```

### Bước 5: Đẩy code lên GitHub (`git push`)
```bash
git push -u origin feat/phan-viec-cua-ban
```
*(Từ lần push thứ 2 trở đi trên cùng nhánh đó, bạn chỉ cần gõ ngắn gọn `git push`.)*

### Bước 6: Tạo Pull Request (PR) để gộp code vào `main`
1. Sau khi `push`, truy cập lại link repo trên GitHub (`https://github.com/Kisukabe/DoAnCuoiKy`).
2. Bạn sẽ thấy một thanh thông báo màu vàng/xanh: **`feat/phan-viec-cua-ban had recent pushes`** → nhấn nút **Compare & pull request**.
3. Đặt tiêu đề ngắn gọn, mô tả ngắn bạn đã làm gì, rồi nhấn **Create pull request**.
4. Nhờ thành viên khác hoặc trưởng nhóm kiểm tra (Review) và nhấn **Merge pull request** để đưa code vào `main`.

> [!TIP]
> Sau khi PR đã được merge vào `main`, khi bắt đầu làm phần việc tiếp theo, bạn nhớ lặp lại **Bước 3**: quay về `main`, chạy `git pull origin main` rồi mới tạo nhánh mới!

---

## 6. Xử lý nhanh khi gặp xung đột (Merge Conflict)

Xung đột xảy ra khi **2 người cùng sửa vào cùng một dòng của cùng một file**. Nếu Git báo `CONFLICT`:
1. Mở file bị báo lỗi trong **VS Code**.
2. VS Code sẽ tô màu rõ phần code của bạn (`Current Change`) và phần code mới trên repo (`Incoming Change`), kẹp giữa các dấu `<<<<<<<`, `=======`, `>>>>>>>`.
3. Chọn giữ lại phần đúng (bấm nút **Accept Current**, **Accept Incoming**, hoặc **Accept Both** ngay phía trên đoạn code trong VS Code, rồi xóa hết các dấu `<<<`, `===`, `>>>` nếu tự sửa tay).
4. Lưu file (`Ctrl + S` / `Cmd + S`), rồi chạy lại:
   ```bash
   git add .
   git commit -m "fix: giai quyet conflict"
   git push
   ```

---

## 7. Tổng hợp các lệnh về Đường dẫn & Thao tác thư mục (macOS & Windows)

> [!TIP]
> **Mẹo dùng chung 1 bộ lệnh cho cả 2 hệ điều hành:** Trên Windows, nếu bạn dùng **Git Bash** (cài sẵn khi cài Git) thì **100% lệnh giống hệt macOS**. Nếu bạn dùng **PowerShell** (mặc định trong VS Code trên Windows) hoặc **CMD**, hãy xem cột tương ứng bên dưới.

### 7.1. Xem vị trí & Di chuyển giữa các thư mục

| Mục đích | macOS / Windows (Git Bash) | Windows (PowerShell) | Windows (CMD) |
| :--- | :--- | :--- | :--- |
| Xem đường dẫn hiện tại | `pwd` | `pwd` | `cd` |
| Liệt kê file & thư mục | `ls` | `ls` (hoặc `dir`) | `dir` |
| Liệt kê **cả file ẩn** (`.git`, ...) | `ls -la` | `ls -Force` | `dir /a` |
| Đi vào một thư mục | `cd <thư_mục>` | `cd <thư_mục>` | `cd <thư_mục>` |
| Quay lùi ra 1 cấp thư mục cha | `cd ..` | `cd ..` | `cd ..` |
| Quay về thư mục Home | `cd ~` | `cd ~` | `cd %USERPROFILE%` |
| Chuyển ổ đĩa trên Windows (vd sang ổ D) | `cd /d/ThuMuc` | `D:` rồi `cd ThuMuc` | `D:` rồi `cd ThuMuc` |
| Xóa sạch chữ trên màn hình | `clear` | `clear` (hoặc `cls`) | `cls` |

### 7.2. Tạo, sao chép, di chuyển và xóa File / Thư mục

| Mục đích | macOS / Windows (Git Bash) | Windows (PowerShell) | Windows (CMD) |
| :--- | :--- | :--- | :--- |
| Tạo thư mục mới | `mkdir <tên>` | `mkdir <tên>` | `mkdir <tên>` |
| Tạo nhiều cấp thư mục cùng lúc | `mkdir -p a/b/c` | `mkdir a/b/c` | `mkdir a\b\c` |
| Tạo nhanh file rỗng | `touch <tên_file>` | `ni <tên_file>` | `type nul > <tên_file>` |
| Copy file | `cp <nguồn> <đích>` | `cp <nguồn> <đích>` | `copy <nguồn> <đích>` |
| Copy cả thư mục | `cp -r <nguồn> <đích>` | `cp -r <nguồn> <đích>` | `xcopy /e /i <nguồn> <đích>` |
| Di chuyển hoặc đổi tên | `mv <cũ> <mới>` | `mv <cũ> <mới>` | `move <cũ> <mới>` |
| Xóa file (xóa thẳng, cẩn thận) | `rm <tên_file>` | `rm <tên_file>` | `del <tên_file>` |
| Xóa cả thư mục (rất cẩn thận) | `rm -rf <thư_mục>` | `rm -r -fo <thư_mục>` | `rmdir /s /q <thư_mục>` |
| Mở thư mục bằng VS Code | `code .` | `code .` | `code .` |

### 7.3. Mẹo dùng đường dẫn không bị lỗi (macOS & Windows)
1. **Đường dẫn có dấu cách**: Luôn bọc trong dấu ngoặc kép `"..."`:
   - macOS: `cd "/Users/ten/Bai Tap/DoAnCuoiKy"`
   - Windows (PowerShell/CMD): `cd "D:\Bai Tap\DoAnCuoiKy"`
   - Windows (Git Bash): `cd "/d/Bai Tap/DoAnCuoiKy"`
2. **Dấu gạch chéo**: macOS và Git Bash dùng `/` (`src/phan_tich.py`), Windows PowerShell dùng `/` hay `\` đều được, CMD dùng `\` (`src\phan_tich.py`).
3. **Bấm phím `Tab` để tự điền**: Gõ 2–3 chữ cái đầu của tên thư mục/file rồi bấm `Tab`, máy sẽ tự điền phần còn lại (áp dụng cho cả macOS và Windows).
4. **Kéo thả thư mục**: Gõ `cd ` (có dấu cách) rồi **kéo thả thư mục** từ Finder (macOS) hoặc File Explorer (Windows) vào Terminal và nhấn `Enter` — Terminal sẽ tự điền đúng đường dẫn.

---

## 8. Tổng hợp đầy đủ các lệnh Git theo nhóm công việc

> **Lưu ý:** Toàn bộ các lệnh `git ...` dưới đây **dùng giống hệt nhau 100%** trên cả **macOS**, **Windows (Git Bash / PowerShell / CMD)** và **Linux**.

### 8.1. Cấu hình & Khởi tạo

| Lệnh | Ý nghĩa |
| :--- | :--- |
| `git --version` | Kiểm tra phiên bản Git đang cài trên máy |
| `git config --global user.name "Ten"` | Đặt tên hiển thị cho các commit |
| `git config --global user.email "email"` | Đặt email (phải trùng email tài khoản GitHub) |
| `git config --list` | Xem toàn bộ cấu hình Git hiện tại |
| `git init` | Biến một thư mục bình thường trên máy thành Git repository |
| `git clone <link_repo>` | Tải toàn bộ một repo từ GitHub về máy |

> [!NOTE]
> **Giải thích nhanh `git init` (Initialize):**
> - **Nó làm gì?** Lệnh `git init` tạo ra một thư mục ẩn tên là `.git` bên trong thư mục hiện tại để Git bắt đầu theo dõi lịch sử thay đổi của các file trong đó.
> - **Khi nào dùng?** Dùng khi bạn **tự tạo một dự án mới từ đầu trên máy mình** (chưa có trên GitHub), sau đó mới liên kết và đẩy lên GitHub.
> - **Khi nào KHÔNG cần dùng?** Nếu bạn tham gia dự án có sẵn của nhóm bằng cách chạy `git clone ...`, thư mục `.git` đã được tải về sẵn rồi — **không cần** chạy `git init` nữa.

### 8.2. Kiểm tra trạng thái & Xem lịch sử

| Lệnh | Ý nghĩa |
| :--- | :--- |
| `git status` | Xem đang ở nhánh nào, file nào mới/đã sửa/chờ commit |
| `git diff` | Xem chi tiết từng dòng code vừa sửa (chưa `add`) |
| `git diff --staged` | Xem chi tiết các thay đổi đã `git add` nhưng chưa `commit` |
| `git log --oneline -n 10` | Xem gọn 10 commit gần nhất |
| `git log --graph --oneline --all` | Xem sơ đồ cây phân nhánh của toàn bộ dự án |

### 8.3. Làm việc với Nhánh (Branch)

| Lệnh | Ý nghĩa |
| :--- | :--- |
| `git branch` | Liệt kê các nhánh trên máy (nhánh có dấu `*` là nhánh hiện tại) |
| `git branch -a` | Liệt kê tất cả nhánh (cả trên máy lẫn trên GitHub `origin`) |
| `git checkout <ten_nhanh>` | Chuyển sang một nhánh đã có |
| `git checkout -b <ten_nhanh>` | Tạo nhánh mới và chuyển sang nhánh đó ngay |
| `git switch <ten_nhanh>` | Lệnh mới thay cho `checkout` để chuyển nhánh |
| `git switch -c <ten_nhanh>` | Lệnh mới thay cho `checkout -b` để tạo & chuyển nhánh |
| `git branch -d <ten_nhanh>` | Xóa nhánh đã gộp xong ở máy cá nhân |
| `git merge <ten_nhanh>` | Gộp code từ `<ten_nhanh>` vào nhánh bạn đang đứng |

### 8.4. Lưu thay đổi (`add` / `commit`) & Hoàn tác (Undo)

| Lệnh | Ý nghĩa |
| :--- | :--- |
| `git add <ten_file>` | Đưa 1 file cụ thể vào vùng chuẩn bị (Staging) |
| `git add .` | Đưa toàn bộ các file vừa sửa/thêm vào vùng chuẩn bị |
| `git commit -m "noi dung"` | Lưu lại một phiên bản (commit) kèm lời nhắn |
| `git commit --amend -m "ten moi"` | Sửa lại nội dung lời nhắn của commit vừa tạo ngay trước đó |
| `git restore <ten_file>` | **Hủy thay đổi** chưa `add` trên file (quay về như lúc mới pull) |
| `git restore --staged <ten_file>` | Bỏ file ra khỏi vùng `git add` (nhưng vẫn giữ code vừa sửa) |
| `git reset --soft HEAD~1` | Hủy commit gần nhất nhưng **giữ nguyên code** để sửa tiếp |
| `git reset --hard HEAD~1` | **Cẩn thận:** Xóa hoàn toàn commit gần nhất và code vừa sửa |

### 8.5. Đồng bộ với GitHub (Remote)

| Lệnh | Ý nghĩa |
| :--- | :--- |
| `git remote -v` | Xem link GitHub đang kết nối với thư mục hiện tại |
| `git fetch` | Kiểm tra có thay đổi mới trên GitHub không (chưa gộp vào máy) |
| `git pull origin main` | Kéo code mới nhất từ nhánh `main` trên GitHub về máy và gộp luôn |
| `git push -u origin <ten_nhanh>` | Đẩy nhánh mới lên GitHub lần đầu tiên |
| `git push` | Đẩy các commit mới lên nhánh hiện tại (từ lần thứ 2 trở đi) |
| `git push origin --delete <ten_nhanh>` | Xóa một nhánh cũ trên GitHub |

### 8.6. Cất tạm code dở dang (`stash`)

Dùng khi bạn đang code dở trên nhánh A (chưa muốn commit) nhưng cần chuyển gấp sang nhánh B:

| Lệnh | Ý nghĩa |
| :--- | :--- |
| `git stash` | Cất tạm toàn bộ phần code đang sửa dở vào ngăn kéo |
| `git stash list` | Xem danh sách các lần cất tạm |
| `git stash pop` | Lấy lại phần code vừa cất tạm ra để làm tiếp |

---

## 9. Những lưu ý để tránh lỗi cho người mới

1. **Không commit file nặng hoặc file rác**: Không đẩy dữ liệu thô quá lớn (>100MB), file tạm (`.DS_Store`, `__pycache__/`, `.venv/`). Hãy kiểm tra file `.gitignore` của dự án và dùng `git status` trước khi `git add .`.
2. **Nhớ `git pull` thường xuyên**: Luôn kéo code mới từ `main` trước khi bắt đầu ngày làm việc mới để tránh lệch code quá xa dẫn đến conflict nặng.
3. **Commit chia nhỏ theo việc**: Mỗi lần xong một phần nhỏ (ví dụ viết xong 1 hàm, vẽ xong 1 biểu đồ) hãy commit một lần, đừng đợi làm hết cả tuần mới commit 1 cục khổng lồ.
4. **Dùng VS Code cho trực quan**: Nếu chưa quen gõ lệnh, bạn có thể dùng tab **Source Control** (biểu tượng nhánh cây bên trái VS Code) để xem thay đổi, bấm dấu `+` (tương đương `git add`), nhập message và bấm **Commit / Sync** rất tiện lợi.
