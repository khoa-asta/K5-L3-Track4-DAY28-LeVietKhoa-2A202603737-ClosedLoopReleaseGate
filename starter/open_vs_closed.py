"""CP2 · Vòng hở (Open-Loop) so với Vòng kín (Closed-Loop) và hiện tượng đảo ngược bảng xếp hạng."""
from __future__ import annotations

import numpy as np


def closed_loop_score(episode: dict) -> float:
    """Tính điểm lái vòng kín của một lượt chạy theo quy tắc tiến độ nhân hệ số phạt.

    Công thức:
        - Nếu `episode["collided"]` là True: điểm bằng `0.0` (nhân hệ số 0, tuyệt đối không chỉ trừ điểm!).
        - Ngược lại:
          `score = progress * (0.7 ** stop_line_violations) * (0.8 ** near_misses) * (0.9 ** hard_brakes)`
          với `progress` trong [0, 1].

    Ví dụ: hoàn thành 90% lộ trình (`progress = 0.90`), vượt vạch dừng 1 lần (`stop_line_violations = 1`),
    không suýt va, không phanh gắt, không va chạm -> `0.90 * 0.7 = 0.63`.
    """
    if episode.get("collided", False):
        return 0.0

    prog = float(np.clip(episode.get("progress", 0.0), 0.0, 1.0))
    stop_v = int(episode.get("stop_line_violations", 0))
    near_m = int(episode.get("near_misses", 0))
    hard_b = int(episode.get("hard_brakes", 0))
    penalty = (0.7 ** stop_v) * (0.8 ** near_m) * (0.9 ** hard_b)
    return prog * penalty


def open_loop_ade(pred_trajs: np.ndarray, gt_trajs: np.ndarray) -> float:
    """Tính sai số dịch chuyển trung bình vòng hở (L2 / ADE) qua N cửa sổ và H mốc thời gian (1, 2, 3 s).

    Với quỹ đạo dọc 1 chiều (N, H), khoảng cách L2 tại mỗi mốc h chính là `|pred[i, h] - gt[i, h]|`
    (nếu đầu vào 2 chiều (N, H, 2) thì là chuẩn Euclid dọc trục cuối). Hàm hỗ trợ cả (N, H) và (N, H, D).
    """
    pred = np.asarray(pred_trajs, dtype=float)
    gt = np.asarray(gt_trajs, dtype=float)
    if pred.shape != gt.shape or pred.ndim not in (2, 3):
        raise ValueError("Quỹ đạo phải cùng kích thước (N, H) hoặc (N, H, D)")

    error = pred - gt
    distances = np.abs(error) if error.ndim == 2 else np.linalg.norm(error, axis=-1)
    return float(distances.mean()) if distances.size else 0.0


def _average_ranks(values: np.ndarray) -> np.ndarray:
    """Gán hạng 1..K theo giá trị tăng dần (xử lý giá trị trùng bằng hạng trung bình)."""
    n = len(values)
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(values[order[j + 1]] - values[order[i]]) <= 1e-12:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        ranks[order[i : j + 1]] = avg_r
        i = j + 1
    return ranks


def rank_reversal_summary(
    open_loop_l2: dict[str, float],
    closed_loop_scores: dict[str, float],
) -> dict:
    """Đối chiếu bảng xếp hạng vòng hở (L2 nhỏ nhất = hạng 1) với vòng kín (điểm lớn nhất = hạng 1).

    Trả về dict:
        - "open_loop_ranking"   : danh sách tên planner từ tốt nhất đến tệ nhất theo vòng hở (L2 tăng dần).
        - "closed_loop_ranking" : danh sách tên planner từ tốt nhất đến tệ nhất theo vòng kín (score giảm dần).
        - "open_loop_winner"    : phần tử đầu của open_loop_ranking.
        - "closed_loop_winner"  : phần tử đầu của closed_loop_ranking.
        - "winner_reversed"     : bool (`open_loop_winner != closed_loop_winner`).
        - "spearman_goodness_corr" : tương quan hạng Spearman trong [-1, 1] giữa độ tốt vòng hở (hạng 1 tốt nhất)
                                     và độ tốt vòng kín (hạng 1 tốt nhất). Giá trị âm hoặc gần 0 cho thấy hai bảng lệch nhau!
    """
    names = sorted(open_loop_l2.keys() & closed_loop_scores.keys())
    open_ranking = sorted(names, key=open_loop_l2.__getitem__)
    closed_ranking = sorted(names, key=closed_loop_scores.__getitem__, reverse=True)
    open_winner = open_ranking[0] if names else None
    closed_winner = closed_ranking[0] if names else None

    # Dùng cùng thứ tự planner cho hai dãy hạng. Cả hai đều có hạng 1 tốt nhất.
    open_ranks = _average_ranks(np.array([open_loop_l2[name] for name in names]))
    closed_ranks = _average_ranks(np.array([-closed_loop_scores[name] for name in names]))
    correlation = 0.0
    if len(names) > 1 and np.ptp(open_ranks) > 0 and np.ptp(closed_ranks) > 0:
        correlation = float(np.clip(np.corrcoef(open_ranks, closed_ranks)[0, 1], -1.0, 1.0))

    return {
        "open_loop_ranking": open_ranking,
        "closed_loop_ranking": closed_ranking,
        "open_loop_winner": open_winner,
        "closed_loop_winner": closed_winner,
        "winner_reversed": open_winner != closed_winner,
        "spearman_goodness_corr": correlation,
    }
