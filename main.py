import streamlit as st
import io
from PIL import Image
from rembg import remove  # 匯入 AI 去背功能
from products import PRODUCT_CATALOG  # 匯入產品資料庫

# --- 側邊欄：產品設定區 ---
st.sidebar.header("1. 產品設定")

# 步驟 1：選擇「系列」
selected_series = st.sidebar.selectbox(
    "選擇產品系列",
    list(PRODUCT_CATALOG.keys())
)

# 步驟 2：選擇「顏色/款式」
series_data = PRODUCT_CATALOG[selected_series]
selected_variant = st.sidebar.selectbox(
    "選擇顏色/款式",
    list(series_data.keys())
)

# --- 取得最終產品資料 ---
current_item = series_data[selected_variant]

# 設定變數
bg_path = current_item["image"]
default_w = current_item["w"]
default_x = current_item["x"]
default_y = current_item["y"]

# 載入底圖
try:
    template_image = Image.open(bg_path).convert("RGBA")
except Exception as e:
    st.error(f"❌ 找不到圖片：{bg_path}。請確認 assets 資料夾內是否有該圖片。")
    st.stop()

# --- 側邊欄：上傳區 ---
st.sidebar.header("2. 上傳設計")
uploaded_file = st.sidebar.file_uploader("上傳圖片 (PNG/JPG)", type=["png", "jpg", "jpeg"])


# --- 主畫面區 ---
preview_container = st.empty()

if uploaded_file is not None:
    # 1. 讀取圖片
    design_image = Image.open(uploaded_file).convert("RGBA")

    # --- [功能 1] AI 去背 ---
    st.sidebar.markdown("---")
    remove_bg = st.sidebar.checkbox("✨ 啟用 AI 自動去背 (需稍候)", value=False)
    
    if remove_bg:
        with st.spinner("🤖 AI 正在施展魔法去背中..."):
            try:
                design_image = remove(design_image)
            except Exception as e:
                st.error(f"去背失敗: {e}")

    # --- [功能 2] 調整滑桿 ---
    st.write("---")
    st.subheader("👇 在這裡調整 (手指滑動)")

    col1, col2 = st.columns(2)
    with col1:
        width_slider = st.slider("🔍 圖案大小", 20, 500, default_w)
        rotate_slider = st.slider("🔄 旋轉角度", -180, 180, 0)

    with col2:
        x_slider = st.slider("↔️ 左右移動", 0, template_image.width, default_x)
        y_slider = st.slider("↕️ 上下移動", 0, template_image.height, default_y)

    # --- [功能 3] 合成圖片 ---
    final_image = template_image.copy()

    # A. 縮放
    w_percent = (width_slider / float(design_image.size[0]))
    h_size = int((float(design_image.size[1]) * float(w_percent)))
    design_image_resized = design_image.resize((width_slider, h_size))

    # B. 旋轉
    if rotate_slider != 0:
        design_image_resized = design_image_resized.rotate(rotate_slider, expand=True)

    # C. 貼上 (修正了這裡！)
    final_image.paste(design_image_resized, (x_slider, y_slider), design_image_resized)

    # --- [功能 4] 顯示結果 ---
    preview_container.image(
        final_image, 
        caption=f"預覽: {selected_series} - {selected_variant}", 
        use_container_width=True
    )

    # --- [功能 5] 下載與接單 ---
    st.sidebar.markdown("---")
    st.sidebar.header("3. 完成設計")

    buf = io.BytesIO()
    final_image.save(buf, format="PNG")
    byte_im = buf.getvalue()
    
    st.sidebar.download_button(
        label="📥 下載設計圖 (傳給客服)",
        data=byte_im,
        file_name=f"Momo設計_{selected_series}_{selected_variant}.png",
        mime="image/png"
    )

    st.sidebar.write("或是直接聯繫我們：")
    st.sidebar.link_button(
        label="💬 點我加入 LINE 傳圖下單",
        url="https://line.me/R/ti/p/@727jxovv"
    )

else:
    # 沒上傳時顯示空衣服
    preview_container.image(template_image, caption="請從左側上傳圖片", use_container_width=True)