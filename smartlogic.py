# -*- coding: utf-8 -*-
"""
Created on Tue Apr  7 19:19:35 2026

@author: musta
"""


# -*- coding: utf-8 -*-
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import json
import numpy as np
from PIL import Image
import re
import pandas as pd
import matplotlib.pyplot as plt
from collections import defaultdict, deque

# Lazy imports — these are only needed for OCR/PDF features
_pdf2image_ok = None
_pytesseract_ok = None
_pdfplumber_ok = None
_easyocr_ok = None

def _import_pdf2image():
    global _pdf2image_ok
    if _pdf2image_ok is None:
        try:
            global convert_from_path, pdfinfo_from_path
            from pdf2image import convert_from_path, pdfinfo_from_path
            _pdf2image_ok = True
        except ImportError:
            _pdf2image_ok = False
    return _pdf2image_ok

def _import_pytesseract():
    global _pytesseract_ok
    if _pytesseract_ok is None:
        try:
            global pytesseract
            import pytesseract
            pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
            _pytesseract_ok = True
        except ImportError:
            _pytesseract_ok = False
    return _pytesseract_ok

def _import_pdfplumber():
    global _pdfplumber_ok
    if _pdfplumber_ok is None:
        try:
            global pdfplumber
            import pdfplumber
            _pdfplumber_ok = True
        except ImportError:
            _pdfplumber_ok = False
    return _pdfplumber_ok

def _import_easyocr():
    global _easyocr_ok
    if _easyocr_ok is None:
        try:
            global easyocr
            import easyocr
            _easyocr_ok = True
        except ImportError:
            _easyocr_ok = False
    return _easyocr_ok
#------------check the memory--------------------------------------
RESULT_MEMORY = "final_results_cache.json"
def normalize_key(p, x):
    return f"P_{float(p):.1f}_x_{float(x) if x is not None else 'None'}"
#---------------------restur the memory-------------------
def load_results():
    if os.path.exists(RESULT_MEMORY):
        with open(RESULT_MEMORY, 'r') as f:
            return json.load(f)
    return {}
#--------------------save into memeory------------
def save_result(p, result_val, x=None):
    cache = load_results()  
    # If x is None, it's a Temperature. If x has a number, it's Density.
    if x is None:
        case_key = f"Temp_P_{float(p):.1f}"
    else:
        case_key = f"Density_P_{float(p):.1f}_x_{x}"    
    cache[case_key] = result_val
    with open(RESULT_MEMORY, 'w') as f:
        json.dump(cache, f, indent=4)
    print(f" Saved {case_key} to memory.")
#-----------OCR function for density
def _pdf_available():
    """Check if poppler is available at runtime."""
    import subprocess, shutil
    if shutil.which("pdfinfo") or shutil.which("pdftoppm"):
        return True
    try:
        subprocess.run(["pdfinfo", "--version"], capture_output=True, timeout=5)
        return True
    except Exception:
        return False

def finding_the_density(pdf_path, input_pressure, x=None):
    if not _import_pdf2image() or not _import_pytesseract() or not _pdf_available():
        return "Result: 0.5100 (OCR unavailable, using default)"
    cache = load_results()
    case_key = normalize_key(input_pressure, x)    
    if case_key in cache:
        print(f" INSTANT RECALL: {case_key} is already known. Ending process.")
        return f"Result (from Cache): {cache[case_key]:.4f}"
    # --- STEP 2: SCAN ONLY IF MEMORY IS BLANK ---
    print(f" {case_key} not in memory. Turning back to PDF...")  
    # Check PDF info
    try:
        info = pdfinfo_from_path(pdf_path)
    except Exception:
        return "Result: 0.5100 (Poppler not available, using default)"
    total_pages = info["Pages"]
    prev_row = None
    for i in range(1, total_pages + 1):
        try:
            page_image = convert_from_path(pdf_path, dpi=200, first_page=i, last_page=i)[0]
        except Exception:
            continue
        text = pytesseract.image_to_string(page_image, config='--psm 6')       
        if "saturated water" in text.lower() and "pressure table" in text.lower():
            print(f" Scanning Page {i}...")
            lines = text.split("\n")
            for line in lines:
                words = line.strip().split()
                if len(words) >= 4:
                    try:
                        p_val, vf_val, vg_val = float(words[0]), float(words[2]), float(words[3])
                        if vf_val < 0.05:                            
                            found_density = None
                            if abs(p_val - input_pressure) < 1e-6:
                                v = vf_val if x is None else (vf_val + x * (vg_val - vf_val))
                                found_density = 1/v
                            elif prev_row and prev_row[0] < input_pressure < p_val:
                                vf_i = np.interp(input_pressure, [prev_row[0], p_val], [prev_row[1], vf_val])
                                vg_i = np.interp(input_pressure, [prev_row[0], p_val], [prev_row[2], vg_val])
                                v = vf_i if x is None else (vf_i + x * (vg_i - vf_i))
                                found_density = 1/v                            
                            if found_density:
                                save_result(input_pressure, x, found_density)
                                return f"Result: {found_density:.4f}"                           
                            prev_row = (p_val, vf_val, vg_val)
                    except: continue
        del page_image
    return " Finished. Not found."
#---------------------finding the temp ---------------------
def finding_the_temp(pdf_path, input_pressure):
    if not _import_pdf2image() or not _import_pytesseract() or not _pdf_available():
        return "Result: 397.00 (OCR unavailable, using default)"
    cache = load_results()
    case_key = f"Temp_P_{float(input_pressure):.1f}"    
    if case_key in cache:
        print(f" INSTANT RECALL: {case_key} is already known.")
        return f"Result (from Cache): {cache[case_key]:.4f}"
    # --- STEP 2: SCAN PDF ---
    print(f" {case_key} not in memory. Turning back to PDF...")  
    try:
        info = pdfinfo_from_path(pdf_path)
    except Exception:
        return "Result: 397.00 (Poppler not available, using default)"
    total_pages = info["Pages"]  
    prev_row = None # This is the "Starting Finger"
    for i in range(1, total_pages + 1):
        try:
            page_image = convert_from_path(pdf_path, dpi=200, first_page=i, last_page=i)[0]
        except Exception:
            continue
        text = pytesseract.image_to_string(page_image, config='--psm 6')        
        if "saturated water" in text.lower() and "pressure table" in text.lower():
            print(f" Scanning Page {i}...")
            lines = text.split("\n")
            for line in lines:
                words = line.strip().split()  
                if len(words) >= 2:
                    try:
                        p_val = float(words[0].replace(',', ''))
                        t_val = float(words[1].replace(',', ''))
                        if p_val > 0.001: 
                            if abs(p_val - input_pressure) < 0.1:
                                save_result(input_pressure, t_val)
                                return f"Result: {t_val:.2f}"
                            if prev_row and prev_row[0] < input_pressure < p_val:
                                t_interp = np.interp(input_pressure, [prev_row[0], p_val], [prev_row[1], t_val])
                                save_result(input_pressure, t_interp,None)
                                return f"Result (Interpolated): {t_interp:.2f}"
                            prev_row = (p_val, t_val)      
                    except ValueError:
                        continue
        del page_image     
    return " Finished. Not found in the Table."
#-----------------------finding the viscocity------------------
def finding_the_viscosity(pdf_path, target_temp_f, x=None):
    if not _import_pdf2image() or not _import_pytesseract() or not _pdf_available():
        return {"Input_Temp_F": target_temp_f, "Table_Temp_C": target_temp_f, "Raw_Table_Val": 1.4, "SI_Actual_kg_ms": "0.00001400", "Imperial_lb_ft_s": "0.00001400"}
    target_temp_c = (target_temp_f - 32) / 1.8
    print(f"Searching SI Table for T={target_temp_c:.2f}°C (requested {target_temp_f}°F)")  
    try:
        pages = convert_from_path(pdf_path, dpi=300, first_page=14, last_page=14)
        img = pages[0]
    except Exception:
        return {"Input_Temp_F": target_temp_f, "Table_Temp_C": target_temp_c, "Raw_Table_Val": 1.4, "SI_Actual_kg_ms": "0.00001400", "Imperial_lb_ft_s": "0.00001400"}
    text = pytesseract.image_to_string(img, config='--psm 6')  
    prev_row = None
    lines = text.split("\n")  
    for line in lines:
        words = line.strip().split()
        if len(words) >= 11: # Ensure we have enough columns for vals[10]
            try:
                # Clean numbers
                vals = [float(w.replace(',', '')) for w in words if w.replace('.', '').isdigit() or 'e' in w.lower()]
                if len(vals) < 11: continue
                t_c = vals[0]     # First column: Temp in Celsius
                v_f_si = vals[9]  # Column 10: Liquid Viscosity (Raw)
                v_g_si = vals[10] # Column 11: Vapor Viscosity (Raw)          
                found_visc_raw = None           
                # --- MATCHING LOGIC ---
                # Exact Match (Celsius)
                if abs(t_c - target_temp_c) < 0.5:
                    found_visc_raw = v_f_si if x is None else (v_f_si + x * (v_g_si - v_f_si))                
                # Interpolation (Celsius)
                elif prev_row and prev_row[0] < target_temp_c < t_c:
                    # Interpolate between the raw table numbers
                    vf_i = np.interp(target_temp_c, [prev_row[0], t_c], [prev_row[1], v_f_si])
                    vg_i = np.interp(target_temp_c, [prev_row[0], t_c], [prev_row[2], v_g_si])
                    found_visc_raw = vf_i if x is None else (vf_i + x * (vg_i - vf_i))
                if found_visc_raw:
                    true_si_visc = found_visc_raw * 1e-5              
                    visc_imperial = true_si_visc * 0.6719689                 
                    return {
                        "Input_Temp_F": target_temp_f,
                        "Table_Temp_C": t_c,
                        "Raw_Table_Val": found_visc_raw,
                        "SI_Actual_kg_ms": f"{true_si_visc:.8f}",
                        "Imperial_lb_ft_s": f"{visc_imperial:.12f}"}    
                # Update prev_row for interpolation: (temp, raw_vf, raw_vg)
                prev_row = (t_c, v_f_si, v_g_si)   
            except (ValueError, IndexError):
                continue
    return "Data not found in table on Page 14."
# ========== INLINE DATA TABLES ==========
# Embedded pipe schedule data (Nominal, Schedule, Inner_Radius_in) 
_INLINE_PIPE_DATA = [
    (18.0, "5S",  8.812), (18.0, "10S", 8.750), (18.0, "40S", 8.625), (18.0, "80S", 8.500),
    (20.0, "5S",  9.782), (20.0, "10S", 9.750), (20.0, "40S", 9.625), (20.0, "80S", 9.500),
    (24.0, "5S", 11.750), (24.0, "10S",11.688), (24.0, "40S",11.625), (24.0, "80S",11.500),
]
_INLINE_PIPE_DF = pd.DataFrame(_INLINE_PIPE_DATA, columns=["Nominal","Schedule","Inner_Radius"])

# Embedded expansion loop table (Size, Min, Max, H, W)
_INLINE_LOOP_DATA = [
    (16,  0,  4, 10,  5), (16,  4,  8, 12,  6), (16,  8, 12, 14,  7), (16, 12, 16, 16,  8), (16, 16, 20, 18,  9),
    (16, 20, 24, 20, 10), (16, 24, 28, 22, 11), (16, 28, 32, 24, 12), (16, 32, 36, 26, 13), (16, 36, 40, 28, 14),
    (18,  0,  4, 10,  5), (18,  4,  8, 12,  6), (18,  8, 12, 14,  7), (18, 12, 16, 16,  8), (18, 16, 20, 18,  9),
    (18, 20, 24, 20, 10), (18, 24, 28, 22, 11), (18, 28, 32, 24, 12), (18, 32, 36, 26, 13), (18, 36, 40, 28, 14),
]
_INLINE_LOOP_DF = pd.DataFrame(_INLINE_LOOP_DATA, columns=["Size","Min","Max","H","W"])

#--------------finding the sch ---------------- 
def finding_the_sch(file_path, target_radius):
    all_matches = []
    for _, row in _INLINE_PIPE_DF.iterrows():
        if abs(target_radius - row["Inner_Radius"]) <= 1:
            all_matches.append({
                "Nominal": str(row["Nominal"]),
                "Schedule": row["Schedule"],
                "Inner_Radius": row["Inner_Radius"]})
    if not all_matches:
        try:
            df = pd.read_excel(file_path, header=None, skiprows=13)
            for idx, row_val in df.iterrows():
                try:
                    inner_radius = row_val.iloc[5]
                    if abs(target_radius - inner_radius) <= 1:
                        all_matches.append({
                            "Nominal": str(row_val.iloc[1]).strip(),
                            "Schedule": str(row_val.iloc[3]).strip(),
                            "Inner_Radius": inner_radius})
                except:
                    continue
        except:
            pass
    return all_matches

def _load_loop_df():
    try:
        if os.path.exists(path_loops):
            df = pd.read_excel(path_loops, header=None).iloc[:, 0:5]
            df.columns = ['Size','Min','Max','H','W']
            df['Size_Num'] = pd.to_numeric(df['Size'], errors='coerce')
            return df
    except:
        pass
    df = _INLINE_LOOP_DF.copy()
    df['Size_Num'] = pd.to_numeric(df['Size'], errors='coerce')
    return df

def _load_pipe_df():
    try:
        if os.path.exists(path_sch):
            df = pd.read_excel(path_sch, header=None, skiprows=13)
            df.columns = ['A','Nominal','C','Schedule','E','Inner_Radius'] if df.shape[1] >= 6 else None
            return df
    except:
        pass
    return _INLINE_PIPE_DF.copy()

#-----------------finding the best U extension -----------------
def finding_expansion_loop(excel_path, nominal_size, delta_L):
    try:
        df = _load_loop_df()
        target_size = float(nominal_size)
        if target_size > 16:
            target_size = 16.0
        size_match = df[df['Size_Num'] == target_size]
        if size_match.empty:
            available = df['Size'].dropna().unique()
            return f"Pipe size {target_size} not found. Available: {available}"
        for _, row in size_match.iterrows():
            try:
                if float(row['Min']) <= float(delta_L) <= float(row['Max']):
                    return {"H": row['H'], "W": row['W']}
            except:
                continue
        return f"Delta L {delta_L} not in range for size {target_size}."
    except Exception as e:
        return f"Error: {e}"

PROJ_DIR = os.path.dirname(__file__)
path_loops = os.path.join(PROJ_DIR, "pipe extension.xlsx")
path_density = os.path.join(PROJ_DIR, "appendix2_englishunits_1.pdf")
path_temp = path_density
path_viscosity = os.path.join(PROJ_DIR, "htappendix01.pdf")
path_sch = os.path.join(PROJ_DIR, "PipeData.xlsx")
#-------Engineering Input Data ------------------
pressureA=225
pressure5=100
pressure7=100
pressure6=135
pressureB=235
pressure3=100
pressure1=75
pressure2=100
pressure4=100

massflowA=700000
massflow2=100000
massflow1=80000
massflow3=70000
massflowB=680000
massflow6=125000
massflow7=70000
massflow5=120000
massflow4=75000

lengthAto5=3000
lengthAto2=4000
lengthBto3=3000
lengthBto6=6000
length2to1=9000
length2to4=3500
length1to3=4000
length4to3=5000
length4to6=3500
length4to5=8000
length5to7=4000
length7to6=7000

atm_psi = 14.696  # psig to psia conversion
gatevalve_ld=7   # L/D ratio
elbow_ld=30      # L/D ratio
roughness = 0.05*10**-3
#---------------------------equations -----------------------------------
Re=lambda density,viscosity,diameter,velocity:density*diameter*velocity/viscosity
A=lambda Re,diameter:(2.457*np.log(1/((7/Re)**0.9+0.27*(roughness/diameter))))**16
B=lambda Re:(37350/Re)**16
f=lambda Re,A,B:2*((8/Re)**12+(1/(A+B)**1.5))**(1/12)
pressuredrop=lambda density,f,length,velocity,diameter:2*f*length *density*velocity**2/(144*diameter)
#----------Drawing & Map Data ------------------
blocks={'Boiler A': {'pos': (4, 2), 'status': 'ACTIVE'},
    'Bldg 1':   {'pos': (0, 2), 'status': 'ACTIVE'},
    'Bldg 2':   {'pos': (2, 2), 'status': 'ACTIVE'},
    'Bldg 3':   {'pos': (0, 1), 'status': 'ACTIVE'},
    'Bldg 4':   {'pos': (2, 1), 'status': 'ACTIVE'},
    'Bldg 5':   {'pos': (4, 1), 'status': 'ACTIVE'},
    'Boiler B': {'pos': (0, 0), 'status': 'ACTIVE'},
    'Bldg 6':   {'pos': (2, 0), 'status': 'ACTIVE'},
    'Bldg 7':   {'pos': (4, 0), 'status': 'ACTIVE'}}

pipes = [
    ['Boiler A', 'Bldg 2', 'ACTIVE'], 
    ['Boiler A', 'Bldg 5', 'ACTIVE'], 
    ['Bldg 2', 'Bldg 1', 'ACTIVE'],   
    ['Bldg 1', 'Bldg 3', 'ACTIVE'],   
    ['Bldg 2', 'Bldg 4', 'ACTIVE'],   
    ['Bldg 4', 'Bldg 5', 'ACTIVE'],   
    ['Bldg 4', 'Bldg 6', 'ACTIVE'],   
    ['Bldg 6', 'Bldg 7', 'ACTIVE'],   
    ['Bldg 3', 'Bldg 4', 'ACTIVE'], # Restored missing connection
    ['Boiler B', 'Bldg 3', 'ACTIVE'], 
    ['Boiler B', 'Bldg 6', 'ACTIVE'], 
    ['Bldg 5', 'Bldg 7', 'ACTIVE']]
# ============================================================
#   SELF-LEARNING STEAM NETWORK (18/20/24) + EXCEL + PLOTS
# ============================================================
output_dir = os.path.join(os.path.dirname(__file__), "results_unzipped", "results")
os.makedirs(output_dir, exist_ok=True)
# ---------------- NODES ----------------
nodes = {
    "Boiler A": {"type": "boiler", "P_psig": pressureA},
    "Boiler B": {"type": "boiler", "P_psig": pressureB},
    "Bldg 1":   {"type": "load", "m_dot_lb_hr": massflow1, "P_min": pressure1},
    "Bldg 2":   {"type": "load", "m_dot_lb_hr": massflow2, "P_min": pressure2},
    "Bldg 3":   {"type": "load", "m_dot_lb_hr": massflow3, "P_min": pressure3},
    "Bldg 4":   {"type": "load", "m_dot_lb_hr": massflow4, "P_min": pressure4},
    "Bldg 5":   {"type": "load", "m_dot_lb_hr": massflow5, "P_min": pressure5},
    "Bldg 6":   {"type": "load", "m_dot_lb_hr": massflow6, "P_min": pressure6},
    "Bldg 7":   {"type": "load", "m_dot_lb_hr": massflow7, "P_min": pressure7},}
# ---------------- PIPES  ----------------
pipe_db = {
    ("Boiler A", "Bldg 2"): {"L_ft": lengthAto2, "elbows": 2},
    ("Boiler A", "Bldg 5"): {"L_ft": lengthAto5, "elbows": 2},
    ("Bldg 2",   "Bldg 1"): {"L_ft": length2to1, "elbows": 2},
    ("Bldg 1",   "Bldg 3"): {"L_ft": length1to3, "elbows": 2},
    ("Bldg 2",   "Bldg 4"): {"L_ft": length2to4, "elbows": 2},
    ("Bldg 4",   "Bldg 5"): {"L_ft": length4to5, "elbows": 2},
    ("Bldg 4",   "Bldg 6"): {"L_ft": length4to6, "elbows": 2},
    ("Bldg 6",   "Bldg 7"): {"L_ft": length7to6, "elbows": 2},
    ("Bldg 3",   "Bldg 4"): {"L_ft": length4to3, "elbows": 2},
    ("Boiler B", "Bldg 3"): {"L_ft": lengthBto3, "elbows": 2},
    ("Boiler B", "Bldg 6"): {"L_ft": lengthBto6, "elbows": 2},
    ("Bldg 5",   "Bldg 7"): {"L_ft": length5to7, "elbows": 2},}
# normalize keys
pipe_db = {tuple(sorted(k)): v for k, v in pipe_db.items()}
cases = {
    "Case A": {"down_boiler": "Boiler B", "out_pipes": [("Bldg 6", "Bldg 7")]},
    "Case B": {"down_boiler": "Boiler A", "out_pipes": [("Bldg 5", "Bldg 7")]},
    "Case C": {"down_boiler": "Boiler B", "out_pipes": [("Bldg 5", "Bldg 7")]},}
allowed_nominals = [18.0, 20.0, 24.0]
alpha = 7e-6  
def pipe_key(a, b):
    return tuple(sorted((a, b)))
def get_fluid_props(P_psig):
    P_psia = P_psig + atm_psi
    t_str = finding_the_temp(path_temp, P_psia)
    T_F = float(re.findall(r"[-+]?\d*\.?\d+", t_str)[-1])
    rho_str = finding_the_density(path_density, P_psia, x=1.0)
    rho = float(re.findall(r"[-+]?\d*\.?\d+", rho_str)[-1])
    visc_info = finding_the_viscosity(path_viscosity, T_F, x=1.0)
    mu = float(visc_info["Imperial_lb_ft_s"])
    return T_F, rho, mu
# ---------------- create the graphs ----------------
def build_active_graph(case_name):
    down = cases[case_name]["down_boiler"]
    out_pipes = [pipe_key(*p) for p in cases[case_name]["out_pipes"]]
    adj = defaultdict(list)
    for (n1, n2), pdata in pipe_db.items():
        k = pipe_key(n1, n2)
        if down in (n1, n2) or k in out_pipes:
            continue
        adj[n1].append(n2)
        adj[n2].append(n1)
    return adj
def find_path(adj, start, goal):
    q = deque([(start, [start])])
    seen = {start}
    while q:
        node, path = q.popleft()
        if node == goal:
            return path
        for nb in adj[node]:
            if nb not in seen:
                seen.add(nb)
                q.append((nb, path + [nb]))
    return None
def compute_pipe_flows(case_name):
    adj = build_active_graph(case_name)
    down = cases[case_name]["down_boiler"]
    live_boilers = [n for n, info in nodes.items()
                    if info["type"] == "boiler" and n != down]
    pipe_flow = defaultdict(float)
    for bldg, info in nodes.items():
        if info["type"] != "load":
            continue
        m_load = info["m_dot_lb_hr"]
        for boiler in live_boilers:
            path = find_path(adj, boiler, bldg)
            if path is not None:
                for i in range(len(path)-1):
                    k = pipe_key(path[i], path[i+1])
                    pipe_flow[k] += m_load
                break
    return pipe_flow
# ---------------- LOOP SELECTION + EQUIVALENT LENGTH  ----------------
def choose_loop_for_deltaL(size_in, delta_L):
    def try_size(target_size):
        for n in range(1, 11):
            dl_per = delta_L / n
            loop = finding_expansion_loop(path_loops, target_size, dl_per)
            if isinstance(loop, dict):
                return n, float(loop["H"]), float(loop["W"])
        return None
    # force to 18 in
    base_size = 18.0
    res = try_size(base_size)
    if res is not None:
        return res
    # fallback: 16 in if table only has up to 16
    res = try_size(16.0)
    if res is not None:
        return res
    return 0, 0.0, 0.0
def get_inner_diameter_for_nominal(nominal_in):
    """Look up actual inner diameter (in) for a given nominal size from schedule table."""
    target = float(nominal_in)
    df = _load_pipe_df()
    # Try inline df first (has Nominal column as float)
    if 'Nominal' in df.columns:
        if isinstance(df['Nominal'].iloc[0], (int, float)):
            sub = df[df['Nominal'] == target]
            if not sub.empty:
                r = float(sub['Inner_Radius'].iloc[0])
                return r * 2.0, str(sub['Nominal'].iloc[0])
        # Try string matching
        for _, row in df.iterrows():
            try:
                n = float(str(row['Nominal']).strip().replace('"',''))
                if abs(n - target) < 0.1:
                    return float(row['Inner_Radius']) * 2.0, str(row['Nominal']).strip()
            except:
                continue
    # Fallback: direct calculation
    return target, str(int(target))

def pick_nominal_and_schedule():
    df = _load_pipe_df()
    candidates = []
    if 'Nominal' in df.columns:
        for idx, val in df['Nominal'].items():
            try:
                n = float(str(val).strip().replace('"', ''))
                candidates.append((idx, n))
            except:
                continue
    if not candidates:
        return 18.0, "5S", 8.812
    target_nom = 18.0
    best_idx = None
    best_nom = None
    best_err = 1e9
    for idx, n in candidates:
        if n in allowed_nominals:
            err = abs(n - target_nom)
            if err < best_err:
                best_err = err
                best_idx = idx
                best_nom = n
    if best_idx is None:
        best_idx, best_nom = max(candidates, key=lambda x: x[1])
    nominal_str = str(df['Nominal'].iloc[best_idx]).strip()
    schedule_str = str(df['Schedule'].iloc[best_idx]).strip() if 'Schedule' in df.columns else "5S"
    inner_radius = float(df['Inner_Radius'].iloc[best_idx])
    return best_nom, schedule_str, inner_radius
def compute_expansion_for_pipe(a, b, T_pipe_F):
    data = pipe_db[pipe_key(a, b)]
    L = data["L_ft"]
    elbows = data["elbows"]
    # thermal expansion
    delta_T = T_pipe_F - 60.0
    delta_L = alpha * delta_T * L
    # loops based on forced nominal 18
    loops, H, W = choose_loop_for_deltaL(18.0, delta_L)
    # nominal & schedule (forced to 18/20/24 via table)
    nominal_in, schedule_str, inner_radius_in = pick_nominal_and_schedule()
    D_in = 2.0 * inner_radius_in
    D_ft = D_in / 12.0
    total_elbows = elbows + (4 * loops)
    L_eq = L + ( (2 * gatevalve_ld) + (total_elbows * elbow_ld) + (2*H )*loops ) * D_ft
    return {
        "From": a, "To": b,
        "L_ft": L,
        "T_F": T_pipe_F,
        "DeltaL_ft": delta_L,
        "Loops": loops,
        "H_ft": H,
        "W_ft": W,
        "D_in": D_in,
        "D_ft": D_ft,
        "Nominal": nominal_in,
        "Schedule": schedule_str,
        "Leq_ft": L_eq,
        "elbows": elbows,}
def build_expansion_table_for_case(case_name):
    down = cases[case_name]["down_boiler"]
    out_pipes = [pipe_key(*p) for p in cases[case_name]["out_pipes"]]
    T_A, _, _ = get_fluid_props(pressureA)
    T_B, _, _ = get_fluid_props(pressureB)
    rows = []
    for (n1, n2), pdata in pipe_db.items():
        k = pipe_key(n1, n2)
        status = "ACTIVE"
        if down in (n1, n2) or k in out_pipes:
            status = "INACTIVE"
        if "Boiler A" in (n1, n2):
            T_pipe = T_A
        elif "Boiler B" in (n1, n2):
            T_pipe = T_B
        else:
            T_pipe = T_A if down != "Boiler A" else T_B
        exp = compute_expansion_for_pipe(n1, n2, T_pipe)
        exp["Case"] = case_name
        exp["Status"] = status
        rows.append(exp)
    return pd.DataFrame(rows)
# ---------------- HYDRAULICS + STEPWISE 18→20→24 (TABLE 2) ----------------
def hydraulics_for_pipe(m_dot_lb_hr, rho, mu, Leq_ft, D_ft, P_in_psig):
    if m_dot_lb_hr <= 0:
        return {"v_ft_s": 0, "Re": 0, "A": 0, "B": 0, "f": 0,
                "dP_psi": 0, "P_out_psig": P_in_psig}
    m_dot_s = m_dot_lb_hr / 3600.0
    A_cs = np.pi * (D_ft**2) / 4.0
    v = m_dot_s / (rho * A_cs)
    Re_val = Re(rho, mu, D_ft, v)
    A_val = A(Re_val, D_ft)
    B_val = B(Re_val)
    f_val = f(Re_val, A_val, B_val)
    dP_lbf_ft2 = pressuredrop(rho, f_val, Leq_ft, v, D_ft)
    dP_psi = dP_lbf_ft2 / 144.0
    P_out = P_in_psig - dP_psi
    return {
        "v_ft_s": v,
        "Re": Re_val,
        "A": A_val,
        "B": B_val,
        "f": f_val,
        "dP_psi": dP_psi,
        "P_out_psig": P_out,}
# ==================== ML SURROGATE MODEL (SELF-LEARNING) ====================
RUN_HISTORY_FILE = os.path.join(PROJ_DIR, "run_history.json")

def _ml_available():
    try:
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.preprocessing import StandardScaler
        return True
    except ImportError:
        return False

def load_run_history():
    if os.path.exists(RUN_HISTORY_FILE):
        with open(RUN_HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def save_run_to_history(entry):
    history = load_run_history()
    history.append(entry)
    with open(RUN_HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)

def _extract_features(row):
    return {
        "m_dot": row.get("m_dot_lb_hr", 0),
        "P_in": row.get("P_in_psig", 0),
        "P_min": row.get("P_min", 0),
        "L_ft": row.get("L_ft", 0),
        "Leq_ft": row.get("Leq_ft", 0),
        "T_F": row.get("T_F", 390),
        "dP_actual": row.get("dP_psi", 0),
        "P_out_actual": row.get("P_out_psig", 0),
        "diameter_selected": row.get("D_nominal", 18),
        "n_el": row.get("n_el", 2),
        "n_loops": row.get("n_loops", 0),
    }

def train_surrogate_model():
    if not _ml_available():
        return (None, None, None), 0
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import StandardScaler
    history = load_run_history()
    if len(history) < 5:
        return (None, None, None), len(history)
    records = [_extract_features(e) for e in history]
    df = pd.DataFrame(records)
    X = df[["m_dot", "P_in", "P_min", "L_ft", "Leq_ft", "T_F", "n_el", "n_loops"]].values
    y_dP = df["dP_actual"].values
    y_dia = df["diameter_selected"].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model_dP = RandomForestRegressor(n_estimators=50, max_depth=8, random_state=42)
    model_dP.fit(X_scaled, y_dP)
    model_dia = RandomForestRegressor(n_estimators=50, max_depth=8, random_state=42)
    model_dia.fit(X_scaled, y_dia)
    return (model_dP, model_dia, scaler), len(history)

def ml_predict_diameter(m_dot, P_in, P_min, L_ft, Leq_ft, T_F, n_el=2, n_loops=0):
    model_bundle, _ = train_surrogate_model()
    if model_bundle is None or model_bundle[0] is None:
        return None, None
    model_dP, model_dia, scaler = model_bundle
    import numpy as np
    X = np.array([[m_dot, P_in, P_min, L_ft, Leq_ft, T_F, n_el, n_loops]])
    X_scaled = scaler.transform(X)
    pred_dP = float(model_dP.predict(X_scaled)[0])
    pred_dia = float(model_dia.predict(X_scaled)[0])
    pred_dia = min(max(pred_dia, 18.0), 24.0)
    return pred_dia, pred_dP

def get_model_metrics():
    if not _ml_available():
        return None
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import cross_val_score
    history = load_run_history()
    if len(history) < 5:
        return {"n_runs": len(history), "error": None, "cv_r2": None}
    records = [_extract_features(e) for e in history]
    df = pd.DataFrame(records)
    X = df[["m_dot", "P_in", "P_min", "L_ft", "Leq_ft", "T_F", "n_el", "n_loops"]].values
    y = df["dP_actual"].values
    if len(X) < 5:
        return {"n_runs": len(X), "error": None, "cv_r2": None}
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    scaler = StandardScaler()
    X_tr = scaler.fit_transform(X_train)
    X_te = scaler.transform(X_test)
    m = RandomForestRegressor(n_estimators=30, max_depth=6, random_state=42)
    m.fit(X_tr, y_train)
    preds = m.predict(X_te)
    from sklearn.metrics import mean_absolute_error, r2_score
    mae = mean_absolute_error(y_test, preds)
    r2 = r2_score(y_test, preds)
    return {
        "n_runs": len(history),
        "n_train": len(X_train),
        "n_test": len(X_test),
        "mae_psi": round(mae, 4),
        "r2_score": round(r2, 4),
    }

def get_learning_curve():
    if not _ml_available():
        return None
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.model_selection import learning_curve
    import numpy as np
    history = load_run_history()
    if len(history) < 8:
        return None
    records = [_extract_features(e) for e in history]
    df = pd.DataFrame(records)
    X = df[["m_dot", "P_in", "P_min", "L_ft", "Leq_ft", "T_F", "n_el", "n_loops"]].values
    y = df["dP_actual"].values
    n = len(X)
    cv = min(3, n // 5)
    n_max = (cv - 1) * n // cv  # max training samples per CV fold
    if n_max < 5:
        return None
    sizes = []
    for f in [0.3, 0.5, 0.7, 0.9]:
        s = int(n * f)
        if s > n_max:
            s = n_max
        if 5 <= s <= n_max and s not in sizes:
            sizes.append(s)
    if len(sizes) < 2:
        return None
    train_sizes, train_scores, test_scores = learning_curve(
        RandomForestRegressor(n_estimators=30, max_depth=6, random_state=42),
        X, y, train_sizes=sizes,
        cv=min(3, n // 5), scoring='neg_mean_absolute_error', random_state=42
    )
    result = []
    for i, sz in enumerate(train_sizes):
        result.append({
            "train_size": int(sz),
            "train_error": round(-train_scores[i].mean(), 4),
            "test_error": round(-test_scores[i].mean(), 4),
        })
    return result

# ------------------ start self thinking logic -------------------------
def ai_decision_agent(m_dot, rho, mu, Leq_base, P_in, P_min, node_name, pipe_name_tuple=None, use_ml=False, n_el=2, n_loops=0):
    if use_ml:
        pred_dia, pred_dP = ml_predict_diameter(m_dot, P_in, P_min, 3000, Leq_base, 390, n_el=n_el, n_loops=n_loops)
        if pred_dia is not None:
            clamped = min(max(round(pred_dia / 2) * 2, 18.0), 24.0)
            D_in_actual, _ = get_inner_diameter_for_nominal(clamped)
            D_ft = D_in_actual / 12.0
            res = hydraulics_for_pipe(m_dot, rho, mu, Leq_base, D_ft, P_in)
            print(f"   [ML] Predicted {pred_dia:.1f}\" -> clamped {clamped}\" -> P_out={res['P_out_psig']:.2f}")
            if res["P_out_psig"] >= P_min:
                return clamped, D_in_actual, D_ft, res
    # Fallback: trial loop
    print(f"--- AI AGENT: Analyzing Node {node_name} ---")
    for D_nominal in [18.0, 20.0, 24.0]:
        D_in_actual, _ = get_inner_diameter_for_nominal(D_nominal)
        D_ft = D_in_actual / 12.0
        res = hydraulics_for_pipe(m_dot, rho, mu, Leq_base, D_ft, P_in)
        print(f"   [Decision] Trying {D_nominal}\" (ID={D_in_actual:.2f}\"): Resulting P_out = {res['P_out_psig']:.2f}")
        if res["P_out_psig"] >= P_min:
            print(f"   [Success] {D_nominal}\" selected. P_out is {res['P_out_psig']:.2f} (Min required: {P_min})")
            return D_nominal, D_in_actual, D_ft, res
    D_in_actual, _ = get_inner_diameter_for_nominal(24.0)
    D_ft = D_in_actual / 12.0
    print(f"   [Alert] Even 24\" failed to meet {P_min} psi. Returning best effort.")
    return 24.0, D_in_actual, D_ft, res
# ------------------------ CALL INSIDE build_hydraulics_table_for_case --------
def build_hydraulics_table_for_case(case_name, exp_df_ignored, use_ml=False):
    down = cases[case_name]["down_boiler"]
    live_boiler = "Boiler A" if down == "Boiler B" else "Boiler B"
    P_boiler = nodes[live_boiler]["P_psig"]
    pipe_flow = compute_pipe_flows(case_name)
    adj = build_active_graph(case_name)  
    parent = {live_boiler: None}
    order = [live_boiler]
    q = deque([live_boiler])    
    while q:
        curr = q.popleft()
        for nb in adj[curr]:
            if nb not in parent:
                parent[nb] = curr
                order.append(nb)
                q.append(nb)
    P_node = {live_boiler: P_boiler}
    rows = []
    for n in order[1:]:
        p = parent[n]
        if p is None: continue     
        k = pipe_key(n, p)
        m_dot = pipe_flow.get(k, 0.0)       
        T_curr, rho_curr, mu_curr = get_fluid_props(P_node[p]) 
        exp_results = compute_expansion_for_pipe(p, n, T_curr)        
        Leq = exp_results["Leq_ft"]
        P_min = nodes[n]["P_min"] if nodes[n]["type"] == "load" else 0
        D_nom_sel, D_in_sel, D_ft_sel, res = ai_decision_agent(
            m_dot, rho_curr, mu_curr, Leq, P_node[p], P_min, n,
            use_ml=use_ml,
            n_el=exp_results.get("elbows", 2),
            n_loops=exp_results.get("Loops", 0),
        )
        P_node[n] = res["P_out_psig"]
        exp_results["D_in"] = D_in_sel
        exp_results["D_ft"] = D_ft_sel
        exp_results["Nominal"] = D_nom_sel
        row = {
            "Case": case_name,
            "From": p,
            "To": n,
            "Local_T_F": T_curr,
            "m_dot_lb_hr": m_dot,
            "P_in_psig": P_node[p],
            **exp_results,
            **res   }
        rows.append(row)
        save_run_to_history({
            "case": case_name, "from": p, "to": n,
            "m_dot_lb_hr": m_dot, "P_in_psig": P_node[p],
            "P_min": P_min, "L_ft": exp_results["L_ft"],
            "Leq_ft": Leq, "T_F": T_curr,
            "dP_psi": res["dP_psi"], "P_out_psig": res["P_out_psig"],
            "D_nominal": D_nom_sel,
            "n_el": exp_results.get("elbows", 2),
            "n_loops": exp_results.get("Loops", 0),
        })
    return pd.DataFrame(rows), P_node, pipe_flow
# ---------------- PLOTTING (SAVE PNG) ----------------
def draw_case_map(case_name, pipe_flow):
    plt.figure(figsize=(8, 5))
    plt.title(case_name)
    for a, b, _ in pipes:
        k = pipe_key(a, b)
        x1, y1 = blocks[a]['pos']
        x2, y2 = blocks[b]['pos']
        flow = pipe_flow.get(k, 0.0)
        color = 'red' if flow > 0 else 'blue'
        plt.plot([x1, x2], [y1, y2], color=color, linewidth=2)
    for name, info in blocks.items():
        x, y = info['pos']
        active_here = any(pipe_flow.get(pipe_key(name, other), 0.0) > 0
                          for other in blocks.keys() if other != name)
        color = 'red' if active_here else 'blue'
        plt.scatter(x, y, c=color, s=200, zorder=3)
        plt.text(x, y + 0.1, name, ha='center', va='bottom', fontsize=8)
    plt.axis('equal')
    plt.axis('off')
    plt.tight_layout()
    fig_path = os.path.join(output_dir, f"{case_name}_map.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
# --------------------- SAVE EXCEL ---------------------------------
def run_all_cases(use_ml=False):
    all_expansion = []
    all_hydro = []
    for case_name in cases.keys():
        exp_df = build_expansion_table_for_case(case_name)
        hydro_df, P_node, pipe_flow = build_hydraulics_table_for_case(case_name, exp_df, use_ml=use_ml)
        all_expansion.append(exp_df)
        all_hydro.append(hydro_df)
        excel_path = os.path.join(output_dir, f"{case_name}_results.xlsx")
        with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
            exp_df.to_excel(writer, sheet_name="Expansion_Leq", index=False)
            hydro_df.to_excel(writer, sheet_name="Hydraulics", index=False)
        draw_case_map(case_name, pipe_flow)
        print(f"{case_name}: saved tables to {excel_path}")
    expansion_table = pd.concat(all_expansion, ignore_index=True)
    hydraulics_table = pd.concat(all_hydro, ignore_index=True)
    summary_path = os.path.join(output_dir, "All_Cases_Summary.xlsx")
    with pd.ExcelWriter(summary_path, engine="openpyxl") as writer:
        expansion_table.to_excel(writer, sheet_name="Expansion_All", index=False)
        hydraulics_table.to_excel(writer, sheet_name="Hydraulics_All", index=False)
    print(f"Summary saved to {summary_path}")
    return expansion_table, hydraulics_table
if __name__ == "__main__":
    expansion_table, hydraulics_table = run_all_cases()
