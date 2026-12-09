
import streamlit as st
import math
import pandas as pd

st.set_page_config(
    page_title="CNC 加工效率分析系統",
    layout="wide"
)

st.markdown("""
<style>
    h1, h2, h3 {
        color: #234361;
    }
    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("CNC 切削參數計算與加工效率分析系統")
st.caption("CNC Cutting Parameter and Machining Efficiency Analysis")
st.write("車削與銑削加工之參數計算、效率分析及加工時間比較")

mode = st.radio(
    "加工方式",
    ["車削加工", "銑削加工"],
    horizontal=True
)

st.divider()
st.subheader("1. 加工參數設定")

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

    ap = st.number_input(
        "切削深度 ap (mm)",
        min_value=0.001,
        value=1.0,
        format="%.3f"
    )

    L = st.number_input(
        "加工長度 L (mm)",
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
        ae = 0
    else:
        f = st.number_input(
            "每刃進給量 fz (mm/tooth)",
            min_value=0.001,
            value=0.1,
            format="%.3f"
        )

        Z = st.number_input(
            "刀具刃數 Z",
            min_value=1, value=4
        )

        ae = st.number_input(
            "銑削寬度 ae (mm)",
            min_value=0.001,
            value=min(10.0, D),
            max_value=D,
            format="%.3f"
        )

    max_rpm = st.number_input(
        "機台最高轉速限制 (rpm)",
        min_value=1,
        value=3000,
        step=100
    )

# 工程計算函式
def calculate(diameter, speed, feed, depth):
    rpm = 1000 * speed / (math.pi * diameter)
    feed_rate = rpm * feed * Z
    time = L / feed_rate * 60

    if mode == "車削加工":
        mrr = 1000 * speed * feed * depth
    else:
        mrr = depth * ae * feed_rate

    return rpm, feed_rate, time, mrr

N, Vf, T, MRR = calculate(D, Vc, f, ap)

st.divider()
st.subheader("2. 計算結果")

a, b, c, d = st.columns(4)

a.metric("主軸轉速", f"{N:.0f} rpm")
b.metric("進給速度", f"{Vf:.2f} mm/min")
c.metric("理論加工時間", f"{T:.2f} 秒")
d.metric("材料移除率", f"{MRR / 1000:.2f} cm³/min")

# 機台限制檢查
if N > max_rpm:
    st.warning("計算轉速超過設定的機台最高轉速。")
else:
    st.caption("計算轉速未超過設定的機台最高轉速。")

if mode == "車削加工" and ap >= D / 2:
    st.warning("切削深度已達或超過工件半徑，請確認輸入條件。")

st.caption("轉速限制檢查不代表加工條件已通過完整安全評估。")

# 計算過程
with st.expander("查看計算過程"):

    st.write("主軸轉速")
    st.latex(
        rf"N = \frac{{1000 \times {Vc:g}}}"
        rf"{{\pi \times {D:g}}}"
        rf"\approx {N:.2f}"
    )

    st.write("進給速度")

    if mode == "車削加工":
        st.latex(
            rf"V_f = {N:.2f} \times {f:g}"
            rf"\approx {Vf:.2f}"
        )
    else:
        st.latex(
            rf"V_f = {N:.2f} \times {f:g}"
            rf"\times {Z} \approx {Vf:.2f}"
        )

    st.write("理論加工時間")
    st.latex(
        rf"T = \frac{{{L:g}}}{{{Vf:.2f}}}"
        rf"\times 60 \approx {T:.2f}"
    )

    st.write("材料移除率 (mm³/min)")

    if mode == "車削加工":
        st.latex(r"MRR \approx 1000V_cfa_p")
    else:
        st.latex(r"MRR = a_pa_eV_f")

    st.write(f"計算結果：{MRR:.2f} mm³/min")

st.divider()
st.subheader("3. 切削參數敏感度分析")

st.write("固定其他參數，觀察單一變數改變時的加工效率變化。")

variable = st.selectbox(
    "選擇分析變數",
    ["切削速度", "直徑", "進給量", "切削深度"]
)

base = {
    "切削速度": Vc,
    "直徑": D,
    "進給量": f,
    "切削深度": ap
}

unit = {
    "切削速度": "m/min",
    "直徑": "mm",
    "進給量": "mm/rev" if mode == "車削加工" else "mm/tooth",
    "切削深度": "mm"
}

x_label = f"{variable} ({unit[variable]})"

ratios = [0.5, 0.75, 1, 1.25, 1.5]
data = []

for ratio in ratios:

    value = base[variable] * ratio

    diameter = D
    speed = Vc
    feed = f
    depth = ap

    if variable == "切削速度":
        speed = value
    elif variable == "直徑":
        diameter = value
    elif variable == "進給量":
        feed = value
    elif variable == "切削深度":
        depth = value

    rpm, vf, time, mrr = calculate(
        diameter, speed, feed, depth
    )

    valid = True

    if mode == "車削加工" and depth >= diameter / 2:
        valid = False

    if mode == "銑削加工" and ae > diameter:
        valid = False

    if not valid:
        status = "幾何條件不符"
    elif rpm > max_rpm:
        status = "超過轉速限制"
    else:
        status = "未超過轉速限制"

    data.append({
        x_label: round(value, 6),
        "主軸轉速 (rpm)": round(rpm, 2),
        "進給速度 (mm/min)": round(vf, 2),
        "加工時間 (秒)": round(time, 2),
        "MRR (cm³/min)": round(mrr / 1000, 2),
        "條件檢查": status
    })

df = pd.DataFrame(data)

st.dataframe(
    df,
    hide_index=True,
    use_container_width=True
)

st.caption("比較範圍為原始參數的 50% 至 150%，僅供理論分析。")

# 選擇圖表分析項目
target = st.selectbox(
    "選擇圖表分析項目",
    [
        "主軸轉速 (rpm)",
        "進給速度 (mm/min)",
        "加工時間 (秒)",
        "MRR (cm³/min)"
    ]
)

st.line_chart(
    df,
    x=x_label,
    y=target,
    color="#234361"
)

# CSV 資料下載
csv = df.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    "下載分析結果 (CSV)",
    data=csv,
    file_name="cnc_analysis.csv",
    mime="text/csv"
)

st.divider()
st.subheader("4. 理論與實際加工時間比較")

st.write("輸入實際量測的加工時間，與理論計算結果進行比較。")

actual_time = st.number_input(
    "實際加工時間 (秒)，尚未量測請填 0",
    min_value=0.0,
    value=0.0
)

if actual_time > 0:

    difference = actual_time - T
    error = abs(difference) / T * 100

    a, b, c = st.columns(3)

    a.metric("理論時間", f"{T:.2f} 秒")
    b.metric("實際時間", f"{actual_time:.2f} 秒")
    c.metric("相對差異", f"{error:.2f}%")

    comparison = pd.DataFrame({
        "類型": ["理論加工時間", "實際加工時間"],
        "時間 (秒)": [T, actual_time]
    })

    st.bar_chart(
        comparison,
        x="類型",
        y="時間 (秒)",
        color="#234361"
    )

    st.write(f"實際與理論時間差：{difference:.2f} 秒")

    st.caption(
        "比較時應確認加工範圍一致。"
        "機台加減速、進退刀及非切削時間均可能造成差異。"
    )

else:
    st.caption("尚未輸入實際量測資料。")

st.divider()

with st.expander("工程計算公式"):

    st.write("主軸轉速")
    st.latex(r"N = \frac{1000V_c}{\pi D}")

    st.write("車削進給速度")
    st.latex(r"V_f = Nf")

    st.write("銑削進給速度")
    st.latex(r"V_f = Nf_zZ")

    st.write("理論加工時間（秒）")
    st.latex(r"T = \frac{L}{V_f}\times60")

    st.write("車削材料移除率（近似值）")
    st.latex(r"MRR \approx 1000V_cfa_p")

    st.write("銑削材料移除率")
    st.latex(r"MRR = a_pa_eV_f")

    st.write("相對差異百分比")
    st.latex(
        r"E = \frac{|T_{actual}-T_{theory}|}"
        r"{T_{theory}}\times100\%"
    )

st.caption(
    "本系統僅供機械加工學習及理論分析使用。"
    "假設單次、固定條件切削，不包含完整加工循環。"
    "實際加工須考量材料、刀具、機台及安全規範。"
)
