import streamlit as st
import numpy as np
import plotly.graph_objects as go
import sympy as sp

st.set_page_config(page_title="Easy Graph Calculator", layout="wide")

st.title("Easy Graph Calculator")
st.caption("함수식을 입력하고 [함수 추가]를 누르면 한 좌표평면에 그래프가 추가됩니다.")

st.info("""
사용법
1. 아래 입력칸에 함수를 입력하세요. 예: x**2, sin(x), cos(x), x+2
2. [함수 추가] 버튼을 누르세요.
3. 여러 함수를 추가하면 색이 다르게 표시됩니다.
4. 마우스 휠로 확대/축소, 드래그로 이동할 수 있습니다.
""")

x = sp.symbols("x")

if "functions" not in st.session_state:
    st.session_state.functions = []

if "expr" not in st.session_state:
    st.session_state.expr = ""

safe_dict = {
    "x": x,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "sqrt": sp.sqrt,
    "log": sp.log,
    "exp": sp.exp,
    "pi": sp.pi,
    "e": sp.E,
}

st.subheader("함수 입력")

col_input, col_add, col_clear = st.columns([5, 1.3, 1.3])

with col_input:
    expr = st.text_input(
        "함수식",
        value=st.session_state.expr,
        placeholder="예: x**2, sin(x), cos(x), x**3 - 2*x",
        label_visibility="collapsed",
    )
    st.session_state.expr = expr

with col_add:
    add_clicked = st.button("함수 추가", use_container_width=True)

with col_clear:
    clear_clicked = st.button("전체 삭제", use_container_width=True)

if add_clicked:
    f = st.session_state.expr.strip()
    if f:
        try:
            sp.sympify(f, locals=safe_dict)
            st.session_state.functions.append(f)
            st.session_state.expr = ""
            st.rerun()
        except Exception:
            st.error("함수식이 잘못되었습니다. 예: x**2, sin(x), cos(x)")

if clear_clicked:
    st.session_state.functions = []
    st.rerun()

st.subheader("계산기 버튼")

buttons = [
    ["x", "π", "e", "(", ")"],
    ["7", "8", "9", "+", "-"],
    ["4", "5", "6", "*", "/"],
    ["1", "2", "3", "**", "sqrt("],
    ["0", ".", "sin(", "cos(", "tan("],
    ["log(", "exp(", "←", "Clear"],
]

for row in buttons:
    cols = st.columns(len(row))
    for i, b in enumerate(row):
        if cols[i].button(b, use_container_width=True):
            if b == "Clear":
                st.session_state.expr = ""
            elif b == "←":
                st.session_state.expr = st.session_state.expr[:-1]
            elif b == "π":
                st.session_state.expr += "pi"
            else:
                st.session_state.expr += b
            st.rerun()

st.subheader("그래프")

x_min, x_max = -10, 10
xs = np.linspace(x_min, x_max, 1500)

fig = go.Figure()

for f in st.session_state.functions:
    try:
        expr_sym = sp.sympify(f, locals=safe_dict)
        func = sp.lambdify(x, expr_sym, "numpy")
        ys = func(xs)

        if np.isscalar(ys):
            ys = np.full_like(xs, ys, dtype=float)

        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="lines",
                name=f"y = {f}",
                line=dict(width=3),
            )
        )
    except Exception:
        st.warning(f"그래프로 그릴 수 없는 함수: {f}")

fig.update_layout(
    height=650,
    dragmode="pan",
    hovermode="x unified",
    legend=dict(title="함수 색상"),
    xaxis=dict(title="x", zeroline=True, showgrid=True),
    yaxis=dict(title="y", zeroline=True, showgrid=True),
    margin=dict(l=40, r=40, t=40, b=40),
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config={
        "scrollZoom": True,
        "displayModeBar": True,
    },
)

st.subheader("추가된 함수")

if st.session_state.functions:
    for i, f in enumerate(st.session_state.functions, start=1):
        st.write(f"{i}. y = {f}")
else:
    st.write("아직 추가된 함수가 없습니다.")
