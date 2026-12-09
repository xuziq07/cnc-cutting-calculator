
import streamlit as st
import math

st.set_page_config(page_title="CNC 切削參數計算器")

st.title("CNC 切削參數計算器")
st.caption("CNC Cutting Parameter Calculator")

mode = st.radio("加工方式", ["車削加工", "銑削加工"])

st.subheader("1. 加工參數")

with st.form("calculator"):
    col1, col2 = st.columns(2)

    with col1:
        D = st.number_input(
            "工件／刀具直徑 (mm)", 
            min_value=0.1, value=20.0
        )
        Vc = st.number_input(
            "切削速度 (m/min)", 
            min_value=0.1, value=100.0
        )

    with col2:
        if mode == "車削加工":
            f = st.number_input(
                "每轉進給量 (mm/rev)",
                min_value=0.001, value=0.2,
                format="%.3f"
            )
            Z = 1
        else:
            f = st.number_input(
                "每刃進給量 (mm/tooth)",
                min_value=0.001, value=0.1,
                format="%.3f"
            )
            Z = st.number_input(
                "刀具刃數", min_value=1, value=4
            )

        L = st.number_input(
            "加工長度 (mm)",
            min_value=0.1, value=100.0
        )

    calculate = st.form_submit_button("計算")

st.divider()
st.subheader("2. 計算結果")

if calculate:
    # 主軸轉速
    N = 1000 * Vc / (math.pi * D)

    # 進給速度
    Vf = N * f * Z

    # 理論加工時間（秒）
    T = L / Vf * 60

    st.table({
        "計算項目": ["主軸轉速", "進給速度", "理論加工時間"],
        "結果": [
            f"{N:.2f} rpm",
            f"{Vf:.2f} mm/min",
            f"{T:.2f} sec"
        ]
    })

st.divider()
st.subheader("3. 計算公式")

st.write("主軸轉速")
st.latex(r"N = \frac{1000V_c}{\pi D}")

st.write("進給速度")

if mode == "車削加工":
    st.latex(r"V_f = N \times f")
else:
    st.latex(r"V_f = N \times f_z \times Z")

st.write("理論加工時間（秒）")
st.latex(r"T = \frac{L}{V_f} \times 60")

st.caption("本工具僅供機械加工學習及理論估算使用。")
