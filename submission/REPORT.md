# Báo cáo & Phiếu phát hành v2 · Lab Day 28 (Buổi 13)

- **MSHV:** 2A202603737
- **Họ và tên:** Lê Viết Khoa
- **Lớp (L3/L4):** L3

## 1. Dự đoán

Điền 5 dự đoán **trước khi** chạy `python run.py all` (kiểm tra bằng `python run.py check CP0`):

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Bộ nhận thức `det-v2` có độ trễ trung bình ~27 ms (nhỏ hơn ngân sách 33,3 ms ở 30 Hz). Khi phát lại theo thời gian thực trên cảnh đông người, tỷ lệ rớt khung có bằng 0 % không? | Tỷ lệ rớt khung sẽ lớn hơn 0%. Số vật thể tăng trong cảnh đông người có thể đẩy độ trễ ở p95/p99 vượt ngân sách 33,3 ms, dù trung bình chỉ khoảng 27 ms. |
| 2 | Planner `EgoMLP` chỉ đọc lịch sử tốc độ 1,5 s qua của chính robot (không nhìn vật cản) sẽ xếp hạng cao hay thấp trên sai số L2 vòng hở? Và chuyện gì xảy ra khi cho tự cầm lái vòng kín? | Vòng hở: xếp hạng cao vì ngoại suy lịch sử tốc độ 1,5 s khớp khá sát quỹ đạo mượt trong phần lớn log. Vòng kín: điểm thấp, nhiều va chạm vì mô hình thiếu thông tin về vật cản để phanh hoặc né khi gặp nguy hiểm. |
| 3 | Nếu giữ nguyên chuyển động đã ghi của xe bám đuôi trong log (phát lại không phản ứng), planner an toàn phanh sớm trước người đi bộ sẽ gặp hiện tượng gì? | Xảy ra va chạm đuôi giả. Xe bám đuôi vẫn đi theo quỹ đạo cũ và không phanh theo khi robot chủ động dừng sớm hơn người lái trong log. |
| 4 | Chạy thử 30 lượt đêm mưa không xảy ra va chạm nào (`0/30`): có đủ bằng chứng kết luận xác suất va chạm dưới 1 % ở mức tin cậy 95 % không? | Không đủ bằng chứng. Với 0 va chạm trong 30 lượt, quy tắc 3/N cho cận trên khoảng 10% (cận nhị thức chính xác một phía khoảng 9,5%). Theo quy tắc này, cần khoảng 300 lượt không va chạm để đưa cận trên xuống mức 1%. |
| 5 | Khi huấn luyện bù dữ liệu vòng kín bằng thuật toán DAgger (`PercMLP_plus`), sai số L2 vòng hở so với nhật ký người lái sẽ giảm (tốt hơn) hay tăng (kém hơn) so với `PercMLP`? | Sai số L2 vòng hở sẽ tăng. DAgger bổ sung dữ liệu sửa lỗi ở các trạng thái lệch khỏi quỹ đạo người lái trong log, giúp mô hình xử lý an toàn hơn khi tự lái nhưng có thể làm giảm độ khớp với quỹ đạo trong log. |

## 2. Phát lại nhật ký và kiểm toán lát cắt (CP1 · Chặng 1 của Phiếu phát hành)

- `incomplete_manifest` thiếu `code_commit`. Thiếu mã commit khiến người kiểm tra không xác định được phiên bản mã nguồn để tái tạo lần chạy và khoanh vùng sai khác. Lần chạy lại mẫu có sai khác lớn nhất 0,00004, trong dung sai 0,0001. Mẫu lỗi thứ tự thông điệp có sai khác lớn nhất 0,22 và 2,67% phần tử vượt dung sai.
- `det-v2` xử lý trung bình 26,37 ms mỗi khung. Có 33/300 khung vượt ngân sách 33,3 ms, tương ứng `v2_frame_drop_rate = 11%`. Độ trễ p95 là 42,10 ms và p99 là 46,83 ms.
- `day_occluded` là lát cắt trượt ngưỡng suy giảm Recall, với mức thay đổi −0,082 (−8,2 điểm phần trăm). Trong cùng phép đo, `night_rain` tăng 47,1 điểm phần trăm.

## 3. Vòng hở so với Vòng kín (CP2 · Chặng 2)

- Hạng 1 vòng hở là `EgoMLP` (`ADE` = 0,030249 m). Hạng 1 vòng kín là `PercMLP_plus` (điểm trung bình 0,965667 và tỷ lệ va chạm 0%).
- Hệ số tương quan hạng Spearman `spearman_goodness_corr` = −0,60. `EgoMLP` dự đoán tốt trên log bằng lịch sử vận tốc, nhưng khi tự điều khiển nó thiếu tín hiệu vật cản và va chạm trong 93,33% lượt. Lệnh của `PercMLP` làm robot đi vào các trạng thái khác log chuyên gia. Sai lệch tích lũy khiến mô hình gặp nhiều hơn các trạng thái áp sát mà dữ liệu huấn luyện ít bao phủ. Trên tập này, `PercMLP_plus` cũng có ADE thấp hơn `PercMLP` (0,643155 m so với 0,929563 m).

## 4. Kịch bản và Tác nhân phản ứng (CP3 · Chặng 4–5)

- Chuyển tác nhân bám đuôi từ `replay` sang `reactive` loại bỏ 60 va chạm đuôi giả. `SafeRule` có 60/60 va chạm đuôi khi xe sau phát lại cứng và 0/60 khi xe sau phản ứng.
- 90 đoạn log tự nhiên bao phủ 9/20 ô (`coverage_ratio` = 45%). 11 ô còn thiếu dữ liệu cần được bổ sung bằng kịch bản mô phỏng hoặc thu thập thêm log.
- Trên lưới cắt ngang, `PercMLP` va chạm 30/30 ô, còn `PercMLP_plus` va chạm 0/30 ô. Với `PercMLP_plus`, toàn bộ khoảng hở từ 1,4 m đến 3,4 m đều qua kiểm tra ở năm mức trễ từ 0 đến 300 ms. `results/fig_cp3_cutin_grid.png` thể hiện kết quả từng ô.

## 5. Thống kê Wilson, Oracle Substitution và Cổng phát hành (CP4–CP5 · Chặng 3, 6 và 7)

- Khoảng tin cậy Wilson 95% trên 60 kịch bản là [73,89%, 91,90%] cho `v1`, [4,66%, 20,15%] cho `v2_monolith` và [91,14%, 99,71%] cho `v2_staged_patch`. Khoảng Scene-Cluster Bootstrap 95% của `v2_staged_patch` là [95%, 100%]. Trong đối chiếu ghép cặp, 10 cặp bất đồng gồm 9 cặp chỉ bản vá đạt và 1 cặp chỉ `v1` đạt.
- Khi quan sát 0 va chạm trong 30 lượt độc lập, cận trên một phía ở mức tin cậy 95% là 9,50% theo `rule_of_three_upper_bound`.
- Oracle Substitution xác định `planner` là nút thắt lớn nhất của `v2_monolith`. Khi chỉ thay planner, tỷ lệ thành công tăng 85 điểm phần trăm, từ 10% lên 95%. Loại riêng độ trễ nhận diện cho mức tăng 21,67 điểm, còn loại riêng lỗi bỏ sót vật cản cho mức tăng 1,67 điểm.
- Lá chắn bọc `PercMLP` được tinh chỉnh trên 24 kịch bản với `shield_ttc_s = 1.1 s` và `shield_brake = 1.6 m/s²`. Trên 36 kịch bản kiểm tra tách riêng, kết quả là 0% va chạm và điểm vòng kín trung bình 0,994444.
- Quyết định trong `results/release_sheet.json` và các quy tắc bị chặn trong `results/cp5_release_gate.json`:
  - `v2_monolith` nhận `ROLLBACK`. Trượt R2 (rớt khung), R3 (suy giảm Recall), R4 (cận dưới Wilson), R5 (va chạm trên lưới) và R6 (thành công khi cộng trễ). Tỷ lệ va chạm trên lưới 100% vượt ngưỡng rollback 40%.
  - `v2_dagger_only` nhận `HOLD`. Trượt R2 vì rớt 11% khung và R3 vì Recall ở lát cắt tệ nhất giảm 8,2 điểm phần trăm.
  - `v2_staged_patch` nhận `PROMOTE` và qua cả sáu quy tắc, với cận dưới Wilson 91,14%.
  - Phương án được chọn là `v2_staged_patch` (`action = PROMOTE`).
- Ở cả ba mức trễ thêm 0, 100 và 200 ms, tỷ lệ thành công giữ nguyên ở 85% cho `v1`, 95% cho `v2` chưa vá nhận thức và 98,33% cho `v2` đã vá. Hai đường của `v2` trong phép đo này cùng dùng `PercMLP_plus`, nên phần chênh lệch đến từ cấu hình nhận thức. Mức giảm đo được của bản chưa vá là 0 điểm phần trăm. Kết quả R6 chỉ xác nhận ứng viên qua mức 200 ms trên bộ kịch bản đã thử. Cần đo thêm ở các mức trễ cao hơn để tìm giới hạn.
- B1 trong `realtime_drop_rate` đếm các khung vượt ngân sách để R2 phản ánh phần đuôi phân phối độ trễ. B2 trong `closed_loop_score` đặt điểm bằng 0 khi va chạm để tiến độ cao không làm lệch xếp hạng. B3 trong `rule_of_three_upper_bound` tính cận trên dương dù quan sát 0 va chạm. B4 trong `stress_degradation_drop` lấy tỷ lệ thành công ở 0 ms trừ tỷ lệ ở 200 ms để mức suy giảm mang dấu dương.
- Thử thách mở `safe_policy_action` giới hạn tốc độ áp sát theo khoảng hở, tuổi quan sát, độ trễ và hiệu lực phanh ước tính. Bài chấm thử công khai đạt 15/15 điểm với 0 va chạm ở cả P1 và P2. Điểm chính thức của mục này cần Release Pack E1–E5.

## 6. Đối chiếu dự đoán, giải thích và lộ trình khắc phục

1. **Rớt khung của `det-v2` — khớp dự đoán.** Tỷ lệ đo được là 11%. Cả p95 và p99 đều vượt 33,3 ms, cho thấy giá trị trung bình 26,37 ms che đi các khung xử lý chậm.
2. **Thứ hạng `EgoMLP` — khớp dự đoán.** `EgoMLP` đứng đầu vòng hở với ADE 0,030249 m. Khi tự điều khiển, mô hình va chạm ở 56/60 lượt và chỉ đạt trung bình 0,048330 điểm vì thiếu tín hiệu vật cản.
3. **Va chạm do phát lại cứng — khớp dự đoán.** `SafeRule` có 60/60 va chạm đuôi khi xe sau phát lại cứng. Khi xe sau phản ứng theo khoảng cách và tốc độ tương đối, con số giảm còn 0/60.
4. **Suy luận từ 0/30 va chạm — khớp dự đoán.** Trong trường hợp giả định này, cận trên nhị thức một phía 95% là 9,50%. Kết quả vượt ngưỡng 1% được hỏi.
5. **ADE sau DAgger — lệch dự đoán.** ADE của `PercMLP_plus` giảm còn 0,643155 m so với 0,929563 m của `PercMLP`, giảm khoảng 30,8%. Trong các cửa sổ log của tập này, học thêm cách xử lý khi áp sát đi cùng với sai số dự đoán thấp hơn. Kết quả vòng kín cũng cải thiện, với tỷ lệ va chạm giảm từ 66,67% xuống 0% trên 60 kịch bản CP2.

**Diễn giải cơ chế.** Trong chế độ phát lại cứng, xe bám đuôi giữ vận tốc cũ khi `SafeRule` phanh sớm. Nếu quy mọi va chạm đuôi đó cho planner, phép thử sẽ đánh trượt cả planner biết phanh trước vật cản. Va chạm của `PercMLP` ở lưới cắt ngang có cơ chế khác. Gia tốc phanh bị chặn ở −0,68 m/s², nên robot có thể nhận ra vật cản nhưng vẫn không giảm đủ tốc độ trước khi hết khoảng hở. `PercMLP_plus` có thể phanh tới −2,35 m/s² và đi qua toàn bộ 30 ô đã thử.

**Độ bao phủ và đối chiếu ghép cặp.** Các nhật ký tập trung ở ba dải khoảng hở lớn hơn và không có mẫu ở dải tốc độ cao nhất. Vì nhiều lượt rơi vào cùng ô, 90 đoạn chỉ phủ 9/20 ô. Trong 10 cặp bất đồng giữa `v1` và `v2_staged_patch`, 9 cặp chuyển sang đạt và 1 cặp chuyển sang trượt. Mức tăng ròng là 8/60, tương ứng 13,33 điểm phần trăm. Cặp bị suy giảm cần được xem lại riêng vì tỷ lệ trung bình không cho biết kịch bản nào mất an toàn.

**Lộ trình kiểm tra trước phát hành.** Ưu tiên bổ sung cảnh `day_occluded`, đặc biệt là vật cản xuất hiện sát góc khuất, rồi kiểm tra lại Recall trên tập tách riêng và giữ các cảnh `night_rain` trong bộ hồi quy. Bổ sung kịch bản trong 11 ô chưa phủ, nhất là khoảng hở nhỏ và tốc độ cao. Trong *shadow mode*, để `v1` giữ quyền điều khiển, chạy `v2_staged_patch` trên cùng luồng cảm biến có dấu thời gian và ghi song song lệnh đề xuất, độ trễ từng khung, lần bỏ sót vật cản và thời điểm hai planner bất đồng để phát lại. Đối chiếu với cổng đã chốt, gồm tỷ lệ rớt khung tối đa 2% và suy giảm Recall tối đa 2 điểm phần trăm. Đường cong hiện phẳng ở 0–200 ms. Mở rộng kiểm tra độ trễ truyền lệnh khi log thực tế cho thấy độ trễ đuôi tăng hoặc khi quét tới 300–400 ms bắt đầu thấy giảm thành công, nhất là ở các ca khoảng hở nhỏ.
