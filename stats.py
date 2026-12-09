"""Tính toán thống kê, xuất bảng/CSV và tạo biểu đồ kết quả."""

from pathlib import Path
import tempfile

import matplotlib
from matplotlib.figure import Figure
import pandas as pd

from config import BATCH_TABLE_HEADERS, SINGLE_TABLE_HEADERS

matplotlib.use("Agg")


def build_single_table(detections: list[dict]) -> pd.DataFrame:
    """Tạo DataFrame chi tiết cho tab Một ảnh."""
    rows = [
        {
            "Loại": item["label"],
            "Tình trạng": item["status"],
            "Độ tin cậy (%)": f"{item['confidence'] * 100:.1f}%",
        }
        for item in detections
    ]
    return pd.DataFrame(rows, columns=SINGLE_TABLE_HEADERS)


def summarize_batch(batch_records: list[dict]) -> dict:
    """Tổng hợp số liệu và bảng kết quả cho nhiều ảnh."""
    total_fresh = 0
    total_rotten = 0
    passed_images = 0
    summary_rows = []

    for rec in batch_records:
        res = rec["result"]
        total_fresh += res["fresh_count"]
        total_rotten += res["rotten_count"]
        if res["verdict"] == "ĐẠT":
            passed_images += 1

        fresh_rate = (res["fresh_count"] / res["total"] * 100.0) if res["total"] > 0 else 0.0
        summary_rows.append(
            {
                "Tên ảnh": rec["filename"],
                "Số trái tươi": res["fresh_count"],
                "Số trái hỏng": res["rotten_count"],
                "Tổng phát hiện": res["total"],
                "Tỷ lệ tươi (%)": round(fresh_rate, 1),
                "Kết luận": res["verdict"],
                "Thời gian (ms)": round(res["elapsed_ms"], 1),
            }
        )

    df = pd.DataFrame(summary_rows, columns=BATCH_TABLE_HEADERS)
    total_images = len(batch_records)
    total_fruits = total_fresh + total_rotten
    overall_fresh_rate = (total_fresh / total_fruits * 100.0) if total_fruits > 0 else 0.0
    passed_rate = (passed_images / total_images * 100.0) if total_images > 0 else 0.0

    return {
        "df": df,
        "total_images": total_images,
        "total_fresh": total_fresh,
        "total_rotten": total_rotten,
        "total_fruits": total_fruits,
        "overall_fresh_rate": overall_fresh_rate,
        "passed_images": passed_images,
        "passed_rate": passed_rate,
    }


def export_batch_csv(df: pd.DataFrame) -> str:
    """Xuất bảng kết quả ra CSV mã hóa utf-8-sig để Excel đọc đúng tiếng Việt."""
    csv_path = Path(tempfile.gettempdir()) / "ket_qua_phan_loai_trai_cay.csv"
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    return str(csv_path)


def create_batch_chart(total_fresh: int, total_rotten: int) -> Figure:
    """Tạo biểu đồ cột so sánh số trái Tươi (xanh) và Hỏng (đỏ)."""
    fig = Figure(figsize=(5.2, 3.6), dpi=120, facecolor="#ffffff")
    ax = fig.add_subplot(111)
    ax.set_facecolor("#f8fafc")

    total = total_fresh + total_rotten
    categories = ["Tươi", "Hỏng"]
    counts = [total_fresh, total_rotten]
    colors = ["#16a34a", "#dc2626"]

    bars = ax.bar(categories, counts, color=colors, width=0.48, edgecolor="none", zorder=3)
    ax.grid(axis="y", linestyle="--", alpha=0.45, color="#cbd5e1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")

    max_val = max(counts) if counts else 0
    ax.set_ylim(0, max(3, int(max_val * 1.25) + 1))
    ax.set_ylabel("Số lượng trái", fontsize=10, color="#334155")
    ax.set_title("Thống kê Tươi / Hỏng", fontsize=12, fontweight="bold", color="#0f172a", pad=12)
    ax.tick_params(colors="#334155", labelsize=10)

    for bar, count in zip(bars, counts):
        pct = (count / total * 100.0) if total > 0 else 0.0
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + max(0.08, max_val * 0.03),
            f"{count} ({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color="#0f172a",
        )

    if total == 0:
        ax.text(
            0.5,
            0.5,
            "Chưa có đối tượng nào được phát hiện",
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=10,
            color="#64748b",
        )

    fig.tight_layout()
    return fig
