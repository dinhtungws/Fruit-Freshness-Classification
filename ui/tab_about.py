"""Giao diện tab Giới thiệu thông tin đề tài và hướng dẫn sử dụng."""

import gradio as gr

SVG_LEAF = (
    '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/>'
    '<path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>'
)
SVG_TARGET = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>'
)
SVG_TAGS = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/>'
    '<line x1="7" y1="7" x2="7.01" y2="7"/></svg>'
)
SVG_LIST = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/>'
    '<line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/>'
    '<line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>'
)
SVG_CHECK = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<polyline points="20 6 9 17 4 12"/></svg>'
)
SVG_X = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>'
)

ABOUT_HTML = f"""
<div class="about-banner">
  <div class="about-banner-icon">{SVG_LEAF}</div>
  <div>
    <h2>Tổng quan đề tài kiểm định chất lượng nông sản</h2>
    <p>
      Ứng dụng minh họa giải pháp tự động phát hiện và phân loại độ tươi của trái cây bằng thị giác máy tính,
      giúp hỗ trợ phân loại chất lượng sau thu hoạch nhanh chóng, đồng nhất và xuất bảng thống kê theo từng lô hàng.
    </p>
  </div>
</div>

<div class="about-grid">
  <div class="about-card">
    <div class="about-card-head">
      <div class="about-card-icon">{SVG_TARGET}</div>
      <h3>Mục tiêu đề tài</h3>
    </div>
    <p>
      Tự động nhận diện vị trí trái cây trong ảnh và phân biệt trái còn tươi với trái đã hư hỏng,
      hỗ trợ công đoạn sàng lọc chất lượng sau thu hoạch và giảm phụ thuộc vào kiểm tra thủ công.
    </p>
  </div>

  <div class="about-card">
    <div class="about-card-head">
      <div class="about-card-icon">{SVG_TAGS}</div>
      <h3>Hai lớp phân loại chất lượng</h3>
    </div>
    <p>
      Hệ thống tự động phát hiện trái cây trong ảnh và phân chia thành hai trạng thái rõ ràng
      để phục vụ công tác sàng lọc sau thu hoạch:
    </p>
    <ul>
      <li><span class="pill-fresh">fresh (Tươi)</span> — Trái cây còn tươi, đạt chất lượng.</li>
      <li><span class="pill-rotten">rotten (Hỏng)</span> — Trái cây có dấu hiệu hư hỏng, cần loại bỏ.</li>
    </ul>
  </div>

  <div class="about-card">
    <div class="about-card-head">
      <div class="about-card-icon">{SVG_LIST}</div>
      <h3>Hướng dẫn sử dụng (3 bước)</h3>
    </div>
    <ol>
      <li><strong>Chọn chế độ:</strong> Mở tab <em>Một ảnh</em> để kiểm tra từng mẫu, hoặc tab <em>Hàng loạt</em> để xử lý nhiều ảnh cùng lúc.</li>
      <li><strong>Tải ảnh &amp; chỉnh ngưỡng:</strong> Tải ảnh trái cây lên và điều chỉnh ngưỡng tin cậy nếu cần (mặc định <code>0.25</code>).</li>
      <li><strong>Xem kết quả &amp; xuất CSV:</strong> Bấm phân loại để xem khung nhận diện, thẻ kết luận, biểu đồ và tải file báo cáo CSV.</li>
    </ol>
  </div>
</div>

<div class="criteria-strip">
  <div class="criteria-box pass">
    <div class="criteria-badge-icon">{SVG_CHECK}</div>
    <div>
      <div class="criteria-title">Tiêu chí kết luận ĐẠT</div>
      <div class="criteria-desc">
        Phát hiện được ít nhất 1 trái cây trong ảnh và <strong>100% trái phát hiện thuộc lớp Tươi (fresh)</strong>, không có trái hỏng.
      </div>
    </div>
  </div>
  <div class="criteria-box fail">
    <div class="criteria-badge-icon">{SVG_X}</div>
    <div>
      <div class="criteria-title">Tiêu chí kết luận KHÔNG ĐẠT</div>
      <div class="criteria-desc">
        Có <strong>ít nhất 1 trái thuộc lớp Hỏng (rotten)</strong> xuất hiện trong ảnh, cần tách loại trước khi đóng gói hoặc tiêu thụ.
      </div>
    </div>
  </div>
</div>
"""


def build_about_tab() -> None:
    """Dựng giao diện tab Giới thiệu."""
    with gr.Tab("Giới thiệu"):
        gr.HTML(value=ABOUT_HTML)
