import streamlit as st
import pandas as pd
import plotly.express as px

# ---- Cấu hình trang ----
st.set_page_config(
    page_title="Dashboard Phân tích Khách hàng",
    page_icon="📊",
    layout="wide"
)

# ---- Hàm phân khúc ----
def get_segment_info(segment_id):
    segment_map = {
        1: ("💎 Khách hàng VIP", "Nhóm giá trị nhất, cần chăm sóc đặc biệt."),
        2: ("🥇 Khách hàng Trung thành", "Thường xuyên mua, nên duy trì & khuyến khích chi tiêu thêm."),
        0: ("🌟 Khách hàng Tiềm năng", "Có tiềm năng, nên marketing & tặng voucher."),
        3: ("💤 Khách hàng Ngủ quên", "Đã lâu không mua, cần chiến dịch 'We miss you!'.")
    }
    return segment_map.get(segment_id, ("Không xác định", "Không có thông tin."))

# ---- Hàm load data ----
@st.cache_data
def load_data(filepath):
    df = pd.read_csv(filepath)
    df.rename(columns={'Customer ID': 'CustomerID'}, inplace=True)
    df['SegmentName'] = df['prediction'].apply(lambda x: get_segment_info(x)[0])
    return df

# ---- Load file ----
try:
    df_result = load_data("data/customer_segments_result.csv")
except FileNotFoundError:
    st.error("❌ Không tìm thấy file 'data/customer_segments_result.csv'")
    st.stop()

# =========================
#  DASHBOARD
# =========================
st.title("📊 Dashboard Phân khúc Khách hàng RFM")
st.markdown("---")

# ---- Tabs ----
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Tổng quan",
    "🔍 Khám phá chi tiết",
    "📊 Biểu đồ RFM",
    "🕵️ Tra cứu khách hàng"
])

# =========================
#  TAB 1: TỔNG QUAN
# =========================
with tab1:
    total_customers = df_result['CustomerID'].nunique()
    total_revenue = df_result['Monetary'].sum()
    avg_recency = df_result['Recency'].mean()

    c1, c2, c3 = st.columns(3)
    c1.metric("👥 Tổng Khách hàng", f"{total_customers:,}")
    c2.metric("💰 Tổng Doanh thu", f"${total_revenue:,.0f}")
    c3.metric("📅 TB Lần mua cuối", f"{avg_recency:.1f} ngày")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Phân bổ Khách hàng")
        segment_counts = df_result['SegmentName'].value_counts()
        fig_pie = px.pie(
            values=segment_counts.values,
            names=segment_counts.index,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_pie.update_traces(
            hovertemplate="Phân khúc: %{label}<br>Số lượng: %{value}<extra></extra>"
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with col2:
        st.subheader("Doanh thu theo Phân khúc")
        segment_monetary = df_result.groupby('SegmentName')['Monetary'].sum().sort_values(ascending=False)
        fig_bar = px.bar(
            x=segment_monetary.index,
            y=segment_monetary.values,
            labels={'x': 'Phân khúc', 'y': 'Tổng doanh thu'},
            color=segment_monetary.index
        )
        fig_bar.update_traces(
            hovertemplate="Phân khúc: %{x}<br>Tổng doanh thu: %{y:,.0f} USD<extra></extra>"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

# =========================
#  TAB 2: KHÁM PHÁ
# =========================
with tab2:
    all_segments = ["Tất cả"] + df_result['SegmentName'].unique().tolist()
    selected_segment = st.selectbox("Chọn phân khúc:", all_segments)

    if selected_segment == "Tất cả":
        filtered_df = df_result
    else:
        filtered_df = df_result[df_result['SegmentName'] == selected_segment]

    st.dataframe(filtered_df)

    st.download_button(
        label=f"📥 Tải xuống '{selected_segment}'",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name=f"{selected_segment}_customers.csv",
        mime="text/csv"
    )

# =========================
#  TAB 3: BIỂU ĐỒ RFM
# =========================
with tab3:
    st.subheader("Biểu đồ RFM")
    fig_scatter = px.scatter(
        df_result,
        x="Recency",
        y="Frequency",
        size="Monetary",
        color="SegmentName",
        hover_name="CustomerID",
        size_max=60,
        labels={'Recency': 'Recency (ngày)', 'Frequency': 'Frequency (lần)'}
    )
    fig_scatter.update_traces(
        hovertemplate=(
            "Khách hàng: %{hovertext}<br>"
            "Recency: %{x} ngày<br>"
            "Frequency: %{y} lần<br>"
            "Monetary: %{marker.size:,.0f} USD<extra></extra>"
        )
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# =========================
#  TAB 4: TRA CỨU
# =========================
with tab4:
    st.subheader("🕵️‍♂️ Tra cứu theo ID Khách hàng")
    customer_id = st.number_input("Nhập Customer ID:", min_value=0, step=1)
    if st.button("🔍 Xem thông tin"):
        customer_data = df_result[df_result['CustomerID'] == customer_id]
        if not customer_data.empty:
            recency = customer_data['Recency'].iloc[0]
            frequency = customer_data['Frequency'].iloc[0]
            monetary = customer_data['Monetary'].iloc[0]
            segment_name, segment_action = get_segment_info(customer_data['prediction'].iloc[0])

            st.success(f"Kết quả cho **Khách hàng {customer_id}**")
            cc1, cc2, cc3 = st.columns(3)
            cc1.metric("🗓️ Số ngày từ lần mua cuối", f"{recency} ngày")
            cc2.metric("🛒 Số lần mua", f"{frequency} lần")
            cc3.metric("💵 Tổng chi tiêu", f"${monetary:,.2f}")

            st.markdown(f"#### 🎯 Phân khúc: **{segment_name}**")
            st.info(f"👉 Gợi ý: {segment_action}")
        else:
            st.error(f"Không tìm thấy khách hàng ID {customer_id}.")
