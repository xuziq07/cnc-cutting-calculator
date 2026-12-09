
import streamlit as st
import math

st.set_page_config(
    page_title="CNC 切削參數計算器",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ CNC 切削參數計算器")
st.caption("CNC Cutting Parameter Calculator")

st.markdown("透過切削參數計算主軸轉速、進給速度及理論加工時間。")

st.divider()

mode = st.radio(
    "選擇加工方式",
    ["車削加工", "銑削加工"],
    horizontal=True
)

st.subheader("切削參數設定")

col1, col2 = st.columns(2)

with col1:
    diameter = st.number_input(
        "工件／刀具直徑 (mm)",
        min_value=0.1,
        value=20.0
    )

    cutting_speed = st.number_input(
        "切削速度 (m/min)",
        min_value=0.1,
        value=100.0
    )

with col2:
    if mode == "車削加工":
        feed = st.number_input(
            "每轉進給量 (mm/rev)",
            min_value=0.001,
            value=0.2,
            format="%.3f"
        )
        teeth = 1
    else:
        feed = st.number_input(
            "每刃進給量 (mm/tooth)",
            min_value=0.001,
            value=0.1,
            format="%.3f"
        )
        teeth = st.number_input(
            "刀具刃數",
            min_value=1,
            value=4,
            step=1
        )

    length = st.number_input(
        "加工長度 (mm)",
        min_value=0.1,
        value=100.0
    )

if st.button("開始計算", type="primary"):

    rpm = (1000 * cutting_speed) / (math.pi * diameter)
    feed_rate = rpm * feed * teeth
    cutting_time = length / feed_rate

    st.divider()
    st.subheader("計算結果")

    a, b, c = st.columns(3)

    a.metric("主軸轉速", f"{rpm:.0f} RPM")
    b.metric("進給速度", f"{feed_rate:.2f} mm/min")
    c.metric("理論加工時間", f"{cutting_time * 60:.2f} 秒")

    st.success("切削參數計算完成！")

    with st.expander("查看計算公式"):
        st.markdown("主軸轉速")
        st.latex(r"N = \frac{1000 V_c}{\pi D}")

        st.markdown("進給速度")

        if mode == "車削加工":
            st.latex(r"V_f = N \times f")
        else:
            st.latex(r"V_f = N \times f_z \times Z")

        st.markdown("理論加工時間（分鐘）")
        st.latex(r"T = \frac{L}{V_f}")

st.divider()

st.warning(
    "本工具僅供工程學習及理論估算使用，"
    "實際加工須考量材料、刀具、機台限制及安全規範。"
)

st.caption("Python × CNC × Mechanical Engineering")
