"""Điểm vào chính của ứng dụng web phân loại độ tươi trái cây."""

import os

import gradio as gr

from config import APP_SUBTITLE, APP_TITLE, SERVER_HOST, SERVER_PORT
from detector import warmup_model
from ui import (
    build_about_tab,
    build_batch_tab,
    build_chatbot_tab,
    build_floating_leaf_chat,
    build_single_tab,
    build_theme,
    load_asset_data_uri,
    load_css,
)

SVG_LEAF = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/>'
    '<path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>'
)
SVG_CHECK = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>'
)
SVG_UPLOAD = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/>'
    '<line x1="12" y1="3" x2="12" y2="15"/></svg>'
)
SVG_SCAN = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/>'
    '<path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/>'
    '<circle cx="12" cy="12" r="3"/></svg>'
)
SVG_CHART = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/>'
    '<line x1="6" y1="20" x2="6" y2="14"/></svg>'
)
SVG_CHAT = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>'
)
SVG_LAYERS = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/>'
    '<polyline points="2 12 12 17 22 12"/></svg>'
)
SVG_ARROW_DOWN = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="12" y1="5" x2="12" y2="19"/><polyline points="19 12 12 19 5 12"/></svg>'
)
SVG_CHEVRON_L = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<polyline points="15 18 9 12 15 6"/></svg>'
)
SVG_CHEVRON_R = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<polyline points="9 18 15 12 9 6"/></svg>'
)


def build_top_sections() -> str:
    """Tạo Hero Carousel đa banner, thanh menu kính mờ, dải marquee, khối giới thiệu và quy trình 4 bước."""
    hero_1_uri = load_asset_data_uri("hero_banner.jpg")
    hero_2_uri = load_asset_data_uri("hero_banner_2.jpg")
    hero_3_uri = load_asset_data_uri("hero_banner_3.jpg")
    intro_uri = load_asset_data_uri("intro_fruit.jpg")
    card_fresh_uri = load_asset_data_uri("card_fresh.jpg")
    card_quality_uri = load_asset_data_uri("card_quality.jpg")

    marquee_items = (
        f'<span class="marquee-item">{SVG_LEAF} Nhận diện Tươi / Hỏng tự động</span><span class="marquee-sep"></span>'
        f'<span class="marquee-item">{SVG_SCAN} Phân tích ảnh nhanh chóng, ổn định</span><span class="marquee-sep"></span>'
        f'<span class="marquee-item">{SVG_CHECK} Kết luận ĐẠT / KHÔNG ĐẠT tức thì</span><span class="marquee-sep"></span>'
        f'<span class="marquee-item">{SVG_CHART} Biểu đồ thống kê &amp; Xuất báo cáo Excel CSV</span><span class="marquee-sep"></span>'
        f'<span class="marquee-item">{SVG_CHAT} Trợ lý hỏi đáp &amp; Khảo sát thị trường trực tiếp</span><span class="marquee-sep"></span>'
    )

    return f"""
<section id="top-hero" class="site-hero">
  <div class="site-navbar-wrap">
    <nav class="site-navbar" aria-label="Điều hướng chính">
      <div class="nav-brand" data-scroll-top="true">
        <div class="nav-brand-badge">{SVG_LEAF}</div>
        <div>
          <div class="nav-brand-title">AgroFresh AI</div>
          <div class="nav-brand-sub">Chất lượng · Tươi xanh</div>
        </div>
      </div>
      <div class="nav-links">
        <button type="button" class="nav-link-btn" data-scroll-top="true">Trang Chủ</button>
        <button type="button" class="nav-link-btn" data-nav-tab="0">Một Ảnh</button>
        <button type="button" class="nav-link-btn" data-nav-tab="1">Hàng Loạt</button>
        <button type="button" class="nav-link-btn" data-nav-tab="2">Giới Thiệu</button>
        <button type="button" class="nav-link-btn" data-nav-tab="3">Trợ Lý &amp; Khảo Sát</button>
        <button type="button" class="nav-link-btn nav-link-cta" data-nav-tab="0">Kiểm Định Ngay</button>
      </div>
    </nav>
  </div>

  <div id="hero-stage" class="hero-slides-stage">
    <div class="hero-slide is-active" data-slide-idx="0">
      <div class="hero-slide-bg" style="background-image: url('{hero_1_uri}');"></div>
      <div class="site-hero-overlay"></div>
      <div class="hero-center-wrap">
        <div class="hero-frame-box">
          <div class="hero-frame-tag">Giải pháp kiểm định nông sản thông minh</div>
          <h1 class="hero-frame-title">{APP_TITLE}</h1>
          <p class="hero-frame-sub">{APP_SUBTITLE}</p>
        </div>
        <button type="button" class="hero-quick-cta" data-nav-tab="0">
          <span>Trải nghiệm kiểm định ngay</span>{SVG_ARROW_DOWN}
        </button>
      </div>
    </div>

    <div class="hero-slide" data-slide-idx="1">
      <div class="hero-slide-bg" style="background-image: url('{hero_2_uri}');"></div>
      <div class="site-hero-overlay"></div>
      <div class="hero-center-wrap">
        <div class="hero-frame-box">
          <div class="hero-frame-tag">Nhận diện trực quan hai trạng thái</div>
          <div class="hero-frame-title">Tươi (Fresh) &amp; Hỏng (Rotten)</div>
          <p class="hero-frame-sub">Khoanh vùng khung xanh / đỏ kèm phần trăm độ tin cậy tiếng Việt</p>
        </div>
        <button type="button" class="hero-quick-cta" data-nav-tab="0">
          <span>Kiểm tra một ảnh</span>{SVG_ARROW_DOWN}
        </button>
      </div>
    </div>

    <div class="hero-slide" data-slide-idx="2">
      <div class="hero-slide-bg" style="background-image: url('{hero_3_uri}');"></div>
      <div class="site-hero-overlay"></div>
      <div class="hero-center-wrap">
        <div class="hero-frame-box">
          <div class="hero-frame-tag">Tối ưu cho khâu đóng gói sau thu hoạch</div>
          <div class="hero-frame-title">Phân Loại Hàng Loạt Theo Lô</div>
          <p class="hero-frame-sub">Thư viện ảnh · Biểu đồ tỷ lệ · Xuất báo cáo CSV cho Excel</p>
        </div>
        <button type="button" class="hero-quick-cta" data-nav-tab="1">
          <span>Thử phân loại theo lô</span>{SVG_ARROW_DOWN}
        </button>
      </div>
    </div>
  </div>

  <button type="button" class="hero-arrow hero-prev" data-hero-step="-1" aria-label="Banner trước">{SVG_CHEVRON_L}</button>
  <button type="button" class="hero-arrow hero-next" data-hero-step="1" aria-label="Banner tiếp">{SVG_CHEVRON_R}</button>

  <div class="hero-dots" aria-label="Chọn banner">
    <button type="button" class="hero-dot active" data-hero-dot="0" aria-label="Banner 1"></button>
    <button type="button" class="hero-dot" data-hero-dot="1" aria-label="Banner 2"></button>
    <button type="button" class="hero-dot" data-hero-dot="2" aria-label="Banner 3"></button>
  </div>

  <svg class="hero-wave" viewBox="0 0 1440 54" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0,22 C360,58 1080,-8 1440,28 L1440,54 L0,54 Z" fill="#0d331d"></path>
  </svg>
</section>

<div class="marquee-strip" aria-label="Điểm nổi bật của hệ thống">
  <div class="marquee-track">
    {marquee_items}{marquee_items}
  </div>
</div>

<section class="editorial-section">
  <div class="editorial-inner">
    <div class="editorial-photo-col reveal-on-scroll">
      <div class="editorial-photo-wrap">
        <div class="editorial-float-chip">{SVG_CHECK} Tiêu chuẩn kiểm định 2 lớp</div>
        <div class="editorial-photo-box">
          <img class="editorial-photo" src="{intro_uri}" alt="Trái cây tươi sạch sau thu hoạch" />
        </div>
        <div class="editorial-green-badge">
          <div class="editorial-green-badge-title">Trái cây tươi sạch sau thu hoạch</div>
          <div class="editorial-green-badge-sub">Phân loại tự động Tươi / Hỏng · Hỗ trợ sàng lọc chất lượng</div>
        </div>
      </div>
    </div>

    <div class="reveal-on-scroll">
      <div class="editorial-eyebrow">{SVG_LEAF} Công nghệ nông nghiệp sạch</div>
      <h2 class="editorial-heading">Hệ thống kiểm định AgroFresh AI</h2>
      <p class="editorial-lead">
        Mỗi lô trái cây đạt chuẩn đều bắt đầu từ khâu sàng lọc chính xác. Với công nghệ thị giác máy tính hiện đại,
        chúng tôi hỗ trợ đánh giá độ tươi sau thu hoạch nhanh chóng, khách quan và đồng nhất.
      </p>
      <p class="editorial-body">
        Hệ thống tự động phát hiện từng trái cây trong ảnh, phân biệt hai trạng thái
        <strong>Tươi (fresh)</strong> và <strong>Hỏng (rotten)</strong>, khoanh vùng kèm phần trăm độ tin cậy
        bằng tiếng Việt, đưa ra kết luận <strong>ĐẠT / KHÔNG ĐẠT</strong> và xuất báo cáo CSV cho Excel.
      </p>

      <div class="mini-cards-row">
        <div class="mini-feature-card">
          <div class="mini-feature-thumb">
            <img class="mini-feature-img" src="{card_fresh_uri}" alt="Phát hiện tức thì từng trái" />
          </div>
          <div class="mini-feature-title">Phát hiện tức thì</div>
          <div class="mini-feature-desc">
            Khoanh vùng khung xanh/đỏ rõ ràng cho từng trái Tươi hoặc Hỏng trong ảnh.
          </div>
        </div>
        <div class="mini-feature-card">
          <div class="mini-feature-thumb">
            <img class="mini-feature-img" src="{card_quality_uri}" alt="Kiểm định theo lô hàng loạt" />
          </div>
          <div class="mini-feature-title">Kiểm định theo lô</div>
          <div class="mini-feature-desc">
            Xử lý hàng loạt nhiều ảnh, vẽ biểu đồ tỷ lệ Tươi/Hỏng và xuất báo cáo Excel CSV.
          </div>
        </div>
      </div>

      <div class="editorial-actions">
        <button type="button" class="pill-btn-solid" data-nav-tab="0">Bắt đầu phân loại {SVG_ARROW_DOWN}</button>
        <button type="button" class="pill-btn-outline" data-nav-tab="1">{SVG_LAYERS} Phân loại hàng loạt</button>
        <button type="button" class="pill-btn-outline" data-nav-tab="3">{SVG_CHAT} Hỏi đáp &amp; Khảo sát</button>
      </div>
    </div>
  </div>
</section>

<section class="process-section reveal-on-scroll" aria-label="Quy trình kiểm định 4 bước">
  <div class="process-grid">
    <div class="process-card">
      <div class="process-top">
        <div class="process-icon">{SVG_UPLOAD}</div>
        <span class="process-step-num">BƯỚC 01</span>
      </div>
      <div class="process-title">Tải ảnh trái cây</div>
      <div class="process-desc">Chọn 1 ảnh đơn lẻ hoặc tải hàng loạt nhiều ảnh trực tiếp từ máy tính.</div>
    </div>
    <div class="process-card">
      <div class="process-top">
        <div class="process-icon">{SVG_SCAN}</div>
        <span class="process-step-num">BƯỚC 02</span>
      </div>
      <div class="process-title">Khoanh vùng đối tượng</div>
      <div class="process-desc">Tự động vẽ khung xanh cho trái Tươi, khung đỏ cho trái Hỏng kèm %.</div>
    </div>
    <div class="process-card">
      <div class="process-top">
        <div class="process-icon">{SVG_CHECK}</div>
        <span class="process-step-num">BƯỚC 03</span>
      </div>
      <div class="process-title">Kết luận ĐẠT / KHÔNG ĐẠT</div>
      <div class="process-desc">Đánh giá tức thì chất lượng từng khay để tách loại quả hỏng kịp thời.</div>
    </div>
    <div class="process-card">
      <div class="process-top">
        <div class="process-icon">{SVG_CHART}</div>
        <span class="process-step-num">BƯỚC 04</span>
      </div>
      <div class="process-title">Thống kê &amp; Xuất CSV</div>
      <div class="process-desc">Xem biểu đồ trực quan, tải bảng Excel và đóng góp khảo sát thị trường.</div>
    </div>
  </div>
</section>

<div id="workspace-section" class="workspace-header-wrap reveal-on-scroll">
  <div>
    <div class="workspace-kicker">Công cụ kiểm định trực tuyến</div>
    <h2 class="workspace-title">Khu vực phân loại chất lượng trái cây</h2>
  </div>
  <div class="workspace-status">
    <span class="status-pulse-dot"></span>
    <span>Hệ thống sẵn sàng · Ngưỡng tin cậy mặc định 0.25</span>
  </div>
</div>
"""


FOOTER_HTML = f"""
<div class="site-footer-wrap">
  <svg class="footer-wave" viewBox="0 0 1440 48" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0,18 C420,52 1020,-10 1440,26 L1440,48 L0,48 Z" fill="#0a2216"></path>
  </svg>
  <footer class="site-footer-main">
    <div>
      <div class="footer-brand">
        <div class="nav-brand-badge">{SVG_LEAF}</div>
        <div class="footer-brand-name">AgroFresh AI</div>
      </div>
      <p class="footer-desc">
        Nền tảng hỗ trợ kiểm định và phân loại độ tươi của trái cây sau thu hoạch,
        giúp chuẩn hóa chất lượng đóng gói và giảm thất thoát nông sản.
      </p>
    </div>

    <div>
      <h3 class="footer-col-title">Chức năng nhanh</h3>
      <div class="footer-nav-list">
        <button type="button" class="footer-nav-btn" data-nav-tab="0">Phân loại một ảnh</button>
        <button type="button" class="footer-nav-btn" data-nav-tab="1">Phân loại hàng loạt theo lô</button>
        <button type="button" class="footer-nav-btn" data-nav-tab="2">Giới thiệu &amp; Tiêu chuẩn đánh giá</button>
        <button type="button" class="footer-nav-btn" data-nav-tab="3">Trợ lý AI &amp; Khảo sát thị trường</button>
      </div>
    </div>

    <div>
      <h3 class="footer-col-title">Thông tin hệ thống</h3>
      <div class="footer-meta-item">Phân loại 2 trạng thái: <strong>Tươi (fresh)</strong> · <strong>Hỏng (rotten)</strong></div>
      <div class="footer-meta-item">Hỗ trợ xuất bảng báo cáo <strong>CSV chuẩn Excel tiếng Việt</strong></div>
      <div class="footer-meta-item">Tích hợp <strong>bong bóng chat hình lá cây</strong> hỏi đáp 24/7</div>
    </div>
  </footer>
  <div class="site-footer-bottom">
    <div class="site-footer-bottom-inner">
      <div><strong>Phân loại độ tươi của trái cây</strong> · Phục vụ phân loại chất lượng sau thu hoạch</div>
      <div>AgroFresh AI · Giao diện kiểm định nông sản trực tuyến</div>
    </div>
  </div>
</div>
"""

SITE_JS = """
() => {
  document.documentElement.classList.remove('dark');
  document.body.classList.remove('dark');

  let currentSlide = 0;
  const totalSlides = 3;
  const SLIDE_INTERVAL_MS = 5500;
  let isTransitioning = false;

  function renderSlide(nextIdx, direction = 1) {
    const targetIdx = (nextIdx + totalSlides) % totalSlides;
    if (targetIdx === currentSlide && document.querySelector('.hero-slide.is-active')) {
      return;
    }
    const slides = Array.from(document.querySelectorAll('.hero-slide'));
    if (!slides.length) return;

    const prevEl = slides[currentSlide];
    const nextEl = slides[targetIdx];

    slides.forEach((el) => {
      el.classList.remove('is-leaving-left', 'is-leaving-right', 'from-left');
    });

    // Đặt vị trí khởi đầu cho slide mới theo đúng chiều di chuyển (không giật ngược)
    nextEl.style.transition = 'none';
    nextEl.classList.remove('is-active');
    if (direction < 0) {
      nextEl.classList.add('from-left');
    }
    void nextEl.offsetWidth;
    nextEl.style.transition = '';

    if (prevEl && prevEl !== nextEl) {
      prevEl.classList.remove('is-active');
      prevEl.classList.add(direction >= 0 ? 'is-leaving-left' : 'is-leaving-right');
    }

    nextEl.classList.remove('from-left');
    nextEl.classList.add('is-active');
    currentSlide = targetIdx;

    // Khởi động lại thanh tiến trình mượt trên chấm active
    document.querySelectorAll('[data-hero-dot]').forEach((dot, i) => {
      dot.classList.remove('active');
      if (i === currentSlide) {
        void dot.offsetWidth;
        dot.classList.add('active');
      }
    });
  }

  function startAutoSlide() {
    if (window.__heroSlideTimer) {
      clearInterval(window.__heroSlideTimer);
    }
    const heroEl = document.getElementById('top-hero');
    if (heroEl) heroEl.classList.remove('is-paused');
    window.__heroSlideTimer = setInterval(() => {
      renderSlide(currentSlide + 1, 1);
    }, SLIDE_INTERVAL_MS);
  }

  function stopAutoSlide() {
    if (window.__heroSlideTimer) {
      clearInterval(window.__heroSlideTimer);
      window.__heroSlideTimer = null;
    }
    const heroEl = document.getElementById('top-hero');
    if (heroEl) heroEl.classList.add('is-paused');
  }

  // Kích hoạt chấm tiến trình cho slide đầu tiên
  document.querySelectorAll('[data-hero-dot]').forEach((dot, i) => {
    dot.classList.toggle('active', i === 0);
  });
  startAutoSlide();

  const heroEl = document.getElementById('top-hero');
  if (heroEl && !heroEl.dataset.hoverBound) {
    heroEl.dataset.hoverBound = '1';
    heroEl.addEventListener('mouseenter', stopAutoSlide);
    heroEl.addEventListener('mouseleave', startAutoSlide);

    // Hỗ trợ kéo chuột / vuốt tay qua lại trên banner
    let dragStartX = null;
    heroEl.addEventListener('pointerdown', (e) => {
      if (e.target.closest('button')) return;
      dragStartX = e.clientX;
    });
    heroEl.addEventListener('pointerup', (e) => {
      if (dragStartX === null) return;
      const dx = e.clientX - dragStartX;
      dragStartX = null;
      if (Math.abs(dx) > 45) {
        renderSlide(currentSlide + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
        startAutoSlide();
      }
    });
  }

  const revealEls = document.querySelectorAll('.reveal-on-scroll');
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 }
    );
    revealEls.forEach((el) => {
      el.classList.add('reveal-init');
      observer.observe(el);
    });
  }

  if (!window.__agroFreshBound) {
    window.__agroFreshBound = true;
    document.addEventListener('click', (event) => {
      const stepBtn = event.target.closest('[data-hero-step]');
      if (stepBtn) {
        const step = parseInt(stepBtn.getAttribute('data-hero-step'), 10);
        renderSlide(currentSlide + step, step >= 0 ? 1 : -1);
        startAutoSlide();
        return;
      }

      const dotBtn = event.target.closest('[data-hero-dot]');
      if (dotBtn) {
        const idx = parseInt(dotBtn.getAttribute('data-hero-dot'), 10);
        renderSlide(idx, idx >= currentSlide ? 1 : -1);
        startAutoSlide();
        return;
      }

      const leafToggle = event.target.closest('[data-toggle-leaf-chat]');
      if (leafToggle) {
        const popup = document.getElementById('leaf-chat-popup');
        if (popup) {
          const mode = leafToggle.getAttribute('data-toggle-leaf-chat');
          if (mode === 'close') {
            popup.classList.remove('is-open');
          } else {
            popup.classList.toggle('is-open');
          }
        }
        return;
      }

      const topBtn = event.target.closest('[data-scroll-top]');
      if (topBtn) {
        window.scrollTo({ top: 0, behavior: 'smooth' });
        return;
      }

      const tabTrigger = event.target.closest('[data-nav-tab]');
      if (tabTrigger) {
        const idx = parseInt(tabTrigger.getAttribute('data-nav-tab'), 10);
        const tabs = document.querySelectorAll('#workspace-tabs .tab-nav button');
        if (!Number.isNaN(idx) && tabs[idx]) {
          tabs[idx].click();
        }
        const target = document.getElementById('workspace-section');
        if (target) {
          target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }
    });
  }
}
"""


def build_app() -> gr.Blocks:
    """Ghép carousel nhiều banner, khối giới thiệu, quy trình 4 bước, 4 tab, footer và bong bóng chat hình lá."""
    with gr.Blocks(title=APP_TITLE) as demo:
        gr.HTML(value=build_top_sections())
        with gr.Tabs(elem_id="workspace-tabs"):
            build_single_tab()
            build_batch_tab()
            build_about_tab()
            dashboard_outputs = build_chatbot_tab()
        gr.HTML(value=FOOTER_HTML)
        build_floating_leaf_chat(dashboard_outputs)
    return demo


demo = build_app()

if __name__ == "__main__":
    warmup_model()
    port = int(os.getenv("GRADIO_SERVER_PORT", SERVER_PORT))
    demo.launch(
        server_name=SERVER_HOST,
        server_port=port,
        theme=build_theme(),
        css=load_css(),
        head='<meta name="color-scheme" content="light">',
        js=SITE_JS,
    )
