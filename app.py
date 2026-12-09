
import streamlit as st
import math

st.set_page_config(
    page_title="CNC 切削參數計算器",
    layout="wide"
)

st.markdown("""
<style>
    h1, h2, h3 {
        color: #234361;
    }
    .block-container {
        max-width: 1000px;
        padding-top: 3rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("CNC 切削參數計算器")
st.caption("CNC Cutting Parameter Calculator")
st.write("車削與銑削加工之切削參數及理論加工時間估算")

st.divider()

mode = st.radio(
    "加工方式",
    ["車削加工", "銑削加工"],
    horizontal=True
)

st.subheader("加工參數設定")

col1, col2 = st.columns(2)

with col1:
    if mode == "車削加工":
        D = st.number_input(
            "工件直徑 D (mm)",
            min_value=0.1, value=20.0
        )
    else:
        D = st.number_input(
            "刀具直徑 D (mm)",
            min_value=0.1, value=20.0
        )

    Vc = st.number_input(
        "切削速度 Vc (m/min)",
        min_value=0.1, value=100.0
    )

with col2:
    if mode == "車削加工":
        f = st.number_input(
            "每轉進給量 f (mm/rev)",
            min_value=0.001,
            value=0.2,
            format="%.3f"
        )
        Z = 1
    else:
        f = st.number_input(
            "每刃進給量 fz (mm/tooth)",
            min_value=0.001,
            value=0.1,
            format="%.3f"
        )
        Z = st.number_input(
            "刀具刃數 Z",
            min_value=1,
            value=4,
            step=1
        )

    L = st.number_input(
        "加工長度 L (mm)",
        min_value=0.1, value=100.0
    )

st.divider()

if st.button("計算切削參數", type="primary"):

    # 主軸轉速
    N = 1000 * Vc / (math.pi * D)

    # 進給速度
    Vf = N * f * Z

    # 理論加工時間
    T = L / Vf * 60

    st.subheader("計算結果")

    a, b, c = st.columns(3)

    a.metric("主軸轉速", f"{N:.0f} rpm")
    b.metric("進給速度", f"{Vf:.2f} mm/min")
    c.metric("理論加工時間", f"{T:.2f} 秒")

st.divider()

with st.expander("計算公式與原理"):

    st.write("1. 主軸轉速")
    st.latex(r"N = \frac{1000V_c}{\pi D}")

    st.write("2. 進給速度")

    if mode == "車削加工":
        st.latex(r"V_f = N \times f")
    else:
        st.latex(r"V_f = N \times f_z \times Z")

    st.write("3. 理論加工時間（秒）")
    st.latex(r"T = \frac{L}{V_f} \times 60")

    st.write("""
    D：工件或刀具直徑  
    Vc：切削速度  
    N：主軸轉速  
    f：每轉進給量  
    fz：每刃進給量  
    Z：刀具刃數  
    Vf：進給速度  
    L：加工長度  
    T：理論加工時間
    """)

st.caption(
    "本工具僅供機械加工學習及理論估算使用，"
    "實際加工須考量材料、刀具、機台限制及安全規範。"
)
