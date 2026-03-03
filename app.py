import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import glob
import os

# ============================================================
# CẤU HÌNH TRANG
# ============================================================
st.set_page_config(
    page_title="Google Ads Dashboard - Hóa Chất & Nguyên Liệu",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS - GIAO DIỆN PREMIUM
# ============================================================
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Global */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        position: relative;
        overflow: hidden;
    }
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(99, 102, 241, 0.15) 0%, transparent 70%);
        border-radius: 50%;
    }
    .main-header h1 {
        color: #ffffff;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.02em;
    }
    .main-header p {
        color: rgba(255, 255, 255, 0.65);
        font-size: 0.95rem;
        margin: 0.4rem 0 0 0;
        font-weight: 400;
    }

    /* KPI Cards */
    .kpi-container {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    .kpi-card {
        background: linear-gradient(145deg, #1e1e2e, #252540);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 14px;
        padding: 1.4rem 1.6rem;
        flex: 1;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        position: relative;
        overflow: hidden;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
    }
    .kpi-card .kpi-icon {
        font-size: 1.6rem;
        margin-bottom: 0.5rem;
    }
    .kpi-card .kpi-label {
        color: rgba(255, 255, 255, 0.55);
        font-size: 0.78rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.3rem;
    }
    .kpi-card .kpi-value {
        color: #ffffff;
        font-size: 1.9rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        line-height: 1.1;
    }
    .kpi-card .kpi-sub {
        color: rgba(255, 255, 255, 0.4);
        font-size: 0.75rem;
        margin-top: 0.4rem;
    }

    /* Card accents */
    .kpi-total { border-left: 4px solid #818cf8; }
    .kpi-bac { border-left: 4px solid #34d399; }
    .kpi-trung { border-left: 4px solid #fbbf24; }
    .kpi-nam { border-left: 4px solid #f472b6; }

    /* Section headers */
    .section-header {
        color: #e2e8f0;
        font-size: 1.15rem;
        font-weight: 600;
        margin: 1.5rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid rgba(99, 102, 241, 0.3);
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Province detail card */
    .province-detail {
        background: linear-gradient(145deg, #1a1a2e, #1e1e35);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 14px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
    }
    .province-name {
        color: #818cf8;
        font-size: 1.3rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
    }
    .province-region {
        color: rgba(255, 255, 255, 0.5);
        font-size: 0.85rem;
        margin-bottom: 1rem;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0c29 0%, #1a1a2e 100%);
    }
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: #e2e8f0;
    }

    /* Table styling */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
    }

    /* Divider */
    .custom-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent 0%, rgba(99, 102, 241, 0.3) 50%, transparent 100%);
        margin: 1.5rem 0;
    }

    /* Hide Streamlit default */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 1. ĐỊNH NGHĨA VÙNG MIỀN
# ============================================================
MIEN_BAC = [
    "Hà Nội", "Hải Phòng", "Quảng Ninh", "Bắc Giang", "Bắc Kạn", "Bắc Ninh",
    "Cao Bằng", "Điện Biên", "Hà Giang", "Hà Nam", "Hải Dương", "Hòa Bình",
    "Hưng Yên", "Lai Châu", "Lạng Sơn", "Lào Cai", "Nam Định", "Ninh Bình",
    "Phú Thọ", "Sơn La", "Thái Bình", "Thái Nguyên", "Tuyên Quang",
    "Vĩnh Phúc", "Yên Bái", "Thanh Hóa"
]

MIEN_TRUNG = [
    "Nghệ An", "Hà Tĩnh", "Quảng Bình", "Quảng Trị", "Thừa Thiên Huế",
    "Thành phố Huế", "Đà Nẵng", "Quảng Nam", "Quảng Ngãi", "Bình Định",
    "Phú Yên", "Khánh Hòa", "Ninh Thuận", "Bình Thuận", "Kon Tum",
    "Gia Lai", "Đắk Lắk", "Đắk Nông", "Lâm Đồng"
]

MIEN_NAM = [
    "Thành phố Hồ Chí Minh", "TP. Hồ Chí Minh", "Bình Dương", "Bình Phước",
    "Đồng Nai", "Tây Ninh", "Bà Rịa - Vũng Tàu", "Bà Rịa – Vũng Tàu",
    "Long An", "Tiền Giang", "Bến Tre", "Trà Vinh", "Vĩnh Long",
    "Đồng Tháp", "An Giang", "Kiên Giang", "Cần Thơ", "Hậu Giang",
    "Sóc Trăng", "Bạc Liêu", "Cà Mau"
]

# Color scheme for regions
REGION_COLORS = {
    "Miền Bắc": "#34d399",
    "Miền Trung": "#fbbf24",
    "Miền Nam": "#f472b6",
    "Khác": "#94a3b8"
}


def get_region(province):
    """Phân loại tỉnh/thành vào vùng miền tương ứng."""
    if pd.isna(province):
        return "Chưa xác định"
    province_str = str(province).strip()
    for p in MIEN_BAC:
        if p.lower() in province_str.lower():
            return "Miền Bắc"
    for p in MIEN_TRUNG:
        if p.lower() in province_str.lower():
            return "Miền Trung"
    for p in MIEN_NAM:
        if p.lower() in province_str.lower():
            return "Miền Nam"
    return "Khác"


# ============================================================
# 2. HÀM TẢI VÀ GỘP DỮ LIỆU
# ============================================================
@st.cache_data
def load_data(data_folder):
    """Đọc tất cả file CSV trong thư mục, trích xuất tên sản phẩm từ tên file,
    gộp thành 1 DataFrame duy nhất và phân vùng miền."""

    csv_pattern = os.path.join(data_folder, "*.csv")
    all_files = glob.glob(csv_pattern)
    df_list = []
    skipped_files = []

    for file_path in all_files:
        filename = os.path.basename(file_path)

        # Trích xuất tên sản phẩm từ tên file (phần sau dấu '-' cuối cùng)
        if '-' in filename:
            product_name = filename.split('-')[-1].replace('.csv', '').strip()
        else:
            product_name = filename.replace('.csv', '').strip()

        try:
            # Google Ads CSV: 2 dòng header mô tả chiến dịch → skip
            df = pd.read_csv(file_path, skiprows=2, encoding='utf-8')

            # Thử encoding khác nếu utf-8 thất bại
            if df.empty:
                df = pd.read_csv(file_path, skiprows=2, encoding='utf-8-sig')

        except UnicodeDecodeError:
            try:
                df = pd.read_csv(file_path, skiprows=2, encoding='utf-8-sig')
            except Exception:
                try:
                    df = pd.read_csv(file_path, skiprows=2, encoding='latin-1')
                except Exception as e:
                    skipped_files.append((filename, str(e)))
                    continue
        except Exception as e:
            skipped_files.append((filename, str(e)))
            continue

        # Kiểm tra cột bắt buộc
        required_cols = ['Khu vực (Khớp)', 'Lượt nhấp']
        if not all(col in df.columns for col in required_cols):
            skipped_files.append((filename, "Thiếu cột bắt buộc"))
            continue

        # Chọn các cột cần thiết
        cols_to_keep = ['Khu vực (Khớp)', 'Lượt nhấp']
        if 'Số lượt hiển thị' in df.columns:
            cols_to_keep.append('Số lượt hiển thị')
        if 'Ngày' in df.columns:
            cols_to_keep.append('Ngày')

        df = df[cols_to_keep].copy()
        df['Sản phẩm'] = product_name
        df_list.append(df)

    if not df_list:
        return pd.DataFrame(), skipped_files

    # Gộp tất cả DataFrame
    master_df = pd.concat(df_list, ignore_index=True)

    # Chuyển đổi kiểu dữ liệu số (xử lý dấu phẩy ngăn cách hàng nghìn)
    for col in ['Lượt nhấp', 'Số lượt hiển thị']:
        if col in master_df.columns:
            master_df[col] = (
                pd.to_numeric(
                    master_df[col].astype(str).str.replace(',', '').str.strip(),
                    errors='coerce'
                ).fillna(0).astype(int)
            )

    # Loại bỏ dòng tổng (thường có ở cuối file Google Ads)
    master_df = master_df[
        master_df['Khu vực (Khớp)'].notna() &
        ~master_df['Khu vực (Khớp)'].astype(str).str.contains('Tổng|Total', case=False, na=False)
    ].copy()

    # Phân vùng miền
    master_df['Vùng Miền'] = master_df['Khu vực (Khớp)'].apply(get_region)

    # Chuyển đổi cột Ngày nếu có
    if 'Ngày' in master_df.columns:
        master_df['Ngày'] = pd.to_datetime(master_df['Ngày'], errors='coerce')

    return master_df, skipped_files


def format_number(num):
    """Format số với dấu phẩy ngăn cách hàng nghìn."""
    return f"{num:,.0f}"


# ============================================================
# 3. SIDEBAR - CẤU HÌNH
# ============================================================

# Tự động tìm thư mục data
APP_DIR = os.path.dirname(os.path.abspath(__file__))
data_folder = os.path.join(APP_DIR, "data")
if not os.path.exists(data_folder):
    data_folder = APP_DIR

with st.sidebar:
    st.markdown("## 📊 Google Ads Dashboard")
    st.markdown(
        '<p style="color: rgba(255,255,255,0.5); font-size: 0.85rem;">'
        'Hóa Chất &amp; Nguyên Liệu<br>Dữ liệu: 12/2025 – 02/2026</p>',
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown(
        '<p style="color: rgba(255,255,255,0.35); font-size: 0.75rem; text-align: center;">'
        'Google Ads Dashboard v1.0<br>&copy; 2026</p>',
        unsafe_allow_html=True
    )


# ============================================================
# 4. TẢI DỮ LIỆU
# ============================================================
if not os.path.isdir(data_folder):
    st.error(f"❌ Thư mục không tồn tại: `{data_folder}`")
    st.stop()

df, skipped_files = load_data(data_folder)

if df.empty:
    st.warning("⚠️ Không tìm thấy dữ liệu hợp lệ. Hãy kiểm tra thư mục CSV và định dạng file.")
    if skipped_files:
        with st.expander("📝 Chi tiết file bị bỏ qua"):
            for fname, reason in skipped_files:
                st.text(f"• {fname}: {reason}")
    st.stop()


# ============================================================
# 5. HEADER
# ============================================================
st.markdown("""
<div class="main-header">
    <h1>📊 Dashboard Báo Cáo Google Ads - Hóa Chất & Nguyên Liệu</h1>
    <p>Tổng hợp dữ liệu quảng cáo theo khu vực và sản phẩm trên toàn quốc</p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# 6. KPI SCORECARDS
# ============================================================
total_clicks = int(df['Lượt nhấp'].sum())
total_impressions = int(df['Số lượt hiển thị'].sum()) if 'Số lượt hiển thị' in df.columns else 0
click_bac = int(df[df['Vùng Miền'] == 'Miền Bắc']['Lượt nhấp'].sum())
click_trung = int(df[df['Vùng Miền'] == 'Miền Trung']['Lượt nhấp'].sum())
click_nam = int(df[df['Vùng Miền'] == 'Miền Nam']['Lượt nhấp'].sum())

# Tính phần trăm
pct_bac = (click_bac / total_clicks * 100) if total_clicks > 0 else 0
pct_trung = (click_trung / total_clicks * 100) if total_clicks > 0 else 0
pct_nam = (click_nam / total_clicks * 100) if total_clicks > 0 else 0

num_products = df['Sản phẩm'].nunique()
num_provinces = df['Khu vực (Khớp)'].nunique()

st.markdown(f"""
<div class="kpi-container">
    <div class="kpi-card kpi-total">
        <div class="kpi-icon">🌐</div>
        <div class="kpi-label">Tổng Click Toàn Quốc</div>
        <div class="kpi-value">{format_number(total_clicks)}</div>
        <div class="kpi-sub">{num_products} sản phẩm · {num_provinces} tỉnh/thành</div>
    </div>
    <div class="kpi-card kpi-bac">
        <div class="kpi-icon">🏔️</div>
        <div class="kpi-label">Click Miền Bắc</div>
        <div class="kpi-value">{format_number(click_bac)}</div>
        <div class="kpi-sub">{pct_bac:.1f}% tổng click</div>
    </div>
    <div class="kpi-card kpi-trung">
        <div class="kpi-icon">🏖️</div>
        <div class="kpi-label">Click Miền Trung</div>
        <div class="kpi-value">{format_number(click_trung)}</div>
        <div class="kpi-sub">{pct_trung:.1f}% tổng click</div>
    </div>
    <div class="kpi-card kpi-nam">
        <div class="kpi-icon">🌴</div>
        <div class="kpi-label">Click Miền Nam</div>
        <div class="kpi-value">{format_number(click_nam)}</div>
        <div class="kpi-sub">{pct_nam:.1f}% tổng click</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)


# ============================================================
# 7. BIỂU ĐỒ TỔNG HỢP VÀ BỘ LỌC TỈNH
# ============================================================
left_col, right_col = st.columns([1, 1.2])

# --- CỘT TRÁI: Biểu đồ vùng miền ---
with left_col:
    st.markdown('<div class="section-header">🌍 Tổng Click theo Vùng Miền</div>', unsafe_allow_html=True)

    region_df = (
        df[df['Vùng Miền'].isin(['Miền Bắc', 'Miền Trung', 'Miền Nam'])]
        .groupby('Vùng Miền')['Lượt nhấp']
        .sum()
        .reset_index()
    )

    # Sắp xếp theo thứ tự Bắc → Trung → Nam
    region_order = ['Miền Bắc', 'Miền Trung', 'Miền Nam']
    region_df['Vùng Miền'] = pd.Categorical(region_df['Vùng Miền'], categories=region_order, ordered=True)
    region_df = region_df.sort_values('Vùng Miền')

    fig_region = px.bar(
        region_df,
        x='Vùng Miền',
        y='Lượt nhấp',
        color='Vùng Miền',
        color_discrete_map=REGION_COLORS,
        text='Lượt nhấp',
        labels={'Lượt nhấp': 'Số lượt nhấp', 'Vùng Miền': ''},
    )
    fig_region.update_traces(
        texttemplate='%{text:,.0f}',
        textposition='outside',
        marker_line_width=0,
        opacity=0.9,
    )
    fig_region.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', color='#e2e8f0'),
        showlegend=False,
        height=400,
        margin=dict(l=20, r=20, t=20, b=40),
        yaxis=dict(
            gridcolor='rgba(255,255,255,0.05)',
            showgrid=True,
            zeroline=False,
        ),
        xaxis=dict(showgrid=False),
        bargap=0.35,
    )
    st.plotly_chart(fig_region, use_container_width=True)

    # --- Biểu đồ phụ: Click theo sản phẩm toàn quốc ---
    st.markdown('<div class="section-header">📦 Tổng Click theo Sản Phẩm</div>', unsafe_allow_html=True)

    product_df = (
        df.groupby('Sản phẩm')['Lượt nhấp']
        .sum()
        .reset_index()
        .sort_values(by='Lượt nhấp', ascending=True)
    )

    fig_product = px.bar(
        product_df,
        x='Lượt nhấp',
        y='Sản phẩm',
        orientation='h',
        text='Lượt nhấp',
        color_discrete_sequence=['#818cf8'],
        labels={'Lượt nhấp': 'Số lượt nhấp', 'Sản phẩm': ''},
    )
    fig_product.update_traces(
        texttemplate='%{text:,.0f}',
        textposition='outside',
        marker_line_width=0,
        opacity=0.85,
    )
    fig_product.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', color='#e2e8f0'),
        showlegend=False,
        height=max(250, len(product_df) * 55),
        margin=dict(l=20, r=60, t=10, b=20),
        yaxis=dict(showgrid=False),
        xaxis=dict(gridcolor='rgba(255,255,255,0.05)', showgrid=True, zeroline=False),
    )
    st.plotly_chart(fig_product, use_container_width=True)


# --- CỘT PHẢI: Tra cứu theo tỉnh ---
with right_col:
    st.markdown('<div class="section-header">📍 Tra cứu Click theo Tỉnh/Thành phố</div>', unsafe_allow_html=True)

    # Bộ lọc vùng miền
    region_options = ["Tất cả"] + sorted(df['Vùng Miền'].unique().tolist())
    selected_region = st.selectbox(
        "1️⃣ Chọn Vùng miền:",
        region_options,
        index=0,
        key="region_filter"
    )

    # Lọc danh sách tỉnh theo vùng miền
    if selected_region == "Tất cả":
        filtered_df = df.copy()
    else:
        filtered_df = df[df['Vùng Miền'] == selected_region].copy()

    province_list = sorted(filtered_df['Khu vực (Khớp)'].dropna().unique().tolist())

    if not province_list:
        st.info("Không có tỉnh/thành nào trong vùng miền đã chọn.")
    else:
        selected_province = st.selectbox(
            "2️⃣ Chọn Tỉnh/Thành phố:",
            province_list,
            key="province_filter"
        )

        if selected_province:
            # Thống kê chi tiết cho tỉnh đã chọn
            prov_data = df[df['Khu vực (Khớp)'] == selected_province]
            prov_region = prov_data['Vùng Miền'].iloc[0] if not prov_data.empty else "N/A"
            prov_total_clicks = int(prov_data['Lượt nhấp'].sum())
            prov_total_impressions = int(prov_data['Số lượt hiển thị'].sum()) if 'Số lượt hiển thị' in prov_data.columns else 0

            # Card chi tiết tỉnh
            if prov_total_impressions > 0:
                ctr_val = prov_total_clicks / prov_total_impressions * 100
                province_card_html = (
                    '<div class="province-detail">'
                    f'<div class="province-name">📍 {selected_province}</div>'
                    f'<div class="province-region">{prov_region}</div>'
                    '<div style="display: flex; gap: 2rem; margin-bottom: 0.5rem;">'
                    '<div>'
                    '<span style="color: rgba(255,255,255,0.5); font-size: 0.8rem;">Tổng Click</span><br>'
                    f'<span style="color: #818cf8; font-size: 1.4rem; font-weight: 700;">{format_number(prov_total_clicks)}</span>'
                    '</div>'
                    '<div>'
                    '<span style="color: rgba(255,255,255,0.5); font-size: 0.8rem;">Tổng Hiển thị</span><br>'
                    f'<span style="color: #34d399; font-size: 1.4rem; font-weight: 700;">{format_number(prov_total_impressions)}</span>'
                    '</div>'
                    '<div>'
                    '<span style="color: rgba(255,255,255,0.5); font-size: 0.8rem;">CTR</span><br>'
                    f'<span style="color: #fbbf24; font-size: 1.4rem; font-weight: 700;">{ctr_val:.2f}%</span>'
                    '</div>'
                    '</div>'
                    '</div>'
                )
            else:
                province_card_html = (
                    '<div class="province-detail">'
                    f'<div class="province-name">📍 {selected_province}</div>'
                    f'<div class="province-region">{prov_region}</div>'
                    '<div>'
                    '<span style="color: rgba(255,255,255,0.5); font-size: 0.8rem;">Tổng Click</span><br>'
                    f'<span style="color: #818cf8; font-size: 1.4rem; font-weight: 700;">{format_number(prov_total_clicks)}</span>'
                    '</div>'
                    '</div>'
                )
            st.markdown(province_card_html, unsafe_allow_html=True)

            st.markdown("")

            # Bảng click theo sản phẩm
            prod_clicks = (
                prov_data.groupby('Sản phẩm')['Lượt nhấp']
                .sum()
                .reset_index()
                .sort_values(by='Lượt nhấp', ascending=False)
            )
            prod_clicks = prod_clicks[prod_clicks['Lượt nhấp'] > 0]

            if prod_clicks.empty:
                st.info(f"🔍 Không có click nào được ghi nhận tại **{selected_province}**.")
            else:
                st.markdown(f"**Sản phẩm được click tại {selected_province}:**")

                # Bảng dữ liệu
                st.dataframe(
                    prod_clicks.rename(columns={
                        'Sản phẩm': '🏷️ Sản phẩm',
                        'Lượt nhấp': '🖱️ Lượt nhấp'
                    }),
                    use_container_width=True,
                    hide_index=True,
                    height=min(400, (len(prod_clicks) + 1) * 40)
                )

                # Biểu đồ cột cho tỉnh
                fig_prov = px.bar(
                    prod_clicks,
                    x='Sản phẩm',
                    y='Lượt nhấp',
                    text='Lượt nhấp',
                    color_discrete_sequence=['#818cf8'],
                    labels={'Lượt nhấp': 'Số lượt nhấp', 'Sản phẩm': ''},
                )
                fig_prov.update_traces(
                    texttemplate='%{text:,.0f}',
                    textposition='outside',
                    marker_line_width=0,
                    opacity=0.85,
                )
                fig_prov.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Inter', color='#e2e8f0'),
                    showlegend=False,
                    height=350,
                    margin=dict(l=20, r=20, t=20, b=40),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.05)', showgrid=True, zeroline=False),
                    xaxis=dict(showgrid=False),
                    bargap=0.3,
                )
                st.plotly_chart(fig_prov, use_container_width=True)


# ============================================================
# 8. BẢNG DỮ LIỆU ĐẦY ĐỦ (ẨN/HIỆN)
# ============================================================
st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

with st.expander("📋 Xem toàn bộ dữ liệu gốc", expanded=False):
    display_df = df.copy()

    # Hiển thị bộ lọc cho bảng
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        filter_product = st.multiselect(
            "Lọc theo sản phẩm:",
            options=sorted(df['Sản phẩm'].unique()),
            default=[],
            key="raw_product_filter"
        )
    with col_f2:
        filter_region = st.multiselect(
            "Lọc theo vùng miền:",
            options=sorted(df['Vùng Miền'].unique()),
            default=[],
            key="raw_region_filter"
        )

    if filter_product:
        display_df = display_df[display_df['Sản phẩm'].isin(filter_product)]
    if filter_region:
        display_df = display_df[display_df['Vùng Miền'].isin(filter_region)]

    st.dataframe(display_df, use_container_width=True, hide_index=True, height=500)
    st.caption(f"Hiển thị {len(display_df):,} / {len(df):,} dòng dữ liệu")


# ============================================================
# 9. SIDEBAR - THỐNG KÊ DỮ LIỆU
# ============================================================
with st.sidebar:
    st.markdown("---")
    st.markdown("### 📊 Tổng quan dữ liệu")
    st.markdown(f"""
    - **File CSV:** {len(glob.glob(os.path.join(data_folder, '*.csv')))} file
    - **Sản phẩm:** {num_products}
    - **Tỉnh/Thành:** {num_provinces}
    - **Tổng dòng dữ liệu:** {len(df):,}
    """)

    if skipped_files:
        with st.expander(f"⚠️ {len(skipped_files)} file bị bỏ qua"):
            for fname, reason in skipped_files:
                st.caption(f"• {fname}: {reason}")
