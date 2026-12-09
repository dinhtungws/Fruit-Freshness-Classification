"""Logic trợ lý AI hỏi đáp, tư vấn bảo quản trái cây và khảo sát thị trường."""

from datetime import datetime
import json
import os
import re
import threading
import unicodedata
import urllib.request

import matplotlib
from matplotlib.figure import Figure
import pandas as pd

from config import SURVEY_CSV_PATH, SURVEY_HEADERS

matplotlib.use("Agg")

_SURVEY_LOCK = threading.Lock()

WELCOME_MESSAGE = (
    "Xin chào! Tôi là **Trợ lý AgroFresh AI** 🍃.\n\n"
    "Tôi có thể giúp bạn:\n"
    "1. **Hỏi đáp & Tư vấn:** Cách nhận biết trái cây tươi/hỏng, bảo quản sau thu hoạch, cách dùng hệ thống phân loại.\n"
    "2. **Khảo sát thị trường:** Thu thập nhu cầu thực tế của nhà vườn, thương lái, cửa hàng và người tiêu dùng.\n\n"
    "Bạn có thể gõ câu hỏi bên dưới, chọn câu hỏi gợi ý, hoặc bấm **📋 Bắt đầu khảo sát thị trường**!"
)

SURVEY_ROLE_MAP = {
    "1": "Nông dân / Nhà vườn",
    "2": "Thương lái / Vựa thu mua",
    "3": "Cửa hàng / Siêu thị",
    "4": "Người tiêu dùng",
    "5": "Sinh viên / Nghiên cứu",
}

SURVEY_PAIN_MAP = {
    "1": "Tốn thời gian & nhân công",
    "2": "Đánh giá cảm tính không đều",
    "3": "Khó phát hiện hỏng sớm",
    "4": "Khó thống kê tỷ lệ đạt/hỏng",
}

SURVEY_QUESTIONS = [
    (
        "📋 **Khảo sát thị trường (Câu 1/5):**\n"
        "Bạn thuộc nhóm đối tượng nào?\n"
        "- `1.` Nông dân / Nhà vườn\n"
        "- `2.` Thương lái / Vựa thu mua\n"
        "- `3.` Cửa hàng / Siêu thị\n"
        "- `4.` Người tiêu dùng\n"
        "- `5.` Sinh viên / Nghiên cứu\n\n"
        "*(Gõ số `1–5` hoặc nhập tên vai trò của bạn; gõ `hủy` để dừng khảo sát.)*"
    ),
    (
        "🍎 **Câu 2/5:**\n"
        "Loại trái cây nào bạn quan tâm kiểm định chất lượng nhất?\n"
        "*(Ví dụ: Táo, Chuối, Nho, Xoài, Cà chua, hoặc Tất cả các loại)*"
    ),
    (
        "⚙️ **Câu 3/5:**\n"
        "Khó khăn lớn nhất khi phân loại trái cây thủ công hiện nay là gì?\n"
        "- `1.` Tốn thời gian & nhân công\n"
        "- `2.` Đánh giá cảm tính, không đồng đều\n"
        "- `3.` Khó phát hiện quả hỏng sớm gây lây lan\n"
        "- `4.` Khó thống kê tỷ lệ đạt/hỏng theo lô\n\n"
        "*(Gõ số `1–4` hoặc nhập ý kiến riêng của bạn.)*"
    ),
    (
        "⭐ **Câu 4/5:**\n"
        "Nếu có công cụ phân loại Tươi/Hỏng tự động và xuất báo cáo như trang web này, "
        "mức độ sẵn sàng sử dụng của bạn từ **1 đến 5** là bao nhiêu?\n"
        "*(1 = Chưa cần thiết · 3 = Cân nhắc · 5 = Rất sẵn sàng sử dụng)*"
    ),
    (
        "💬 **Câu 5/5:**\n"
        "Bạn mong muốn mức chi phí (ví dụ: miễn phí, theo tháng, theo thiết bị) "
        "hoặc tính năng bổ sung nào cho hệ thống?\n"
        "*(Nhập góp ý của bạn hoặc gõ `Không` để hoàn tất.)*"
    ),
]


def _normalize_text(text: str) -> str:
    """Chuyển chữ tiếng Việt về dạng thường không dấu để khớp từ khóa linh hoạt."""
    s = text.lower().replace("đ", "d")
    s = unicodedata.normalize("NFD", s)
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")


def _try_gemini_reply(user_msg: str) -> str | None:
    """Nếu có GEMINI_API_KEY trong môi trường, gọi Gemini Flash để trả lời tự nhiên."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    system_prompt = (
        "Bạn là Trợ lý AgroFresh AI trên website Phân loại độ tươi của trái cây sau thu hoạch. "
        "Trả lời ngắn gọn, thân thiện, thực tế bằng tiếng Việt về phân loại trái cây tươi/hỏng, "
        "cách bảo quản sau thu hoạch, hướng dẫn dùng web (tab Một ảnh, Hàng loạt, ngưỡng 0.25, xuất CSV) "
        "hoặc tư vấn khảo sát thị trường. Không bịa số liệu kiểm định."
    )
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key}"
    )
    payload = {
        "contents": [
            {"role": "user", "parts": [{"text": f"{system_prompt}\n\nNgười dùng: {user_msg}"}]}
        ]
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        return None


def answer_question(message: str) -> str:
    """Trả lời hỏi đáp & tư vấn từ cơ sở tri thức nông sản (hoặc Gemini nếu có API key)."""
    llm_ans = _try_gemini_reply(message)
    if llm_ans:
        return llm_ans

    norm = _normalize_text(message)

    if any(k in norm for k in ["xin chao", "hello", "hi ", "chao ban", "chao"]):
        return (
            "Chào bạn! 👋 Tôi là **Trợ lý AgroFresh AI**. Bạn cần tư vấn về **bảo quản trái cây**, "
            "**cách sử dụng hệ thống phân loại**, hay muốn **tham gia khảo sát thị trường**?"
        )

    if any(k in norm for k in ["huong dan", "cach dung", "su dung", "mot anh", "hang loat", "csv", "excel"]):
        return (
            "**Hướng dẫn sử dụng trang web nhanh (3 bước):**\n"
            "1. **Tab Một ảnh:** Tải lên 1 ảnh trái cây → bấm **Phân loại** để xem khung xanh (`Tươi`), "
            "khung đỏ (`Hỏng`), kết luận **ĐẠT / KHÔNG ĐẠT** và thời gian xử lý.\n"
            "2. **Tab Hàng loạt:** Tải nhiều ảnh cùng lúc → xem thư viện ảnh, biểu đồ Tươi/Hỏng và bấm **Tải kết quả CSV (Excel)**.\n"
            "3. **Tab Trợ lý & Khảo sát:** Hỏi đáp tư vấn hoặc bấm **📋 Bắt đầu khảo sát thị trường** để đóng góp ý kiến."
        )

    if any(k in norm for k in ["nguong", "confidence", "0.25", "do tin cay"]):
        return (
            "**Tư vấn chỉnh Ngưỡng tin cậy (Confidence):**\n"
            "- Mặc định hệ thống để **`0.25`**: cân bằng tốt giữa độ nhạy và độ chính xác.\n"
            "- Nếu ảnh chụp **chưa phát hiện được quả** (bị mờ/xa/thiếu sáng): thử giảm xuống **`0.15 – 0.20`**.\n"
            "- Nếu hệ thống **bắt nhầm chi tiết nền**: tăng lên **`0.35 – 0.50`** để chỉ giữ lại các quả chắc chắn nhất."
        )

    if any(k in norm for k in ["dat", "khong dat", "tieu chuan", "ket luan"]):
        return (
            "**Tiêu chuẩn đánh giá ĐẠT / KHÔNG ĐẠT sau thu hoạch:**\n"
            "- **✅ ĐẠT:** Phát hiện được trái cây và **100% trái đều ở trạng thái Tươi (`fresh`)**.\n"
            "- **❌ KHÔNG ĐẠT:** Có **ít nhất 1 trái Hỏng (`rotten`)** trong ảnh. Cần tách loại quả hỏng ngay để tránh nấm mốc và khí ethylene làm hỏng lây sang các quả còn tươi."
        )

    if any(k in norm for k in ["tao", "apple"]):
        return (
            "**Tư vấn phân loại & bảo quản Táo:**\n"
            "- **Dấu hiệu hỏng:** Vết thâm mềm nhũn, đốm nâu đen lan rộng, nhăn vỏ hoặc mốc trắng ở cuống/lỗ hổng.\n"
            "- **Bảo quản:** Giữ ở **0–4°C**, độ ẩm **90–95%**, tách riêng táo bị dập vì táo tiết nhiều khí ethylene làm chín/hỏng nhanh các loại quả khác."
        )

    if any(k in norm for k in ["chuoi", "banana"]):
        return (
            "**Tư vấn phân loại & bảo quản Chuối:**\n"
            "- **Lưu ý nhận diện:** Chuối chín có đốm tàn nhang nhỏ vẫn có thể đạt, nhưng khi vỏ **thâm đen mảng lớn, chảy nước hoặc mềm nhũn** sẽ xếp loại **Hỏng**.\n"
            "- **Bảo quản:** Để nơi thoáng mát **13–15°C** (tránh bỏ tủ lạnh quá sớm làm thâm đen vỏ), bọc cuống chuối để chậm chín."
        )

    if any(k in norm for k in ["nho", "grape"]):
        return (
            "**Tư vấn phân loại & bảo quản Nho:**\n"
            "- **Dấu hiệu hỏng:** Quả rụng cuống, mềm nhũn, nứt vỏ hoặc xuất hiện mốc xám/trắng quanh chùm.\n"
            "- **Bảo quản:** Không rửa trước khi cất; cắt bỏ quả hỏng ngay khỏi chùm và bảo quản lạnh **0–2°C** trong hộp thoáng khí."
        )

    if any(k in norm for k in ["xoai", "mango"]):
        return (
            "**Tư vấn phân loại & bảo quản Xoài:**\n"
            "- **Dấu hiệu hỏng:** Đốm đen thâm sâu ở phần cuống/thân, mềm nhũn có mùi chua hoặc chảy nhựa.\n"
            "- **Bảo quản:** Xoài xanh để **18–22°C** cho chín đều; xoài đã chín bảo quản **10–13°C**, tránh va đập cơ học khi đóng sọt."
        )

    if any(k in norm for k in ["ca chua", "tomato"]):
        return (
            "**Tư vấn phân loại & bảo quản Cà chua:**\n"
            "- **Dấu hiệu hỏng:** Vết nứt chảy nước, thâm đen lõm bề mặt hoặc mốc trắng.\n"
            "- **Bảo quản:** Để nơi khô thoáng **12–15°C** với cà chua vừa chín tới; tách riêng quả nứt vỏ ngay để không làm úng cả khay."
        )

    if any(k in norm for k in ["bao quan", "tuoi", "hong", "sau thu hoach", "tu van"]):
        return (
            "**Nguyên tắc vàng bảo quản nông sản sau thu hoạch:**\n"
            "1. **Sàng lọc sớm:** Loại bỏ ngay trái dập, nứt, mốc (`KHÔNG ĐẠT`) trước khi đóng thùng.\n"
            "2. **Phân nhóm độ chín:** Không xếp chung trái quá chín (nhiều ethylene) với trái còn xanh.\n"
            "3. **Kiểm soát nhiệt độ & ẩm độ:** Giữ khô ráo, tránh nắng trực tiếp và xếp sọt có khe thoáng khí.\n\n"
            "Bạn muốn hỏi riêng cho loại quả nào (táo, chuối, nho, xoài, cà chua)?"
        )

    if any(k in norm for k in ["khao sat", "thi truong", "gop y", "danh gia"]):
        return (
            "Để tham gia đóng góp ý kiến, bạn hãy bấm nút **📋 Bắt đầu khảo sát thị trường** ngay bên dưới "
            "hoặc gõ `bat dau khao sat` — chỉ gồm **5 câu ngắn gọn** và kết quả sẽ hiển thị trực tiếp ở bảng thống kê bên phải!"
        )

    return (
        "Tôi đã ghi nhận câu hỏi của bạn. Hiện tại tôi hỗ trợ tốt nhất các chủ đề:\n"
        "- **Tư vấn bảo quản & nhận biết tươi/hỏng:** táo, chuối, nho, xoài, cà chua.\n"
        "- **Hướng dẫn hệ thống:** cách dùng tab Một ảnh / Hàng loạt, chỉnh ngưỡng tin cậy `0.25`, tải CSV.\n"
        "- **Khảo sát thị trường:** bấm **📋 Bắt đầu khảo sát thị trường** để trả lời 5 câu nhanh.\n\n"
        "Bạn hãy thử hỏi cụ thể hơn hoặc chọn một nút gợi ý bên dưới nhé!"
    )


def load_survey_df() -> pd.DataFrame:
    """Đọc dữ liệu khảo sát thị trường từ CSV (trả về bảng rỗng nếu chưa có dữ liệu)."""
    if not SURVEY_CSV_PATH.exists():
        return pd.DataFrame(columns=SURVEY_HEADERS)
    try:
        df = pd.read_csv(SURVEY_CSV_PATH, encoding="utf-8-sig")
        for col in SURVEY_HEADERS:
            if col not in df.columns:
                df[col] = ""
        return df[SURVEY_HEADERS]
    except Exception:
        return pd.DataFrame(columns=SURVEY_HEADERS)


def save_survey_response(answers: dict) -> None:
    """Lưu một phiếu khảo sát mới vào file CSV utf-8-sig."""
    SURVEY_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "Thời gian": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Đối tượng": answers.get("role", ""),
        "Loại trái cây quan tâm": answers.get("fruit", ""),
        "Khó khăn hiện tại": answers.get("pain", ""),
        "Mức sẵn sàng (1-5)": int(answers.get("readiness", 5)),
        "Góp ý / Chi phí mong muốn": answers.get("feedback", ""),
    }
    with _SURVEY_LOCK:
        df = load_survey_df()
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
        df.to_csv(SURVEY_CSV_PATH, index=False, encoding="utf-8-sig")


def summarize_survey(df: pd.DataFrame) -> dict:
    """Tổng hợp KPI khảo sát thị trường từ dữ liệu thật."""
    total = len(df)
    if total == 0:
        return {
            "total": 0,
            "avg_readiness": 0.0,
            "top_role": "Chưa có",
            "top_fruit": "Chưa có",
        }
    scores = pd.to_numeric(df["Mức sẵn sàng (1-5)"], errors="coerce").dropna()
    avg_readiness = float(scores.mean()) if len(scores) > 0 else 0.0
    top_role = str(df["Đối tượng"].mode().iloc[0]) if not df["Đối tượng"].dropna().empty else "—"
    top_fruit = (
        str(df["Loại trái cây quan tâm"].mode().iloc[0])
        if not df["Loại trái cây quan tâm"].dropna().empty
        else "—"
    )
    return {
        "total": total,
        "avg_readiness": avg_readiness,
        "top_role": top_role,
        "top_fruit": top_fruit,
    }


def create_survey_chart(df: pd.DataFrame) -> Figure:
    """Vẽ biểu đồ thống kê đối tượng tham gia khảo sát thị trường."""
    fig = Figure(figsize=(5.0, 3.2), dpi=120, facecolor="#ffffff")
    ax = fig.add_subplot(111)
    ax.set_facecolor("#f8fafc")

    if df.empty:
        ax.text(
            0.5,
            0.5,
            "Chưa có phiếu khảo sát nào.\nHãy bấm 'Bắt đầu khảo sát' để đóng góp!",
            ha="center",
            va="center",
            fontsize=9.5,
            color="#64748b",
            transform=ax.transAxes,
        )
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        fig.tight_layout()
        return fig

    counts = df["Đối tượng"].astype(str).value_counts().head(5)
    labels = [lbl[:18] + "…" if len(lbl) > 19 else lbl for lbl in counts.index.tolist()]
    values = counts.values.tolist()

    bars = ax.barh(labels[::-1], values[::-1], color="#1ca239", height=0.55, zorder=3)
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#cbd5e1", zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.set_xlabel("Số phiếu", fontsize=9, color="#334155")
    ax.set_title("Phân bố đối tượng khảo sát", fontsize=10.5, fontweight="bold", color="#0f172a", pad=8)
    ax.set_xlim(0, max(values) + 1)

    for bar, val in zip(bars, values[::-1]):
        ax.text(
            bar.get_width() + 0.08,
            bar.get_y() + bar.get_height() / 2.0,
            str(val),
            va="center",
            ha="left",
            fontsize=9,
            fontweight="bold",
            color="#0f172a",
        )

    fig.tight_layout()
    return fig


def _parse_readiness(text: str) -> int | None:
    m = re.search(r"[1-5]", text)
    if m:
        return int(m.group(0))
    return None


def start_survey(history: list[dict], state: dict) -> tuple[list[dict], dict]:
    """Khởi động quy trình 5 câu hỏi khảo sát thị trường trong chatbot."""
    new_history = list(history or [])
    new_state = {"active": True, "step": 0, "answers": {}}
    new_history.append({"role": "user", "content": "Tôi muốn tham gia khảo sát thị trường."})
    new_history.append({"role": "assistant", "content": SURVEY_QUESTIONS[0]})
    return new_history, new_state


def process_chat_message(user_message: str, history: list[dict], state: dict) -> tuple[list[dict], dict]:
    """Xử lý tin nhắn người dùng (chế độ hỏi đáp hoặc đang làm khảo sát)."""
    text = (user_message or "").strip()
    if not text:
        return history or [], state or {"active": False, "step": 0, "answers": {}}

    new_history = list(history or [])
    new_state = dict(state or {"active": False, "step": 0, "answers": {}})
    new_history.append({"role": "user", "content": text})

    norm = _normalize_text(text)

    if new_state.get("active"):
        if norm in {"huy", "thoat", "cancel", "dung"}:
            new_state = {"active": False, "step": 0, "answers": {}}
            new_history.append(
                {
                    "role": "assistant",
                    "content": "Đã hủy phiên khảo sát. Bạn có thể hỏi đáp hoặc bấm **📋 Bắt đầu khảo sát thị trường** bất cứ lúc nào!",
                }
            )
            return new_history, new_state

        step = int(new_state.get("step", 0))
        answers = dict(new_state.get("answers", {}))

        if step == 0:
            answers["role"] = SURVEY_ROLE_MAP.get(text.strip(), text)
            new_state = {"active": True, "step": 1, "answers": answers}
            new_history.append({"role": "assistant", "content": SURVEY_QUESTIONS[1]})
        elif step == 1:
            answers["fruit"] = text
            new_state = {"active": True, "step": 2, "answers": answers}
            new_history.append({"role": "assistant", "content": SURVEY_QUESTIONS[2]})
        elif step == 2:
            answers["pain"] = SURVEY_PAIN_MAP.get(text.strip(), text)
            new_state = {"active": True, "step": 3, "answers": answers}
            new_history.append({"role": "assistant", "content": SURVEY_QUESTIONS[3]})
        elif step == 3:
            score = _parse_readiness(text)
            if score is None:
                new_history.append(
                    {
                        "role": "assistant",
                        "content": "Vui lòng nhập một số từ **1 đến 5** cho mức độ sẵn sàng sử dụng (ví dụ: `5`).",
                    }
                )
                return new_history, new_state
            answers["readiness"] = score
            new_state = {"active": True, "step": 4, "answers": answers}
            new_history.append({"role": "assistant", "content": SURVEY_QUESTIONS[4]})
        else:
            answers["feedback"] = text
            save_survey_response(answers)
            new_state = {"active": False, "step": 0, "answers": {}}
            new_history.append(
                {
                    "role": "assistant",
                    "content": (
                        "✅ **Cảm ơn bạn đã hoàn thành khảo sát thị trường!**\n\n"
                        f"- **Đối tượng:** {answers['role']}\n"
                        f"- **Trái cây quan tâm:** {answers['fruit']}\n"
                        f"- **Khó khăn:** {answers['pain']}\n"
                        f"- **Mức sẵn sàng:** {answers['readiness']}/5\n"
                        f"- **Góp ý:** {answers['feedback']}\n\n"
                        "Dữ liệu đã được lưu và cập nhật ngay vào bảng thống kê bên phải."
                    ),
                }
            )
        return new_history, new_state

    if any(k in norm for k in ["bat dau khao sat", "lam khao sat"]):
        new_state = {"active": True, "step": 0, "answers": {}}
        new_history.append({"role": "assistant", "content": SURVEY_QUESTIONS[0]})
        return new_history, new_state

    reply = answer_question(text)
    new_history.append({"role": "assistant", "content": reply})
    return new_history, new_state
