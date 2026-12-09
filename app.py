
import streamlit as st
import math
import pandas as pd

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
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("CNC 切削參數計算器")
st.caption("CNC Cutting Parameter Calculator")
st.write("車削與銑削加工之切削參數及理論加工時間估算")

mode = st.radio(
    "加工方式",
    ["車削加工", "銑削加工"],
    horizontal=True
)

st.divider()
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

if st.button("計算切削參數", type="primary"):

    # 主軸轉速、進給速度及加工時間
    N = 1000 * Vc / (math.pi * D)
    Vf = N * f * Z
    T = L / Vf * 60

    st.divider()
    st.subheader("計算結果")

    a, b, c = st.columns(3)

    a.metric("主軸轉速", f"{N:.0f} rpm")
    b.metric("進給速度", f"{Vf:.2f} mm/min")
    c.metric("理論加工時間", f"{T:.2f} 秒")

    # 數值代入公式
    st.subheader("計算過程")

    st.write("1. 主軸轉速")
    st.latex(
        rf"N = \frac{{1000 \times {Vc:g}}}"
        rf"{{\pi \times {D:g}}} = {N:.2f}"
    )

    st.write("2. 進給速度")

    if mode == "車削加工":
        st.latex(
            rf"V_f = {N:.2f} \times {f:g}"
            rf" \approx {Vf:.2f}"
        )
    else:
        st.latex(
            rf"V_f = {N:.2f} \times {f:g}"
            rf" \times {Z} \approx {Vf:.2f}"
        )

    st.write("3. 理論加工時間")
    st.latex(
        rf"T = \frac{{{L:g}}}{{{Vf:.2f}}}"
        rf" \times 60 \approx {T:.2f}"
    )

    # 不同切削速度的比較
    st.divider()
    st.subheader("切削參數比較")

    st.write(
        "固定直徑、進給量及加工長度，"
        "比較不同切削速度下的理論計算結果。"
    )

    speeds = [Vc * i for i in [0.5, 0.75, 1, 1.25, 1.5]]
    data = []

    for speed in speeds:
        rpm = 1000 * speed / (math.pi * D)
        feed_rate = rpm * f * Z
        time = L / feed_rate * 60

        data.append({
            "切削速度 (m/min)": round(speed, 3),
            "主軸轉速 (rpm)": round(rpm, 2),
            "進給速度 (mm/min)": round(feed_rate, 2),
            "加工時間 (sec)": round(time, 2)
        })

    df = pd.DataFrame(data)

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )

    # 繪製關係圖
    st.subheader("切削速度與主軸轉速")

    st.line_chart(
        df,
        x="切削速度 (m/min)",
        y="主軸轉速 (rpm)",
        color="#234361"
    )

    st.caption(
        "在直徑固定的情況下，"
        "切削速度與主軸轉速呈正比。"
    )

    st.subheader("切削速度與理論加工時間")

    st.line_chart(
        df,
        x="切削速度 (m/min)",
        y="加工時間 (sec)",
        color="#234361"
    )

    st.caption(
        "在其他參數固定的情況下，"
        "切削速度增加，理論加工時間縮短。"
    )

st.divider()

with st.expander("計算公式與原理"):

    st.write("主軸轉速")
    st.latex(r"N = \frac{1000V_c}{\pi D}")

    st.write("車削進給速度")
    st.latex(r"V_f = N \times f")

    st.write("銑削進給速度")
    st.latex(r"V_f = N \times f_z \times Z")

    st.write("理論加工時間（秒）")
    st.latex(r"T = \frac{L}{V_f} \times 60")

st.caption(
    "本工具僅供機械加工學習及理論估算使用。"
    "比較數值並非建議加工參數，實際加工須考量"
    "材料、刀具、機台限制及安全規範。"
)
