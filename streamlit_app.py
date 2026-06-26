import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.patches import FancyBboxPatch
from cycler import cycler
import os, re, math, json
from collections import defaultdict
matplotlib.use('Agg')

st.set_page_config(layout="wide", page_title="Steam Network Dashboard", page_icon="🔥")

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results_unzipped", "results")
ALL_CASES = ["Case A", "Case B", "Case C"]

# ==================== VISUAL THEME (applies to every chart in the app) ====================
PALETTE = ["#3b6fe0", "#00b894", "#ff8c2b", "#e84393", "#9b5de5", "#00b4d8", "#fdcb2e"]
INK = "#1e2742"
MUTED = "#6b7689"

matplotlib.rcParams.update({
    "figure.dpi": 130,
    "savefig.dpi": 130,
    "figure.facecolor": "#ffffff",
    "axes.facecolor": "#fbfcfe",
    "axes.edgecolor": "#d4dbe8",
    "axes.linewidth": 1.0,
    "axes.labelcolor": INK,
    "axes.labelsize": 11,
    "axes.labelweight": "medium",
    "axes.titlecolor": INK,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlepad": 12,
    "axes.grid": True,
    "axes.axisbelow": True,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "grid.color": "#e7ecf5",
    "grid.linewidth": 0.9,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "text.color": INK,
    "font.size": 10,
    "font.family": "DejaVu Sans",
    "legend.frameon": False,
    "legend.fontsize": 9.5,
    "lines.linewidth": 2.2,
    "lines.markersize": 6,
    "axes.prop_cycle": cycler(color=PALETTE),
})


def styled_fig(figsize=(7, 4)):
    """A figure pre-styled for the dashboard theme."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor("#ffffff")
    return fig, ax


# ==================== PAGE STYLING ====================
st.markdown("""
<style>
    .block-container { padding-top: 2.2rem; }
    /* Hero banner */
    .hero {
        background: linear-gradient(120deg, #13132a 0%, #1f2a55 55%, #2b3f7a 100%);
        border-radius: 16px; padding: 22px 28px; margin-bottom: 18px;
        box-shadow: 0 8px 30px rgba(20,30,70,0.25);
        border: 1px solid rgba(120,150,255,0.18);
    }
    .hero h1 { color:#ffffff; font-size: 1.6rem; margin:0; font-weight:700; letter-spacing:-0.3px; }
    .hero p  { color:#aebbe6; margin:4px 0 0 0; font-size:0.92rem; }
    .hero .pill { display:inline-block; background:rgba(0,200,100,0.16); color:#3ff09a;
        border:1px solid rgba(0,200,100,0.4); padding:2px 10px; border-radius:20px;
        font-size:0.72rem; font-weight:600; margin-right:6px; }
    /* KPI cards */
    .kpi {
        background:#ffffff; border:1px solid #e3e9f3; border-radius:14px;
        padding:14px 16px; height:100%;
        box-shadow:0 2px 10px rgba(30,40,80,0.05);
        border-left:4px solid var(--ac,#3b6fe0);
    }
    .kpi .lbl { color:#7a8499; font-size:0.72rem; font-weight:600; text-transform:uppercase; letter-spacing:0.4px; }
    .kpi .val { color:#1e2742; font-size:1.7rem; font-weight:700; line-height:1.1; margin-top:3px; }
    .kpi .sub { color:#9aa3b5; font-size:0.72rem; margin-top:2px; }
    /* Prediction result card */
    .pred-card {
        background:linear-gradient(135deg,#0c8a4b 0%,#00b894 100%);
        border-radius:16px; padding:20px 24px; color:#fff;
        box-shadow:0 8px 26px rgba(0,180,140,0.3);
    }
    .pred-card.warn { background:linear-gradient(135deg,#b8860b 0%,#e8a72b 100%); box-shadow:0 8px 26px rgba(230,160,40,0.3);}
    .pred-card.fail { background:linear-gradient(135deg,#b02a37 0%,#e8455a 100%); box-shadow:0 8px 26px rgba(230,70,90,0.3);}
    .pred-card .big { font-size:2.6rem; font-weight:800; line-height:1; }
    .pred-card .unit { font-size:1rem; font-weight:600; opacity:0.85; }
    .pred-card .row { display:flex; justify-content:space-between; margin-top:6px; font-size:0.85rem; opacity:0.95; }
    .margin-bar { height:9px; border-radius:6px; background:rgba(255,255,255,0.25); margin-top:8px; overflow:hidden; }
    .margin-bar > div { height:100%; border-radius:6px; background:#ffffff; }
    .section-h { font-size:1.05rem; font-weight:700; color:#1e2742; margin:6px 0 2px 0; }
    .section-sub { color:#8a93a6; font-size:0.82rem; margin-bottom:8px; }
</style>
""", unsafe_allow_html=True)


def kpi_card(label, value, sub="", accent="#3b6fe0"):
    return f"""<div class="kpi" style="--ac:{accent}">
        <div class="lbl">{label}</div>
        <div class="val">{value}</div>
        <div class="sub">{sub}</div></div>"""


FEATURE_COLS = ["m_dot", "P_in", "P_min", "L_ft", "Leq_ft", "T_F", "n_el", "n_loops"]
FEATURE_NICE = {
    "m_dot": "Mass flow", "P_in": "Inlet pressure", "P_min": "Min pressure",
    "L_ft": "Pipe length", "Leq_ft": "Equiv. length", "T_F": "Temperature",
    "n_el": "Elbows", "n_loops": "Expansion loops",
}


@st.cache_data(show_spinner=False)
def train_viz_model(history_json):
    """Train an RF surrogate on the logged run history for the ML dashboard visuals.
    Returns a dict with the in/out-of-fold predictions, metrics and feature importances."""
    history = json.loads(history_json)
    if len(history) < 5:
        return None
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import r2_score, mean_absolute_error

    rows = []
    for e in history:
        rows.append({
            "m_dot": e.get("m_dot_lb_hr", 0), "P_in": e.get("P_in_psig", 0),
            "P_min": e.get("P_min", 0), "L_ft": e.get("L_ft", 0),
            "Leq_ft": e.get("Leq_ft", 0), "T_F": e.get("T_F", 390),
            "n_el": e.get("n_el", 2), "n_loops": e.get("n_loops", 0),
            "dP_actual": e.get("dP_psi", 0),
        })
    df = pd.DataFrame(rows).dropna()
    X = df[FEATURE_COLS].values
    y = df["dP_actual"].values

    scaler = StandardScaler()
    X_all = scaler.fit_transform(X)

    # honest held-out metrics
    Xtr, Xte, ytr, yte = train_test_split(X_all, y, test_size=0.2, random_state=42)
    holdout = RandomForestRegressor(n_estimators=80, max_depth=10, random_state=42, n_jobs=-1)
    holdout.fit(Xtr, ytr)
    yte_pred = holdout.predict(Xte)
    test_r2 = float(r2_score(yte, yte_pred)) if len(yte) > 1 else None
    test_mae = float(mean_absolute_error(yte, yte_pred))

    # full model for in-sample plots + tree-variance uncertainty + importances
    full = RandomForestRegressor(n_estimators=120, max_depth=12, random_state=42, n_jobs=-1)
    full.fit(X_all, y)
    preds = full.predict(X_all)
    tree_preds = np.stack([t.predict(X_all) for t in full.estimators_])
    uncertainty = tree_preds.std(axis=0)
    importances = full.feature_importances_

    return {
        "y": y.tolist(), "preds": preds.tolist(),
        "residuals": (y - preds).tolist(),
        "uncertainty": uncertainty.tolist(),
        "importances": importances.tolist(),
        "test_r2": test_r2, "test_mae": test_mae,
        "n": int(len(df)), "n_train": int(len(Xtr)), "n_test": int(len(Xte)),
        "dP_values": y.tolist(),
        "diameters": [e.get("D_nominal", 18) for e in history][:len(df)],
    }

# ---------- helpers ----------
def load_results():
    all_exp = {}
    all_hyd = {}
    for case in ALL_CASES:
        fn = case.replace(" ", "_") + "_results.xlsx"
        p = os.path.join(RESULTS_DIR, fn.replace("_", " "))
        if not os.path.exists(p):
            p = os.path.join(RESULTS_DIR, fn)
        if os.path.exists(p):
            xls = pd.ExcelFile(p)
            for s in xls.sheet_names:
                df = pd.read_excel(xls, s)
                if "Expansion" in s:
                    all_exp[case] = df
                else:
                    all_hyd[case] = df
    summary_xls = os.path.join(RESULTS_DIR, "All_Cases_Summary.xlsx")
    if os.path.exists(summary_xls):
        exp_all = pd.read_excel(summary_xls, sheet_name="Expansion_All")
        hyd_all = pd.read_excel(summary_xls, sheet_name="Hydraulics_All")
    else:
        exp_all = pd.concat(all_exp.values(), ignore_index=True) if all_exp else pd.DataFrame()
        hyd_all = pd.concat(all_hyd.values(), ignore_index=True) if all_hyd else pd.DataFrame()
    return all_exp, all_hyd, exp_all, hyd_all

def load_map(case):
    for folder in [RESULTS_DIR, os.path.dirname(__file__)]:
        for name in [case, case.replace(" ", "_")]:
            fn = f"{name}_map.png"
            p = os.path.join(folder, fn)
            if os.path.exists(p):
                return p
    return None

# ---------- equation engine ----------
def _safe_eval(expr, context):
    allowed = {
        "np": np, "math": math, "log": math.log, "log10": math.log10,
        "exp": math.exp, "abs": abs, "sqrt": math.sqrt, "pi": math.pi,
        "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "min": min, "max": max, "sum": sum,
    }
    allowed.update(context)
    try:
        return float(eval(expr, {"__builtins__": {}}, allowed))
    except Exception as e:
        st.error(f"Equation error: {e}")
        return 0.0

@st.cache_data
def compute_hydraulics_with_eqs(params, eqs):
    """Compute hydraulics for each case using dynamic equations."""
    rho = params["density"]
    mu = params["viscosity"]
    rows = []
    for case in ALL_CASES:
        down_boiler = {"Case A": "Boiler B", "Case B": "Boiler A", "Case C": "Boiler B"}[case]
        live = "Boiler A" if down_boiler == "Boiler B" else "Boiler B"
        P_boiler = params["pressureA"] if live == "Boiler A" else params["pressureB"]
        buildings = [f"Bldg {i}" for i in range(1, 8)]
        loads = {f"Bldg {i}": {"m": params[f"massflow{i}"], "p_min": params[f"pressure{i}"]} for i in range(1, 8)}
        pipe_lengths = {k[8:]: v for k, v in params.items() if k.startswith("length")}
        pipe_db = {}
        pipe_map = [
            ("Boiler A", "Bldg 2"), ("Boiler A", "Bldg 5"),
            ("Bldg 2", "Bldg 1"), ("Bldg 2", "Bldg 4"),
            ("Bldg 1", "Bldg 3"), ("Bldg 4", "Bldg 5"),
            ("Bldg 4", "Bldg 6"), ("Bldg 6", "Bldg 7"),
            ("Bldg 3", "Bldg 4"), ("Boiler B", "Bldg 3"),
            ("Boiler B", "Bldg 6"), ("Bldg 5", "Bldg 7"),
        ]
        pipe_var_map = {
            ("Boiler A", "Bldg 2"): "lengthAto2", ("Boiler A", "Bldg 5"): "lengthAto5",
            ("Boiler B", "Bldg 3"): "lengthBto3", ("Boiler B", "Bldg 6"): "lengthBto6",
            ("Bldg 2", "Bldg 1"): "length2to1", ("Bldg 2", "Bldg 4"): "length2to4",
            ("Bldg 1", "Bldg 3"): "length1to3", ("Bldg 4", "Bldg 3"): "length4to3",
            ("Bldg 4", "Bldg 6"): "length4to6", ("Bldg 4", "Bldg 5"): "length4to5",
            ("Bldg 5", "Bldg 7"): "length5to7", ("Bldg 7", "Bldg 6"): "length7to6",
        }
        for (a, b), vn in pipe_var_map.items():
            k = tuple(sorted((a, b)))
            pipe_db[k] = {"L": params.get(vn, 3000), "elbows": params.get("n_el", 2)}

        out_pipes_map = {
            "Case A": [tuple(sorted(("Bldg 6", "Bldg 7")))],
            "Case B": [tuple(sorted(("Bldg 5", "Bldg 7")))],
            "Case C": [tuple(sorted(("Bldg 5", "Bldg 7")))],
        }
        T_pipe = params.get("temperature", 390)
        P_node = {live: P_boiler}
        for bldg, info in loads.items():
            m = info["m"]
            p_min = info["p_min"]
            Leq = pipe_db.get(tuple(sorted((live, bldg))), {}).get("L", 3000)
            D = params.get("diameter", 1.5)
            A_cs = np.pi * D**2 / 4
            m_dot_s = m / 3600.0
            v = m_dot_s / (rho * A_cs) if A_cs > 0 else 0
            Re = _safe_eval(eqs.get("Re", "density*diameter*velocity/viscosity"),
                            {"density": rho, "diameter": D, "velocity": v, "viscosity": mu, "roughness": params.get("roughness", 5e-5)})
            A_ch = _safe_eval(eqs.get("A_churchill", "(2.457*log(1/((7/Re)**0.9+0.27*(roughness/diameter))))**16"),
                              {"Re": Re, "diameter": D, "roughness": params.get("roughness", 5e-5)})
            B_ch = _safe_eval(eqs.get("B_churchill", "(37350/Re)**16"),
                              {"Re": Re})
            f_val = _safe_eval(eqs.get("f_churchill", "2*((8/Re)**12+(1/(A+B)**1.5))**(1/12)"),
                               {"Re": Re, "A": A_ch, "B": B_ch})
            dP = _safe_eval(eqs.get("dP_eq", "2*f*length*density*velocity**2/(144*diameter)"),
                            {"f": f_val, "length": Leq, "density": rho, "velocity": v, "diameter": D})
            P_out = P_node.get(live, P_boiler) - dP
            rows.append({
                "Case": case, "From": live, "To": bldg,
                "T_F": T_pipe, "m_dot_lb_hr": m,
                "P_in_psig": P_node.get(live, P_boiler),
                "Leq_ft": Leq, "D_ft": D,
                "v_ft_s": v, "Re": Re,
                "f": f_val, "dP_psi": dP,
                "P_out_psig": P_out, "P_min": p_min,
            })
    return pd.DataFrame(rows)

# ---------- UI ----------
st.markdown("""
<div class="hero">
  <span class="pill">● LIVE</span><span class="pill" style="background:rgba(120,150,255,0.16);color:#9ab4ff;border-color:rgba(120,150,255,0.4)">ML SURROGATE</span>
  <h1>Steam Network Analysis Dashboard</h1>
  <p>Dynamic pipe hydraulics &nbsp;·&nbsp; thermal expansion &nbsp;·&nbsp; self-learning diameter prediction</p>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Run Solver", "Results Viewer", "Charts", "Network Maps", "Inputs & Equations"]
)

# ========== TAB 5: Inputs & Equations ==========
with tab5:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("System Parameters")
        pressureA = st.number_input("Boiler A Pressure (psig)", 100, 500, 225, key="pA")
        pressureB = st.number_input("Boiler B Pressure (psig)", 100, 500, 235, key="pB")
        massflowA = st.number_input("Boiler A Mass Flow (lb/hr)", 100000, 2000000, 700000, step=10000, key="mfA")
        massflowB = st.number_input("Boiler B Mass Flow (lb/hr)", 100000, 2000000, 680000, step=10000, key="mfB")
        temperature = st.number_input("Saturation Temp (F)", 300, 500, 390, key="temp")
        density = st.number_input("Steam Density (lb/ft^3)", 0.1, 2.0, 0.51, 0.01, format="%.3f", key="dens")
        viscosity = st.number_input("Viscosity (lb/ft*s)", 0.000001, 0.001, 0.000014, 0.000001, format="%.6f", key="visc")
        diameter = st.number_input("Pipe Inner Diameter (ft)", 0.5, 3.0, 1.5, 0.1, key="Dia")
        roughness = st.number_input("Roughness (ft)", 0.000001, 0.01, 0.000164, 0.000001, format="%.6f", key="rough")
        n_el = st.number_input("Elbows per pipe section", 0, 20, 2, key="nel")
        n_loops = st.number_input("Expansion Loops per pipe", 0, 20, 3, key="nloop")

    with col2:
        st.subheader("Building Pressures & Flows")
        bldg_cols = st.columns(2)
        bldg_data = {}
        for i in range(1, 8):
            with bldg_cols[0 if i <= 4 else 1]:
                st.markdown(f"**Bldg {i}**")
                mf = st.number_input(f"Flow B{i} (lb/hr)", 10000, 500000, [80000, 100000, 70000, 75000, 120000, 125000, 70000][i-1], step=5000, key=f"mf{i}")
                pm = st.number_input(f"P_min B{i} (psig)", 0, 300, [75, 100, 100, 100, 100, 135, 100][i-1], key=f"pm{i}")
                bldg_data[f"massflow{i}"] = mf
                bldg_data[f"pressure{i}"] = pm

        st.subheader("Pipe Lengths (ft)")
        pcols = st.columns(3)
        pipe_lengths = {}
        pipe_names = [
            ("A-5", "lengthAto5", 3000), ("A-2", "lengthAto2", 4000),
            ("B-3", "lengthBto3", 3000), ("B-6", "lengthBto6", 6000),
            ("2-1", "length2to1", 9000), ("2-4", "length2to4", 3500),
            ("1-3", "length1to3", 4000), ("4-3", "length4to3", 5000),
            ("4-6", "length4to6", 3500), ("4-5", "length4to5", 8000),
            ("5-7", "length5to7", 4000), ("7-6", "length7to6", 7000),
        ]
        for idx, (label, varname, default) in enumerate(pipe_names):
            with pcols[idx % 3]:
                pipe_lengths[varname] = st.number_input(f"{label} (ft)", 500, 20000, default, key=f"pl_{varname}")

    st.divider()
    st.subheader("Dynamic Equations")
    st.info("Edit any equation below. Use Python syntax. Variables: density, diameter, velocity, viscosity, Re, A, B, f, length, roughness")
    eq_cols = st.columns(2)
    default_eqs = {
        "Re": "density*diameter*velocity/viscosity",
        "A_churchill": "(2.457*log(1/((7/Re)**0.9+0.27*(roughness/diameter))))**16",
        "B_churchill": "(37350/Re)**16",
        "f_churchill": "2*((8/Re)**12+(1/(A+B)**1.5))**(1/12)",
        "dP_eq": "2*f*length*density*velocity**2/(144*diameter)",
    }
    eqs = {}
    for idx, (k, v) in enumerate(default_eqs.items()):
        with eq_cols[0 if idx < 3 else 1]:
            eqs[k] = st.text_area(k, v, key=f"eq_{k}", height=70)

params = {
    "pressureA": pressureA, "pressureB": pressureB,
    "massflowA": massflowA, "massflowB": massflowB,
    "temperature": temperature, "density": density,
    "viscosity": viscosity, "diameter": diameter,
    "roughness": roughness, "n_el": n_el, "n_loops": n_loops,
    **bldg_data, **pipe_lengths,
}

# ========== TAB 2: Results Viewer ==========
with tab2:
    all_exp, all_hyd, exp_all, hyd_all = load_results()
    st.subheader("All Cases - Expansion Data")
    if not exp_all.empty:
        st.dataframe(exp_all, use_container_width=True, height=400)
    else:
        st.warning("No expansion results found.")

    st.subheader("All Cases - Hydraulics Data")
    if not hyd_all.empty:
        st.dataframe(hyd_all, use_container_width=True, height=400)
    else:
        st.warning("No hydraulics results found.")

    for case in ALL_CASES:
        with st.expander(f"{case} - Raw Data"):
            c1, c2 = st.columns(2)
            if case in all_exp:
                c1.dataframe(all_exp[case], use_container_width=True)
            else:
                c1.info("No expansion data")
            if case in all_hyd:
                c2.dataframe(all_hyd[case], use_container_width=True)
            else:
                c2.info("No hydraulics data")

# ========== TAB 3: Charts ==========
with tab3:
    st.subheader("Charts from Pre-Computed Results")

    if not hyd_all.empty:
        chart_type = st.selectbox("Chart Type", [
            "Pressure Drop per Case",
            "Outlet Pressure vs Building",
            "Mass Flow per Pipe Segment",
            "Thermal Expansion per Pipe",
            "Equivalent Length Comparison",
            "Reynolds Number Overview",
            "Friction Factor Overview",
        ])

        fig, ax = plt.subplots(figsize=(10, 5))

        if chart_type == "Pressure Drop per Case":
            for case in ALL_CASES:
                sub = hyd_all[hyd_all["Case"] == case]
                if not sub.empty:
                    ax.bar(sub["To"] + "_" + case, sub["dP_psi"], label=case, alpha=0.7)
            ax.set_ylabel("Pressure Drop (psi)")
            ax.set_title("Pressure Drop per Pipe Segment by Case")
            ax.tick_params(axis='x', rotation=45)
            ax.legend()

        elif chart_type == "Outlet Pressure vs Building":
            x = np.arange(len(ALL_CASES))
            w = 0.25
            for idx, case in enumerate(ALL_CASES):
                sub = hyd_all[hyd_all["Case"] == case]
                if not sub.empty:
                    for j, (_, row) in enumerate(sub.iterrows()):
                        off = (j - len(sub) // 2) * w * 0.3
                        ax.bar(idx + off, row["P_out_psig"], w * 0.3, label=f"{row['To']}" if idx == 0 else "")
            ax.set_xticks(x)
            ax.set_xticklabels(ALL_CASES)
            ax.set_ylabel("P_out (psig)")
            ax.set_title("Outlet Pressure per Building by Case")
            if "P_min" in hyd_all.columns:
                for _, row in hyd_all.iterrows():
                    ax.axhline(y=row["P_min"], color='red', linestyle='--', alpha=0.3)
            ax.legend()

        elif chart_type == "Mass Flow per Pipe Segment":
            for case in ALL_CASES:
                sub = hyd_all[hyd_all["Case"] == case]
                if not sub.empty:
                    labels = sub.apply(lambda r: f"{r['From']}-{r['To']}", axis=1)
                    ax.barh(labels, sub["m_dot_lb_hr"], label=case, alpha=0.7)
            ax.set_xlabel("Mass Flow (lb/hr)")
            ax.set_title("Mass Flow per Pipe Segment by Case")
            ax.legend()

        elif chart_type == "Thermal Expansion per Pipe":
            if "DeltaL_ft" in exp_all.columns:
                for case in ALL_CASES:
                    sub = exp_all[exp_all["Case"] == case]
                    if not sub.empty:
                        labels = sub.apply(lambda r: f"{r['From']}-{r['To']}", axis=1)
                        ax.barh(labels, sub["DeltaL_ft"], label=case, alpha=0.7)
                ax.set_xlabel("Thermal Expansion (ft)")
                ax.set_title("Thermal Expansion per Pipe Segment")
                ax.legend()

        elif chart_type == "Equivalent Length Comparison":
            if "L_ft" in exp_all.columns and "Leq_ft" in exp_all.columns:
                sub = exp_all[exp_all["Status"] == "ACTIVE"]
                if not sub.empty:
                    labels = sub.apply(lambda r: f"{r['From']}-{r['To']}", axis=1)
                    x = np.arange(len(sub))
                    w = 0.35
                    ax.bar(x - w/2, sub["L_ft"], w, label="Pipe Length", alpha=0.8)
                    ax.bar(x + w/2, sub["Leq_ft"], w, label="Equivalent Length", alpha=0.8)
                    ax.set_xticks(x)
                    ax.set_xticklabels(labels, rotation=45, ha="right")
                    ax.set_ylabel("Length (ft)")
                    ax.set_title("Pipe Length vs Equivalent Length")
                    ax.legend()

        elif chart_type == "Reynolds Number Overview":
            for case in ALL_CASES:
                sub = hyd_all[hyd_all["Case"] == case]
                if not sub.empty:
                    labels = sub.apply(lambda r: f"{r['From']}-{r['To']}", axis=1)
                    ax.plot(labels, sub["Re"], marker='o', label=case)
            ax.set_ylabel("Reynolds Number")
            ax.set_title("Reynolds Number per Pipe Segment")
            ax.tick_params(axis='x', rotation=45)
            ax.legend()

        elif chart_type == "Friction Factor Overview":
            for case in ALL_CASES:
                sub = hyd_all[hyd_all["Case"] == case]
                if not sub.empty:
                    labels = sub.apply(lambda r: f"{r['From']}-{r['To']}", axis=1)
                    ax.plot(labels, sub["f"], marker='s', label=case)
            ax.set_ylabel("Friction Factor f")
            ax.set_title("Friction Factor per Pipe Segment")
            ax.tick_params(axis='x', rotation=45)
            ax.legend()

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.warning("No results loaded. Run the solver or ensure results files exist.")

# ========== TAB 4: Network Maps ==========
with tab4:
    st.subheader("Network Flow Maps")
    for case in ALL_CASES:
        with st.container():
            st.markdown(f"**{case}**")
            map_path = load_map(case)
            if map_path:
                try:
                    with open(map_path, "rb") as f:
                        img_data = f.read()
                    st.image(img_data, use_container_width=True)
                except Exception:
                    try:
                        st.image(map_path, use_container_width=True)
                    except Exception:
                        st.info(f"Could not display map for {case}")
            else:
                st.info(f"No map found for {case}")

# ========== TAB 1: Run Solver ==========
with tab1:
    sub_tabs = st.tabs(["Run Simulation", "ML Learning Dashboard"])

    # -------- RUN SIMULATION --------
    with sub_tabs[0]:
        st.subheader("Run Solver with Current Inputs")
        use_ml = st.checkbox("Use ML surrogate model (predicts diameter instead of trial loop)", value=False)

        if st.button("Run Simulation", type="primary"):
            with st.spinner("Running solver..."):
                try:
                    import importlib, sys
                    if 'smartlogic' in sys.modules:
                        del sys.modules['smartlogic']
                    import smartlogic
                except ImportError as e:
                    st.error(f"Cannot import smartlogic: {e}")
                    st.stop()
                try:
                    smartlogic.pressureA = params["pressureA"]
                    smartlogic.pressureB = params["pressureB"]
                    smartlogic.massflowA = params["massflowA"]
                    smartlogic.massflowB = params["massflowB"]
                    smartlogic.roughness = params["roughness"]
                    for i in range(1, 8):
                        setattr(smartlogic, f"pressure{i}", params.get(f"pressure{i}", 100))
                        setattr(smartlogic, f"massflow{i}", params.get(f"massflow{i}", 80000))
                    for vn, val in pipe_lengths.items():
                        setattr(smartlogic, vn, val)
                    for n in ["Boiler A", "Boiler B"]:
                        if n == "Boiler A":
                            smartlogic.nodes[n]["P_psig"] = params["pressureA"]
                        else:
                            smartlogic.nodes[n]["P_psig"] = params["pressureB"]
                    for i in range(1, 8):
                        name = f"Bldg {i}"
                        if name in smartlogic.nodes:
                            smartlogic.nodes[name]["m_dot_lb_hr"] = params.get(f"massflow{i}", 80000)
                            smartlogic.nodes[name]["P_min"] = params.get(f"pressure{i}", 100)

                    exp_df, hyd_df = smartlogic.run_all_cases(use_ml=use_ml)
                    st.success("Simulation completed successfully!")
                    st.dataframe(exp_df, use_container_width=True)
                    st.dataframe(hyd_df, use_container_width=True)

                    out = os.path.join(os.path.dirname(__file__), "streamlit_output.xlsx")
                    with pd.ExcelWriter(out) as writer:
                        exp_df.to_excel(writer, sheet_name="Expansion_All", index=False)
                        hyd_df.to_excel(writer, sheet_name="Hydraulics_All", index=False)
                    st.info(f"Results saved to {out}")
                except Exception as e:
                    st.error(f"Solver error: {e}")
                    import traceback
                    st.code(traceback.format_exc())

        st.divider()
        st.subheader("Quick Hydraulics (Dynamic Equations)")
        if st.button("Compute Quick Hydraulics"):
            df = compute_hydraulics_with_eqs(params, eqs)
            st.dataframe(df, use_container_width=True)
            fig, ax = plt.subplots(figsize=(10, 5))
            for case in ALL_CASES:
                sub = df[df["Case"] == case]
                ax.plot(sub["To"], sub["P_out_psig"], marker='o', label=case)
            ax.axhline(y=100, color='r', linestyle='--', alpha=0.5, label="Min Pressure (100 psig)")
            ax.set_ylabel("P_out (psig)")
            ax.set_title("Outlet Pressure by Building")
            ax.legend()
            st.pyplot(fig)
            plt.close(fig)

    # -------- ML LEARNING DASHBOARD --------
    with sub_tabs[1]:
        st.markdown("""
        <div class="hero" style="background:linear-gradient(120deg,#0e2a22 0%,#0c8a4b 60%,#00b894 100%);">
          <span class="pill">SELF-LEARNING</span>
          <h1>ML Surrogate Model</h1>
          <p>Every solver run is logged &nbsp;·&nbsp; a Random Forest learns to predict pressure drop &amp; optimal pipe diameter</p>
        </div>
        """, unsafe_allow_html=True)

        try:
            import smartlogic as sm
        except Exception:
            sm = None

        if sm is None or not sm._ml_available():
            st.warning("⚠️ scikit-learn is not installed. ML features require:  `pip install scikit-learn`")
        else:
            history = sm.load_run_history()
            viz = train_viz_model(json.dumps(history)) if history else None

            # ===================== PREDICTION STUDIO =====================
            st.markdown('<div class="section-h">🎯 Prediction Studio</div>'
                        '<div class="section-sub">Build your pipe network on the left, set the duty on the right, then predict the required diameter.</div>',
                        unsafe_allow_html=True)

            import pipe_editor_3d as ped
            from json import loads as jloads

            if "ped_state" not in st.session_state:
                st.session_state.ped_state = None
            if "ml_pred" not in st.session_state:
                st.session_state.ml_pred = None

            ed_col1, ed_col2 = st.columns([3, 2])
            with ed_col1:
                pipe_result = ped.render_pipe_editor(height=520, initial_state=st.session_state.ped_state)
                st.caption("🖱 Click elements to select · Drag to pan · Scroll to zoom")

            with ed_col2:
                pc1, pc2 = st.columns(2)
                pred_m = pc1.number_input("Mass Flow (lb/hr)", 10000, 2000000, 450000, step=10000, key="pred_m")
                pred_pin = pc2.number_input("P_in (psig)", 50, 500, 225, key="pred_pin")
                pred_pmin = pc1.number_input("P_min (psig)", 0, 300, 100, key="pred_pmin")
                pred_t = pc2.number_input("Temp (°F)", 300, 500, 390, key="pred_t")

                if pipe_result:
                    try:
                        pd_data = jloads(pipe_result)
                        st.session_state.ped_state = pd_data
                        pd_L = pd_data.get("L_ft", 4000)
                        pd_el = pd_data.get("n_el", 2)
                        pd_loops = pd_data.get("n_loops", 0)
                    except Exception:
                        pd_L, pd_el, pd_loops = 4000, 2, 0
                else:
                    pd_L, pd_el, pd_loops = 4000, 2, 0

                st.markdown(
                    f"<div style='display:flex;gap:6px;margin:4px 0 8px'>"
                    f"<span class='pill' style='background:rgba(60,110,255,.14);color:#3b6fe0;border-color:rgba(60,110,255,.35)'>L = {pd_L:,.0f} ft</span>"
                    f"<span class='pill' style='background:rgba(0,184,148,.14);color:#00966f;border-color:rgba(0,184,148,.35)'>{pd_el} elbows</span>"
                    f"<span class='pill' style='background:rgba(255,140,43,.14);color:#d97216;border-color:rgba(255,140,43,.35)'>{pd_loops} loops</span>"
                    f"</div>", unsafe_allow_html=True)

                if st.button("⚡ Predict Required Diameter", key="ml_predict_btn", use_container_width=True, type="primary"):
                    dia, dP = sm.ml_predict_diameter(pred_m, pred_pin, pred_pmin, pd_L, 5560,
                                                     pred_t, n_el=pd_el, n_loops=pd_loops)
                    st.session_state.ml_pred = {"dia": dia, "dP": dP, "pin": pred_pin, "pmin": pred_pmin}

                pred = st.session_state.ml_pred
                if pred and pred["dia"]:
                    dia, dP, pin, pmin = pred["dia"], pred["dP"], pred["pin"], pred["pmin"]
                    nominal = min([18, 20, 24], key=lambda d: abs(d - dia))
                    p_out = pin - dP
                    margin = p_out - pmin
                    span = max(pin - pmin, 1)
                    fill = max(0, min(100, margin / span * 100))
                    if margin >= 10:
                        cls, verdict = "", f"✓ Meets P_min with {margin:.1f} psi to spare"
                    elif margin >= 0:
                        cls, verdict = "warn", f"⚠ Tight — only {margin:.1f} psi above P_min"
                    else:
                        cls, verdict = "fail", f"✗ Fails P_min by {abs(margin):.1f} psi"
                    st.markdown(f"""
                    <div class="pred-card {cls}">
                      <div style="opacity:.85;font-size:.78rem;font-weight:600;letter-spacing:.5px">RECOMMENDED NOMINAL DIAMETER</div>
                      <div class="big">{nominal}<span class="unit">″</span> &nbsp;<span style="font-size:1rem;font-weight:600;opacity:.8">(model: {dia:.1f}″)</span></div>
                      <div class="row"><span>Predicted ΔP</span><b>{dP:.2f} psi</b></div>
                      <div class="row"><span>Estimated P_out</span><b>{p_out:.1f} psig</b></div>
                      <div class="row"><span>Required P_min</span><b>{pmin:.0f} psig</b></div>
                      <div class="margin-bar"><div style="width:{fill:.0f}%"></div></div>
                      <div style="margin-top:8px;font-weight:600;font-size:.85rem">{verdict}</div>
                    </div>""", unsafe_allow_html=True)
                elif pred and not pred["dia"]:
                    st.warning("Not enough training data. Run the solver at least 5 times first.")

            st.divider()

            # ===================== KPI ROW =====================
            st.markdown('<div class="section-h">📈 Model Performance</div>', unsafe_allow_html=True)
            if viz:
                k1, k2, k3, k4 = st.columns(4)
                r2 = viz["test_r2"]
                r2_txt = f"{r2:.3f}" if r2 is not None else "N/A"
                acc = f"{max(0, r2) * 100:.1f}%" if r2 is not None else "—"
                k1.markdown(kpi_card("Runs Logged", f'{viz["n"]:,}', "training samples", "#3b6fe0"), unsafe_allow_html=True)
                k2.markdown(kpi_card("Train / Test", f'{viz["n_train"]} / {viz["n_test"]}', "80 / 20 split", "#9b5de5"), unsafe_allow_html=True)
                k3.markdown(kpi_card("R² (held-out)", r2_txt, f"≈ {acc} explained", "#00b894"), unsafe_allow_html=True)
                k4.markdown(kpi_card("Mean Abs. Error", f'{viz["test_mae"]:.2f}', "psi on ΔP", "#ff8c2b"), unsafe_allow_html=True)
            else:
                st.info("Need ≥5 logged runs to train the surrogate. Run the solver a few times first.")

            # ===================== CHART GRID =====================
            if viz:
                y = np.array(viz["y"]); preds = np.array(viz["preds"])
                resid = np.array(viz["residuals"]); unc = np.array(viz["uncertainty"])

                g1, g2 = st.columns(2)

                # --- Actual vs Predicted ---
                with g1:
                    fig, ax = styled_fig((6.4, 4.2))
                    lo, hi = float(min(y.min(), preds.min())), float(max(y.max(), preds.max()))
                    pad = (hi - lo) * 0.05
                    ax.fill_between([lo - pad, hi + pad], [lo - pad - 1, hi + pad - 1],
                                    [lo - pad + 1, hi + pad + 1], color="#3b6fe0", alpha=0.10, label="±1 psi band")
                    sc = ax.scatter(y, preds, c=unc, cmap="viridis", s=26, alpha=0.8,
                                    edgecolors="white", linewidths=0.4)
                    ax.plot([lo - pad, hi + pad], [lo - pad, hi + pad], "--", color="#e84393",
                            lw=1.8, label="Perfect prediction")
                    cb = fig.colorbar(sc, ax=ax, pad=0.02); cb.set_label("Tree uncertainty (σ)", fontsize=9)
                    ax.set_xlim(lo - pad, hi + pad); ax.set_ylim(lo - pad, hi + pad)
                    ax.set_xlabel("Actual ΔP (psi)"); ax.set_ylabel("Predicted ΔP (psi)")
                    ax.set_title("Actual vs Predicted Pressure Drop")
                    r2 = viz["test_r2"]
                    if r2 is not None:
                        ax.text(0.04, 0.93, f"R² = {r2:.3f}", transform=ax.transAxes,
                                fontsize=11, fontweight="bold", color="#00966f",
                                bbox=dict(boxstyle="round,pad=0.35", fc="#e9fbf3", ec="#00b894", lw=1))
                    ax.legend(loc="lower right")
                    fig.tight_layout(); st.pyplot(fig); plt.close(fig)

                # --- Residuals ---
                with g2:
                    fig, ax = styled_fig((6.4, 4.2))
                    ax.axhline(0, color="#e84393", ls="--", lw=1.6)
                    ax.scatter(preds, resid, s=24, alpha=0.7, color="#3b6fe0",
                               edgecolors="white", linewidths=0.4)
                    band = float(np.std(resid))
                    ax.axhspan(-band, band, color="#00b894", alpha=0.10, label=f"±1σ ({band:.2f} psi)")
                    ax.set_xlabel("Predicted ΔP (psi)"); ax.set_ylabel("Residual (actual − pred)")
                    ax.set_title("Residual Diagnostics")
                    ax.legend(loc="upper right")
                    fig.tight_layout(); st.pyplot(fig); plt.close(fig)

                g3, g4 = st.columns(2)

                # --- Feature importance ---
                with g3:
                    imp = np.array(viz["importances"])
                    order = np.argsort(imp)
                    labels = [FEATURE_NICE[FEATURE_COLS[i]] for i in order]
                    fig, ax = styled_fig((6.4, 4.2))
                    colors = plt.cm.viridis(np.linspace(0.15, 0.9, len(order)))
                    bars = ax.barh(labels, imp[order] * 100, color=colors, edgecolor="white", linewidth=0.6)
                    for b, v in zip(bars, imp[order] * 100):
                        ax.text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2,
                                f"{v:.0f}%", va="center", fontsize=9, color=MUTED, fontweight="bold")
                    ax.set_xlabel("Relative importance (%)")
                    ax.set_title("What Drives the Pressure Drop?")
                    ax.set_xlim(0, max(imp * 100) * 1.18)
                    ax.grid(axis="y", visible=False)
                    fig.tight_layout(); st.pyplot(fig); plt.close(fig)

                # --- dP distribution ---
                with g4:
                    fig, ax = styled_fig((6.4, 4.2))
                    n, bins, patches = ax.hist(y, bins=24, color="#3b6fe0", alpha=0.85,
                                               edgecolor="white", linewidth=0.6)
                    for i, p in enumerate(patches):
                        p.set_facecolor(plt.cm.cool(i / len(patches)))
                    mean_v = float(y.mean())
                    ax.axvline(mean_v, color="#e84393", ls="--", lw=1.8, label=f"mean = {mean_v:.2f} psi")
                    ax.set_xlabel("Pressure drop ΔP (psi)"); ax.set_ylabel("Count")
                    ax.set_title("Distribution of Logged Pressure Drops")
                    ax.legend(loc="upper right")
                    fig.tight_layout(); st.pyplot(fig); plt.close(fig)

                # --- Learning curve (full width) ---
                lc = sm.get_learning_curve()
                if lc:
                    df_lc = pd.DataFrame(lc)
                    fig, ax = styled_fig((12, 4))
                    ax.plot(df_lc["train_size"], df_lc["train_error"], marker="o",
                            color="#3b6fe0", label="Training error")
                    ax.plot(df_lc["train_size"], df_lc["test_error"], marker="s",
                            color="#ff8c2b", label="Cross-val error")
                    ax.fill_between(df_lc["train_size"], df_lc["train_error"], df_lc["test_error"],
                                    color="#ff8c2b", alpha=0.08)
                    ax.set_xlabel("Training samples"); ax.set_ylabel("Mean abs. error (psi)")
                    ax.set_title("Learning Curve — Error vs Training Data Size")
                    ax.legend(loc="upper right")
                    fig.tight_layout(); st.pyplot(fig); plt.close(fig)

            # ===================== RUN HISTORY =====================
            if history:
                with st.expander(f"📜 Run History  ·  {len(history)} logged runs", expanded=False):
                    df_hist = pd.DataFrame(history)
                    st.dataframe(df_hist.tail(50), use_container_width=True, height=340)
                    st.download_button("⬇ Download full history (CSV)",
                                       df_hist.to_csv(index=False).encode("utf-8"),
                                       "run_history.csv", "text/csv")
