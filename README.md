# Day 16 · Đề D · Tìm lỗ hổng độ phủ do ảnh gần trùng

So sánh số ảnh trước khi gộp với số cảnh khác nhau sau khi gộp. Tìm các điều kiện còn thiếu và đề xuất thu bù. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề D. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Khai báo các trục trong `protocol.coverage_axes`, ví dụ thời điểm × thời tiết. Trong `evidence/quota.csv`, mỗi dòng ghi một ô cần đo (`cell_id`) và số cảnh mục tiêu (`target`, số nguyên dương). Giữ cả ô có chỉ tiêu nhưng chưa có ảnh.
- Trong `evidence/observations.csv`, điền một dòng cho mỗi cặp mẫu và ô. Ghi `cell_id=unknown` nếu chưa biết điều kiện, hoặc `scene_id=unknown` nếu chưa biết cảnh. Đặt chỉ tiêu cho các ô đã định nghĩa.
- Dùng `scene_basis=verified` khi đã xác minh cảnh. Khi cả `scene_id` và `group_id` của manifest cùng chỉ một cảnh, dùng cùng mã. Dùng `scene_basis=estimate` nếu chỉ có cụm ảnh ước lượng và nêu giới hạn.
- Trong `evidence/pairs.csv`, `grouped` cho biết thuật toán đã gộp cặp hay chưa. `near_duplicate` cho biết kết quả kiểm bằng mắt. Một ca gộp sai có `grouped=true` và `near_duplicate=false`. Nếu chưa gặp ca này, ghi số cặp đã kiểm và giới hạn.
- Báo số ảnh trước gộp, số cảnh sau gộp, số cảnh thiếu từng ô và kế hoạch thu bù. Nếu một cảnh thuộc nhiều ô, tổng thiếu tính theo lượt cảnh trong ô.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "D",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "scene",
    "baseline": {
      "name": "Đếm ảnh trước khi gộp",
      "seed": null
    },
    "proposed": {
      "name": "Đếm cảnh sau khi gộp",
      "seed": null
    },
    "split_rule": "So sánh hai cách đếm trên cùng tập ảnh và cùng các ô.",
    "verification_rule": "Đối chiếu mã cảnh và xem lại cặp ảnh gần trùng.",
    "scene_basis": "verified",
    "coverage_axes": [
      "thoi_diem",
      "thoi_tiet"
    ],
    "grouping_rule": "Dùng mã cảnh đã xác minh để gộp."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/quota.csv`

```csv
cell_id,target
dem_mua,2
dem_suong,1
```

`evidence/observations.csv`

```csv
sample_id,cell_id,scene_id
img-01,dem_mua,scene-01
img-02,dem_mua,scene-01
img-03,unknown,unknown
```

`evidence/pairs.csv`

```csv
left_id,right_id,grouped,near_duplicate,reference
img-01,img-02,true,true,README.md
```

Ô `dem_mua` có 2 ảnh thuộc 1 cảnh, còn thiếu 1 cảnh. Ô `dem_suong` có 0 ảnh, còn thiếu 1 cảnh. `unknown` được báo riêng.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

**Phạm vi.** Đo độ phủ theo hai trục thời điểm × thời tiết trên 241 ảnh `pool` của BDD100K (ảnh 100K, tập `val`), với 14 ô có chỉ tiêu. Bài không huấn luyện mô hình và không đo chất lượng của mô hình nhận dạng.

**Câu hỏi và giả thuyết.** Nhiều ảnh có thể đến từ cùng một cảnh, nên đếm ảnh có thể làm một ô trông đã đủ trong khi số cảnh khác nhau còn thiếu. Giả thuyết: đếm theo cảnh cho số thiếu lớn hơn đếm theo ảnh. Một câu hỏi phụ: embedding ảnh có sẵn có tự gộp được các ảnh cùng cảnh không?

**Tài liệu.**

- Barz và Denzler, *Do We Train on Test Data? Purging CIFAR of Near-Duplicates*, Journal of Imaging 6(6):41, 2020, https://arxiv.org/abs/1902.00423. Bài báo tìm ảnh gần trùng bằng đặc trưng CNN đã chuẩn hóa L2 và láng giềng gần nhất, rồi **kiểm các cặp ứng viên bằng mắt**, vì chỉ đặt ngưỡng sẽ cho nhiều ca dương tính giả. Ảnh trùng chiếm 3,3% tập test CIFAR-10 và 10% tập test CIFAR-100.
- Radford và cộng sự, *Learning Transferable Visual Models From Natural Language Supervision* (CLIP), 2021, https://arxiv.org/abs/2103.00020. CLIP được huấn luyện để ghép đúng ảnh với chú thích, trên 400 triệu cặp ảnh và chữ.

**Lý do chọn phương pháp.** Theo cách làm của Barz và Denzler, máy chỉ đề xuất cặp giống nhau dựa trên khoảng cách embedding, còn người quyết định cặp nào gần trùng. Nhóm dùng CLIP vì có sẵn trọng số và không phải huấn luyện. Khác biệt cần lưu ý: CLIP không được huấn luyện riêng để phát hiện ảnh trùng, nên ngưỡng phải chọn trên `dev` và kết quả phải được kiểm lại.

### Dữ liệu và quyền sử dụng

**Lý do chọn dữ liệu.** Nhóm dùng BDD100K, một bộ ảnh camera hành trình trên ô tô. Có hai lý do:

- Mỗi ảnh có sẵn nhãn `timeofday` và `weather`, khớp với hai trục độ phủ của bài là thời điểm và thời tiết.
- Nhiều ảnh đến từ cùng một phiên thu (cùng xe, cùng camera). Vì vậy, đếm theo ảnh có thể làm độ phủ trông cao hơn thực tế. Nhóm dùng phiên thu làm đơn vị thay thế cho cảnh. Kiểm cặp ở bước 5 cho thấy ảnh cùng phiên không gần trùng khi nhìn bằng mắt, nên đây chưa phải đúng hiện tượng ảnh gần trùng mà đề D nêu.

**Nguồn và phiên bản.**

- Ảnh lấy từ `images/100k/val` của BDD100K: 10.000 ảnh, kích thước 1280×720.
- Nhãn lấy từ tệp `bdd100k_labels_release/bdd100k/labels/bdd100k_labels_images_val.json`.
- Nơi tải bản lưu trữ: bản sao trên Kaggle do tài khoản `solesensei` đăng, https://www.kaggle.com/datasets/solesensei/solesensei_bdd100k (bản 2, "labels release", ngày 2019-05-21). Phần mô tả trên Kaggle ghi dữ liệu lấy từ https://bdd-data.berkeley.edu/. Trường giấy phép trên Kaggle ghi "Other (specified in description)" và trỏ tới giấy phép chính thức https://doc.bdd100k.com/license.html.
- Chỉ dùng tập `val`. Thư mục `train` trong bản tải chưa đầy đủ (1.160 ảnh) nên không dùng.

**Đơn vị gom nhóm (`group_id`).** Mỗi ảnh BDD100K là một khung hình lấy từ một video riêng. Tên tệp có dạng `xxxxxxxx-yyyyyyyy.jpg`. Nhóm coi các ảnh có cùng 8 ký tự đầu là cùng một **phiên thu**.

- Bằng chứng: nhóm xem bằng mắt 6 ảnh thuộc 2 phiên `b1c81faa` và `bcaf73c1`. Ảnh cùng phiên có chung kính chắn gió và nắp capô, chung điều kiện ánh sáng, nhưng chụp ở các đoạn đường khác nhau. Nhận xét về ánh sáng chỉ đúng với 6 ảnh đã xem: phiên `c4dbd719` và `fe1d74f0` có cả ảnh ngày lẫn ảnh đêm.
- Giới hạn: BDD100K không công bố ý nghĩa của tiền tố này. Đây là suy luận của nhóm, nên khai báo `scene_basis=estimate`.

**Cách chia tập.** Script `scripts/01_sample.py` chọn mẫu theo các bước sau:

1. Xáo ngẫu nhiên danh sách phiên thu với seed 16.
2. Lấy lần lượt từng phiên cho tới khi tập `pool` có ít nhất 240 ảnh.
3. Lấy tiếp cho tới khi tập `dev` có ít nhất 60 ảnh.

Hai tập được tách theo phiên, nên không phiên nào có ảnh ở cả `dev` và `pool`. Tập `dev` chỉ dùng để chọn ngưỡng gộp. Mọi số liệu báo cáo đều tính trên `pool`.

| Tập | Số ảnh | Số phiên thu | Số phiên có hơn 1 ảnh | Phiên lớn nhất |
| --- | ---: | ---: | ---: | ---: |
| pool | 241 | 139 | 41 | 11 ảnh |
| dev | 60 | 37 | 9 | 6 ảnh |

Mọi ảnh đều có một dòng trong `data_manifest.csv`, kèm checksum SHA-256 của tệp gốc và tên tệp gốc trong `source_item_id`. Chạy lại script với cùng seed sẽ cho ra đúng danh sách này.

**Phân bố điều kiện trong pool.** Bảng dưới lấy từ nhãn gốc của BDD100K. Người 2 đã gán lại bằng mắt cho từng ảnh ở bước 2 (`work/image_conditions.csv`); bảng theo nhãn mắt nằm ở phần Kế hoạch thu bù và là bảng dùng để kết luận.

| Thời điểm × thời tiết | Số ảnh | Số phiên thu |
| --- | ---: | ---: |
| night × clear | 98 | 50 |
| daytime × clear | 34 | 25 |
| daytime × overcast | 23 | 19 |
| daytime × partly cloudy | 19 | 17 |
| daytime × snowy | 10 | 6 |
| night × rainy | 9 | 7 |
| night × snowy | 7 | 5 |
| dawn/dusk × clear | 7 | 7 |
| daytime × rainy | 6 | 6 |
| Các ô còn lại | 28 | — |

Theo nhãn gốc, trong pool có 21 ảnh mang nhãn `undefined` ở ít nhất một trục. Người 2 đã gán được tất cả bằng mắt, nên không ảnh nào thuộc ô `unknown`.

**Giới hạn của dữ liệu.**

- Bản 100K chỉ có một khung hình cho mỗi video, nên có rất ít cặp ảnh gần trùng theo đúng nghĩa đen. Phần "trùng" mà nhóm đo chủ yếu là các ảnh trùng phiên thu.
- Đơn vị phiên thu là suy luận từ tên tệp, như đã nói ở trên.
- Một số điều kiện gần như vắng mặt trong pool, ví dụ `foggy` chỉ có 1 ảnh.
- Dữ liệu chủ yếu thu ở Mỹ, nên kết luận về độ phủ không đại diện cho đường phố Việt Nam.

**Quyền sử dụng.**

- **Ảnh và nhãn BDD100K** dùng theo BDD100K License. Bản quyền thuộc The Regents of the University of California. Nhóm kiểm quyền ngày 2026-11-30 và ghi kết quả trong manifest: `rights_status=allowed`, `rights_checked_by=Bùi Thanh Tân`.
  - **Dùng cho học tập và nghiên cứu:** được phép. Điều khoản cấp quyền dùng *"for educational, research, and not-for-profit purposes, without fee and without a signed licensing agreement"*. Bài lab này là học tập, phi lợi nhuận.
  - **Dùng thương mại:** chỉ dành cho thành viên BDD và BAIR Commons. Nhóm không dùng cho mục đích thương mại.
  - **Sao chép và phân phối:** được phép với điều kiện giữ nguyên thông báo bản quyền trong mọi bản sao. Điều khoản không nói riêng về việc chia sẻ ảnh, nên nhóm chọn cách thận trọng: chỉ chia sẻ ảnh trong nội bộ nhóm, kèm tệp thông báo bản quyền (`BDD100K_NOTICE.txt`, có ở gốc repo và cần nằm trong `data/` của mỗi bản sao), và để `share_allowed=no` cho bài nộp.
  - **Trích dẫn:** nhóm trích dẫn bài báo BDD100K (Yu và cộng sự, CVPR 2020, arXiv:1805.04687).
  - **Giới hạn của việc kiểm quyền:** ngày 2026-11-30, trang giấy phép chính thức (doc.bdd100k.com) và trang tải (bdd-data.berkeley.edu) đều không truy cập được. Nội dung điều khoản ở trên được đọc từ bản thông báo bản quyền của UC Regents đi kèm một bản sao BDD100K trên Hugging Face (https://huggingface.co/datasets/dgural/bdd100k). Giấy phép BSD-3-Clause trên GitHub `bdd100k/bdd100k` là giấy phép của **mã nguồn**, không áp dụng cho dữ liệu. Cùng ngày, nội dung này được đối chiếu với tệp giấy phép trong kho chính thức của BDD100K (https://raw.githubusercontent.com/bdd100k/bdd100k/master/doc/source/license.rst), nơi ghi rằng dữ liệu và nhãn tải từ bdd-data.berkeley.edu theo giấy phép này. Hai trang doc.bdd100k.com và bdd-data.berkeley.edu vẫn chưa truy cập được.
- **Mô hình CLIP** (`openai/clip-vit-base-patch32`) chỉ dùng để trích embedding. Đối chiếu ngày 2026-11-30: kho mã https://github.com/openai/CLIP dùng giấy phép MIT (Copyright 2021 OpenAI). Model card trên Hugging Face (https://huggingface.co/openai/clip-vit-base-patch32) không ghi giấy phép riêng, nói mô hình là sản phẩm nghiên cứu và mọi việc triển khai đều nằm ngoài phạm vi. Bài này chỉ dùng để học tập, không triển khai.
- **Chia sẻ.** Mọi ảnh đều để `share_allowed=no`. Ảnh gốc không đưa lên repo, vì thư mục `data/` đã nằm trong `.gitignore`. Trong nhóm, ảnh chỉ được chia sẻ qua kênh riêng tư mà thành viên nhóm mới xem được. Ảnh có biển số xe và người đi đường, nên bài nộp chỉ đưa mã ảnh, bảng số liệu và (nếu điều khoản cho phép) ảnh thu nhỏ đã làm mờ biển số và khuôn mặt.
- Nhóm không tự thu dữ liệu và không dùng dữ liệu diễn cảnh hay mô phỏng.

### Cài đặt và chạy lại

**Phiên bản.**

| Thành phần   | Phiên bản                     |
| ------------ | ----------------------------- |
| Python       | 3.13.5                        |
| torch        | 2.14.1 (bản CPU)              |
| transformers | 4.57.3                        |
| scikit-learn | 1.6.1                         |
| pillow       | 11.1.0                        |
| Mô hình      | `openai/clip-vit-base-patch32` |

Chạy trên CPU, không cần GPU. Với 301 ảnh, lần chạy đầu mất khoảng 3–7 phút (gồm tải mô hình), các lần sau khoảng 1–2 phút nhờ cache embedding.

**Thứ tự chạy** (từ thư mục gốc của bài):

```
pip install torch transformers "scikit-learn>=1.2" pillow
python scripts/01_sample.py --src <thư mục BDD100K> --rights-status allowed --checked-by "Bùi Thanh Tân" --checked-on 2026-11-30 --source-url "https://www.kaggle.com/datasets/solesensei/solesensei_bdd100k" --license-ref "BDD100K License (UC Regents; giao duc/nghien cuu/phi loi nhuan) https://doc.bdd100k.com/license.html"
python scripts/02_observations.py   # Người 2: evidence/observations.csv, bảng thiếu
python scripts/03_group.py          # Người 3: gộp bằng CLIP, ghi work/clusters.csv
python scripts/04_review.py         # Người 4: tạo trang chấm cặp work/review.html
python scripts/05_results.py        # Người 5: so ba cách đếm, kiểm tra trước khi nộp
```

`01_sample.py` xóa và tạo lại `data/images`, đồng thời ghi đè `data_manifest.csv`, nên phải truyền đủ các tham số quyền như trên. Nếu đã có `data/images` thì bỏ qua bước này.

**Chạy lại trên máy khác cho cụm khác.** Ngày 2026-11-30, chạy `03_group.py` trên một máy thứ hai (ảnh khớp checksum 301/301; Python 3.11.4, scikit-learn 1.7.1, pillow 11.3.0) cho **92 cụm** thay vì 97, với 49 cặp gộp đúng, 1038 gộp sai, 215 bỏ sót; F1 trên dev ở ngưỡng 0.15 là 0.258 thay vì 0.172. Ngưỡng chốt vẫn là 0.15. Embedding tính trên máy đó cũng cho 92 cụm với transformers 5.23.0 và 4.57.3, nên chênh lệch không chỉ do phiên bản transformers. Chưa xác định được nguyên nhân. Mọi số liệu trong báo cáo và `evidence/pairs.csv` dựa trên `work/clusters.csv` đã commit (97 cụm). Bảng đếm phiên thu không phụ thuộc vào CLIP.

**Cấu hình của bước gộp (`scripts/03_group.py`).**

- Embedding: CLIP ViT-B/32, vector đã chuẩn hóa L2.
- Gộp: `AgglomerativeClustering`, khoảng cách cosine, liên kết `average`, cắt theo `distance_threshold`.
- Nhãn để chấm: `group_id` (phiên thu, `scene_basis=estimate`). Một cặp ảnh được tính là "gộp đúng" khi cùng cụm và cùng `group_id`.
- Ngưỡng chỉ chọn trên `dev`. Tiêu chí: F1 theo cặp cao nhất, hòa thì lấy ngưỡng nhỏ hơn. Pool không tham gia chọn ngưỡng.
- Phép gộp là tất định, không có yếu tố ngẫu nhiên. Seed 16 chỉ dùng ở bước chia dev/pool.
- Embedding được cache ở `work/embeddings.npy` (đã gitignore). Xóa file này để tính lại.
- Script đặt `USE_TF=0` để transformers không nạp TensorFlow, vì TensorFlow trên máy nhóm bị lỗi DLL và bài này chỉ cần torch.
- Trên Windows, nếu in tiếng Việt bị lỗi mã hóa, chạy với `PYTHONIOENCODING=utf-8`.

**Kết quả thử ngưỡng trên dev** (60 ảnh, 37 phiên, 53 cặp cùng phiên; chi tiết ở `work/threshold_dev.csv`):

| Ngưỡng | Số cụm | Gộp đúng | Gộp sai | Bỏ sót | Precision | Recall | F1 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.02 | 60 | 0 | 0 | 53 | 1.000 | 0.000 | 0.000 |
| 0.05 | 60 | 0 | 0 | 53 | 1.000 | 0.000 | 0.000 |
| 0.08 | 55 | 4 | 2 | 49 | 0.667 | 0.075 | 0.136 |
| 0.10 | 51 | 4 | 9 | 49 | 0.308 | 0.075 | 0.121 |
| **0.15** | 35 | 10 | 53 | 43 | 0.159 | 0.189 | **0.172** |
| 0.20 | 18 | 21 | 284 | 32 | 0.069 | 0.396 | 0.117 |
| 0.25 | 11 | 25 | 370 | 28 | 0.063 | 0.472 | 0.112 |
| 0.30 | 5 | 45 | 1388 | 8 | 0.031 | 0.849 | 0.061 |
| 0.35 | 1 | 53 | 1717 | 0 | 0.030 | 1.000 | 0.058 |
| 0.40 | 1 | 53 | 1717 | 0 | 0.030 | 1.000 | 0.058 |
| 0.50 | 1 | 53 | 1717 | 0 | 0.030 | 1.000 | 0.058 |

**Ngưỡng chốt: 0.15** (F1 cao nhất trên dev). Ngưỡng này không đổi sau khi chạy pool.

**Kết quả trên pool @ 0.15:** 97 cụm so với 139 phiên; 50 cặp gộp đúng, 916 cặp gộp sai, 214 cặp bỏ sót; precision 0.052, recall 0.189, F1 0.081.

**Nhận xét và giới hạn.**

- Không ngưỡng nào cho kết quả tốt. F1 cao nhất chỉ 0.172. Ngưỡng thấp (≤ 0.05) không gộp gì, ngưỡng cao hơn 0.15 thì gộp sai tăng rất nhanh. Vì vậy nhóm **không dùng cụm CLIP để đếm cảnh**, mà đếm theo `group_id`. CLIP chỉ dùng để kiểm tra mức tin cậy của việc gộp tự động.
- Số cụm ở ngưỡng 0.15 (35) gần với số phiên (37) chỉ là trùng hợp. Precision 0.159 cho thấy các cụm không khớp với phiên thu.
- Ảnh cùng phiên thu chỉ chung xe và camera chứ không chung cảnh đường, nên CLIP khó nhận ra. Ngược lại, ảnh khác phiên nhưng cùng điều kiện (ví dụ ban đêm trên đường cao tốc) trông giống nhau và dễ bị gộp sai.
- Nhãn "đúng" là `group_id` suy luận từ tên tệp, và cùng phiên không chắc đã gần trùng khi nhìn bằng mắt. Vì vậy, số "gộp sai" ở trên là cận trên. Con số được kiểm bằng mắt nằm ở bước 5 (`evidence/pairs.csv`).
- Dev chỉ có 53 cặp cùng phiên, nên chênh lệch F1 giữa các ngưỡng gần nhau (ví dụ 0.08 và 0.15) nằm trong mức nhiễu.

**Bước chạy lại khi demo:** `python scripts/03_group.py` trên máy đã có `work/embeddings.npy` của lần chạy gốc. Script chạy dưới 10 giây và in lại bảng thử ngưỡng cùng kết quả pool. Trên máy không có tệp này, xem lưu ý ở trên trước khi chạy.

### Đối chứng và kết quả

**Đối chứng và đề xuất.** Cả hai cách đếm dùng cùng 241 ảnh `pool`, cùng nhãn điều kiện (`work/image_conditions.csv`) và cùng chỉ tiêu (`evidence/quota.csv`).

- **Đối chứng:** đếm ảnh.
- **Đề xuất:** đếm cảnh, mỗi phiên thu (`group_id`) trong một ô tính 1 cảnh.
- **Đối chiếu thêm:** đếm cụm CLIP ở ngưỡng 0.15. Cách này không dùng để kết luận, xem mục Cài đặt và Phân tích lỗi.

Số thiếu của một ô là `max(0, chỉ tiêu − số đếm được)`. Đơn vị tổng là lượt cảnh-ô.

| Chỉ số | Đếm ảnh | Đếm phiên thu | Đếm cụm CLIP |
| --- | ---: | ---: | ---: |
| Đơn vị trong pool | 241 ảnh | 139 phiên | 97 cụm |
| Tổng thiếu (trên 56 chỉ tiêu) | 25/56 | 26/56 | 26/56 |
| Số ô còn thiếu | 8/14 | 9/14 | 9/14 |

**Kết luận.**

- Số đơn vị giảm từ 241 ảnh xuống 139 phiên (139/241 = 58%).
- Giả thuyết chỉ được ủng hộ **rất yếu**: số thiếu tăng từ 25 lên 26. Khác biệt duy nhất là ô `ngay_tuyet`, có 5 ảnh nhưng chỉ từ 4 phiên (chỉ tiêu 5).
- Lý do: các ô đông ảnh vẫn vượt xa chỉ tiêu sau khi gộp, còn phần lớn ô thiếu thì không có ảnh nào hoặc có rất ít.
- Đếm theo cụm CLIP cho cùng tổng thiếu 26, nhưng điều này không chứng tỏ cụm đúng. Số đếm từng ô khác xa nhau, ví dụ `dem_quang` có 55 phiên nhưng chỉ 28 cụm.
- Kết quả phụ thuộc vào chỉ tiêu và cách gán nhãn. Xem bảng kịch bản ở cuối phần kế hoạch thu bù.

**Bằng chứng.** `evidence/observations.csv`, `evidence/quota.csv`, `evidence/pairs.csv`, `work/clusters.csv`. Chạy `python scripts/05_results.py` để in bảng từng ô của cả ba cách đếm. Kết quả kiểm cặp nằm ở mục Phân tích lỗi.

#### Kế hoạch thu bù (bước 7)

**Đơn vị.** Dữ liệu là ảnh rời, không có video, nên nhóm gán thời điểm và thời tiết cho **từng ảnh** (`work/image_conditions.csv`). Một cảnh là một `group_id` (phiên thu, `scene_basis=estimate`). Chạy `python scripts/02_observations.py` để in lại bảng dưới.

**Chỉ tiêu.** Nhóm tự đặt theo mức ví dụ của hướng dẫn: 5 cảnh cho ô ban ngày và ban đêm, 3 cảnh cho ô hoàng hôn hoặc sương. Chỉ tiêu được đặt sau khi đã biết số ảnh, nên không phải ngưỡng khách quan. Không đặt chỉ tiêu cho `dem_may`, vì ban đêm khó phân biệt trời mây với trời quang trên ảnh; ở các ô ban đêm, `quang` nên hiểu là "không thấy mưa, sương hoặc tuyết".

| Ô | Số ảnh | Số cảnh | Chỉ tiêu | Thiếu nếu đếm ảnh | Thiếu nếu đếm cảnh |
| --- | ---: | ---: | ---: | ---: | ---: |
| `ngay_quang` | 66 | 51 | 5 | 0 | 0 |
| `ngay_may` | 43 | 29 | 5 | 0 | 0 |
| `ngay_mua` | 0 | 0 | 5 | 5 | 5 |
| `ngay_suong` | 0 | 0 | 3 | 3 | 3 |
| `ngay_tuyet` | 5 | 4 | 5 | 0 | **1** |
| `hoanghon_quang` | 2 | 2 | 3 | 1 | 1 |
| `hoanghon_may` | 6 | 4 | 3 | 0 | 0 |
| `hoanghon_mua` | 0 | 0 | 3 | 3 | 3 |
| `hoanghon_suong` | 0 | 0 | 3 | 3 | 3 |
| `hoanghon_tuyet` | 0 | 0 | 3 | 3 | 3 |
| `dem_quang` | 110 | 55 | 5 | 0 | 0 |
| `dem_mua` | 8 | 6 | 5 | 0 | 0 |
| `dem_suong` | 0 | 0 | 3 | 3 | 3 |
| `dem_tuyet` | 1 | 1 | 5 | 4 | 4 |
| **Tổng** | 241 | — | 56 | **25** | **26** |

- Thiếu **26 lượt cảnh-ô** ở 9/14 ô. `unknown`: 0 ảnh.
- Pool có 139 cảnh khác nhau nhưng 152 lượt cảnh-ô, vì 11 phiên có ảnh ở nhiều ô.
- Đếm ảnh che mất một chỗ thiếu: `ngay_tuyet` có 5 ảnh, trông đủ chỉ tiêu, nhưng chỉ từ 4 cảnh. Với chỉ tiêu này, 25 trong 26 lượt thiếu vẫn lộ ra khi đếm ảnh, nên gộp cảnh không làm thay đổi nhiều kết luận.

**Thu ở đâu và khi nào.** Ưu tiên 1 là ô thiếu nhiều và liên quan đến tầm nhìn khi lái xe. Pool là ảnh BDD100K, chủ yếu thu ở Mỹ, nên chỉ thu bù từ BDD100K. Không tự chụp ở Việt Nam để lấp ô thiếu: đường, biển báo và xe khác miền dữ liệu, nên ảnh đó làm đủ số nhưng không bù đúng lỗ hổng.

| Ưu tiên | Ô | Cần thêm (cảnh) | Nguồn và điều kiện thu |
| ---: | --- | ---: | --- |
| 1 | `ngay_mua` | 5 | BDD100K, nhãn `daytime` + `rainy`, 5 phiên mới. Trời đang mưa hoặc thấy hạt mưa trên ảnh. |
| 1 | `dem_tuyet` | 4 | BDD100K, nhãn `night` + `snowy`, 4 phiên mới. Mùa đông, sau khi trời tối. |
| 1 | `ngay_suong` | 3 | BDD100K, nhãn `daytime` + `foggy`, 3 phiên mới. |
| 1 | `dem_suong` | 3 | BDD100K, nhãn `night` + `foggy`, 3 phiên mới. |
| 2 | `hoanghon_mua` | 3 | BDD100K, nhãn `dawn/dusk` + `rainy`, 3 phiên mới. Quanh giờ mặt trời mọc hoặc lặn. |
| 2 | `hoanghon_quang` | 1 | BDD100K, nhãn `dawn/dusk` + `clear`, 1 phiên mới. |
| 2 | `ngay_tuyet` | 1 | BDD100K, nhãn `daytime` + `snowy`, 1 phiên mới. Mùa đông. |
| 3 | `hoanghon_suong` | 3 | BDD100K, nhãn `dawn/dusk` + `foggy`, 3 phiên mới. |
| 3 | `hoanghon_tuyet` | 3 | BDD100K, nhãn `dawn/dusk` + `snowy`, 3 phiên mới. Mùa đông, quanh giờ mặt trời mọc hoặc lặn. |

**Cách lấy thêm ảnh.**

1. Lọc ảnh chưa dùng của BDD100K theo hai nhãn ở bảng trên. Tìm trong phần `val` còn lại trước. Nếu thiếu, tải đủ `train` rồi tìm tiếp, vì bản hiện có mới có 1.160 ảnh. Nhóm chưa đếm số ứng viên còn lại của từng ô, cần đếm ngay ở bước này.
2. Bỏ mọi ảnh có tiền tố phiên đã xuất hiện trong pool hoặc dev.
3. Xáo ứng viên với seed 17, rồi xem bằng mắt lần lượt. Chỉ nhận ảnh mà mắt xác nhận đúng ô.
4. Dừng khi đủ chỉ tiêu hoặc hết ứng viên. Hết ứng viên mà vẫn thiếu thì ghi ô đó là thiếu, không hạ chỉ tiêu. Nếu sau này thu mới, cần thu ở Mỹ, đúng mùa và giờ của ô đó, mỗi chuyến đi 1 ảnh.
5. Thêm dòng vào `data_manifest.csv` (`role=pool`) và `work/image_conditions.csv`, rồi chạy lại script 02.

Phải xem bằng mắt vì nhãn gốc và nhãn của nhóm lệch nhau nhiều. Với mưa và tuyết, một phần độ lệch đến từ việc nhóm chưa thống nhất quy tắc (xem mục giới hạn), nên không thể coi đây là tỷ lệ sai của nhãn gốc. Tỷ lệ ảnh mà nhãn mắt trùng ô theo nhãn gốc, trong 301 ảnh: `daytime/rainy` 3/10, `daytime/snowy` 5/15, `night/snowy` 1/8, `night/rainy` 10/11, `dawn/dusk` (chỉ xét thời điểm) 10/19, `foggy` 0/1. Vì vậy cần nhiều ứng viên hơn số cảnh cần bù, nhất là ô mưa ban ngày và tuyết ban đêm.

**Quy tắc chống trùng.**

- Mỗi địa điểm và chuyến đi chỉ tính 1 cảnh, và chỉ lấy 1 ảnh. Với BDD100K, "chuyến đi" là tiền tố phiên (8 ký tự đầu tên tệp).
- Thêm ảnh cùng phiên vào cùng ô không làm tăng số cảnh. Ảnh dev không được chuyển sang pool để lấp ô thiếu.
- Trước khi nhận, so checksum với manifest và xem bằng mắt cạnh các ảnh cùng ô. Không dùng cụm CLIP để loại trùng, vì độ chính xác quá thấp (precision 0.052 trên pool).

**Quyền.** Ảnh BDD100K mới cùng nguồn và cùng điều khoản với pool, vẫn để `share_allowed=no`.

**Giới hạn: kết quả phụ thuộc vào cách gán nhãn.** Một số ảnh chưa thống nhất. Bảng sau cho biết số lượt cảnh thiếu nếu đổi nhãn:

| Kịch bản | Ảnh đổi nhãn | Thiếu theo ảnh | Thiếu theo cảnh |
| --- | --- | ---: | ---: |
| Nhãn hiện tại | — | 25 | 26 |
| Tuyết trên mặt đất tính là `tuyet` | 64, 125, 178, 179, 234 → `ngay_tuyet`; 79, 191 → `dem_tuyet` | 23 | 23 |
| Ảnh nghi mưa tính là `mua` | 29, 94, 96, 194 → `ngay_mua`; 183 → `dem_mua` | 21 | 22 |
| Cả hai, và 2 ảnh trong hầm là `unknown` | như trên; 159, 221 → `unknown` | 19 | 19 |

Các ảnh trong bảng này là những ca đã biết, chưa phải kết quả rà lại toàn bộ 241 ảnh. Ba ô sương, `hoanghon_mua` và `hoanghon_tuyet` thiếu như nhau ở mọi kịch bản.

### Phân tích lỗi và bước tiếp theo

**Cách kiểm.** `python scripts/04_review.py` lấy mẫu 106 cặp trong pool với seed 16, xáo thứ tự và tạo trang chấm `work/review.html`. Trang này không hiện mã phiên và không hiện CLIP có gộp hay không. Hai ảnh là gần trùng khi chụp cùng một chỗ, gần như cùng lúc và thấy cùng vật cố định (nhà, biển báo, ngã tư). Chỉ giống xe, trời tối hoặc kiểu đường thì không tính. Không chắc thì ghi `false` kèm ghi chú.

**Kết quả** (`evidence/pairs.csv`; nhãn và ghi chú từng cặp ở `work/review_labels_nguoi4.csv`):

| Nhóm | Số cặp trong pool | Số cặp kiểm | Gần trùng | Không gần trùng |
| --- | ---: | ---: | ---: | ---: |
| A. CLIP gộp, cùng phiên | 50 | 50 | 0/50 | 50/50 |
| B. CLIP gộp, khác phiên | 916 | 36 | 0/36 | 36/36 |
| C. CLIP không gộp, cùng phiên | 214 | 20 | 0/20 | 20/20 |
| **Tổng** | 1.180 | 106 | 0/106 | 106/106 |

- **Gộp sai:** 86/86 cặp đã gộp được kiểm là không gần trùng. Nhóm A được kiểm hết. Nhóm B lấy một cặp ở mỗi cụm có cặp khác phiên, nên không suy thẳng ra tỷ lệ của cả 916 cặp.
- **50 cặp mà bước gộp tính là "gộp đúng" không phải gần trùng.** Chúng chỉ đúng theo nghĩa cùng phiên thu. Vì vậy precision 0.052 ở mục Cài đặt đo mức khớp với phiên, không đo mức phát hiện ảnh gần trùng.
- **Bỏ sót:** chưa thấy ca nào trong 20 cặp nhóm C. Cặp không gộp và khác phiên không được kiểm, nên chưa kết luận được về recall.

**Ca gộp sai để demo: `img-0017` và `img-0099` (cụm `cl-2`, cặp số 92).** CLIP gộp hai ảnh này, nhưng một ảnh chụp ban đêm, một ảnh chụp ban ngày, ở hai con phố khác nhau và thuộc hai phiên khác nhau. Cả hai đều có một chiếc taxi vàng cùng kiểu ngay trước mũi xe và dải chắn bê tông bên trái. Giải thích có thể là CLIP mã hóa nội dung chính của ảnh nên vật thể nổi bật lấn át địa điểm và ánh sáng; nhóm chưa làm thí nghiệm để xác nhận. Nếu đếm mỗi cụm là một cảnh, một ảnh `dem_quang` và một ảnh `ngay_quang` sẽ bị coi là cùng một cảnh. Đây là hai ô khác nhau trong bảng độ phủ.

**Hai ca phụ.** `img-0019` và `img-0093` (`cl-0`, cặp 64): đường đêm có cọc cảnh báo và hầm chui ban ngày có tuyết. `img-0185` và `img-0134` (`cl-80`, cặp 85): ban đêm, hai cây cầu thép khác nhau.

**Giới hạn.**

- **Phiên thu không phải là một cảnh.** Cả 70/70 cặp cùng phiên đã kiểm đều ở chỗ khác nhau. Phiên `c4dbd719` (`img-0073` đêm, `img-0074` ngày) và `fe1d74f0` (`img-0167` ngày, `img-0168` đêm) còn có cả ảnh ngày lẫn ảnh đêm. Nhận định "ảnh cùng phiên chung điều kiện ánh sáng" ở mục Dữ liệu vì vậy không đúng với mọi phiên. Đếm theo phiên có thể làm số cảnh thấp hơn thực tế, nên `scene_basis` phải là `estimate`.
- **Dữ liệu gần như không có ảnh gần trùng để phát hiện.** Bản 100K chỉ có một khung hình cho mỗi video. Kết quả 0/106 phù hợp với điều này, và chưa đủ để nói CLIP kém trên dữ liệu có ảnh gần trùng thật.
- **Cách chấm.** Bùi Sỹ Tùng (Người 4) và Nguyễn Khải Hưng (Người 5) cùng chấm, nên chỉ có một bộ nhãn chung, không phải hai lần chấm độc lập. Trong 106 cặp có 36 cặp khó: 6 cặp ranh giới, 9 cặp cùng xe và cùng kiểu đường, 21 cặp quá tối nên khó thấy vật cố định.
- **Cặp ranh giới.** Nếu nới định nghĩa thành "cùng tuyến đường, cùng lúc", 6 cặp ưu tiên 1 có thể đổi sang gần trùng: 5 cặp nhóm A (24, 68, 69, 90, 101) và 1 cặp nhóm C (41). Khi đó gộp sai là 81/86 và có 1/20 ca bỏ sót. Ca demo không bị ảnh hưởng.

**Bước tiếp theo.**

1. Nhờ một người chưa xem nhãn chấm độc lập bằng `python scripts/04_review.py` (không có gợi ý), rồi đếm cặp bất đồng bằng `--compare`.
2. Chạy lại `--apply` với tệp nhãn đã thống nhất để cập nhật `evidence/pairs.csv` và bảng trên.
3. Thử lại trên dữ liệu có nhiều khung hình của cùng video (ví dụ BDD100K MOT), nơi có ảnh gần trùng thật, để đo được recall.
4. Không gộp hai ảnh khác ô điều kiện. Quy tắc này chặn được ca taxi, nhưng không sửa được các cặp khác phố trong cùng ô, như cặp 85.

### Demo và đóng góp

**Đóng góp** (tên lấy theo lịch sử commit):

| Vai trò | Thành viên | Phần đã làm |
| --- | --- | --- |
| Người 1: Dữ liệu và quyền | Bùi Thanh Tân | `scripts/01_sample.py`, `data_manifest.csv`, mục Dữ liệu và quyền sử dụng |
| Người 2: Điều kiện và chỉ tiêu | TDHung | `work/image_conditions.csv`, `scripts/02_observations.py`, `evidence/quota.csv`, `evidence/observations.csv`, kế hoạch thu bù |
| Người 3: Gộp bằng CLIP | Dương Trí Dũng | `scripts/03_group.py`, `work/clusters.csv`, `work/threshold_dev.csv`, mục Cài đặt và chạy lại |
| Người 4: Kiểm cặp và phân tích lỗi | Bùi Sỹ Tùng | `scripts/04_review.py`, `evidence/pairs.csv`, mục Phân tích lỗi |
| Người 5: Kết quả và tổng hợp | Nguyễn Khải Hưng | `scripts/05_results.py`, `submission.json`, mục Vấn đề, Đối chứng và kết quả, Demo, ghép README, cùng Người 4 chấm cặp |

**Thứ tự demo.**

1. `python scripts/02_observations.py`: bảng thiếu theo ảnh và theo phiên.
2. `python scripts/05_results.py`: so ba cách đếm và kiểm tra tính nhất quán của các tệp.
3. `python scripts/04_review.py`: mở `work/review.html` và chỉ ra ca gộp sai.

Không chạy `03_group.py` khi demo trên máy khác máy Người 3, vì nó ghi đè `work/clusters.csv` (xem mục Cài đặt).

**Ca sai để giải thích:** ca gộp sai `img-0017` và `img-0099` ở mục Phân tích lỗi.

**Bước đã demo:** [CẦN ĐIỀN: bước nào đã demo, ai trình bày]
