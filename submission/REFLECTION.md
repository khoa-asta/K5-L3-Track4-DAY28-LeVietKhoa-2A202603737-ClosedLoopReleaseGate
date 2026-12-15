# Phản tư và khai báo sử dụng AI · Lab Day 28 (Buổi 13)

## 1. Khai báo sử dụng công cụ AI

- Công cụ đã dùng: Codex (OpenAI).
- Mục đích sử dụng: Tóm tắt yêu cầu bài lab, thiết lập môi trường và chuẩn bị CP0, hướng dẫn CP1, hỗ trợ triển khai CP2–CP5, chạy kiểm thử, đối chiếu số đo và hoàn thiện báo cáo CP6.

## 2. Kiểm chứng độc lập

- Đối chiếu trực tiếp dữ liệu `latencies_v2_ms` trong `data/my_data/replay_logs.npz`, độc lập với hàm `realtime_drop_rate`, cho 33/300 khung vượt 33,3 ms, tức 11%. So với ngưỡng 2%, `v2_dagger_only` trượt R2. Lát cắt tệ nhất giảm 8,2 điểm phần trăm, vượt giới hạn 2 điểm phần trăm, nên ứng viên cũng trượt R3. Hai quy tắc bị chặn và quyết định `HOLD` khớp với `results/cp5_release_gate.json`.
- Bộ test `test_b1_realtime_drop_rate_per_frame` kiểm tra riêng tình huống trung bình 27 ms nhưng một trong bốn khung vượt ngân sách. Kiểm tra này giải thích vì sao dùng độ trễ trung bình thay cho tỷ lệ rớt khung sẽ làm sai kết luận của R2.
