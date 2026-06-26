# Steam Network Project - Full Overview

## What this project does
This project simulates a steam distribution network for a campus/plant-style system.

It combines:
- Engineering calculations (fluid properties, pressure drops, equivalent lengths, thermal expansion)
- Scenario-based reliability analysis (different outage/failure cases)
- A desktop GUI for editing inputs and running simulations
- Export of results to Excel and PNG maps

The project currently has two main source files:
- smartlogic.py
- steam_gui.py

---

## File-by-file breakdown

### 1) smartlogic.py
Core solver and engineering logic.

Main responsibilities:
- Reads/derives steam properties:
  - Temperature from pressure
  - Density from steam tables
  - Viscosity from steam property tables
- Uses OCR on PDF tables for property extraction
- Uses Excel tables for pipe schedule/expansion-loop lookup
- Computes network flows across active graph paths
- Computes equivalent pipe lengths and thermal expansion
- Runs hydraulic pressure-drop calculations
- Tries nominal diameters (18, 20, 24 in) to satisfy pressure constraints
- Runs all configured outage cases and saves output files

Important internal sections:
- Memory/cache helpers
  - load_results(), save_result(), normalize_key()
  - Uses final_results_cache.json for cached property values
- Property extraction functions
  - finding_the_temp(...)
  - finding_the_density(...)
  - finding_the_viscosity(...)
- Table lookup functions
  - finding_the_sch(...)
  - finding_expansion_loop(...)
- Network setup
  - nodes, pipe_db, blocks, pipes
  - case definitions (Case A/B/C)
- Computation pipeline
  - compute_pipe_flows(...)
  - compute_expansion_for_pipe(...)
  - hydraulics_for_pipe(...)
  - ai_decision_agent(...)
  - build_expansion_table_for_case(...)
  - build_hydraulics_table_for_case(...)
  - run_all_cases()

---

### 2) steam_gui.py
PyQt5 desktop application that wraps the solver.

Main responsibilities:
- Presents editable tables for:
  - Building flow rates and minimum pressure requirements
  - Pipe lengths
  - Boiler pressures and flows
- Starts the simulation in a worker thread (non-blocking UI)
- Displays run status and logs
- Offers reset-to-default inputs
- Opens local results folder

Key classes:
- SolverThread: background thread calling smartlogic.run_all_cases()
- MainWindow: tabbed UI with Buildings, Pipes, Boilers, Results/Status

---

## Engineering model summary

### Network topology
- 2 boilers: Boiler A and Boiler B
- 7 load nodes: Bldg 1 to Bldg 7
- Interconnected pipe network with predefined lengths and elbows

### Cases analyzed
- Case A: Boiler B down + one pipe out
- Case B: Boiler A down + one pipe out
- Case C: Boiler B down + different pipe out

For each case, the solver:
1. Builds active graph (removing down boiler and out-of-service pipes)
2. Routes load demand from live boiler to loads (BFS pathing)
3. Aggregates mass flow per pipe
4. Evaluates thermal expansion and loop requirements
5. Computes equivalent length Leq
6. Solves hydraulics per segment
7. Checks pressure minimums and adjusts diameter decision

---

## Inputs used by the model

### Hardcoded scalar inputs
In smartlogic.py:
- Boiler pressures
- Building pressure constraints
- Mass flows
- Pipe lengths
- Fitting L/D assumptions (gate valve, elbow)
- Roughness and thermal expansion coefficient

### External files (currently hardcoded absolute paths)
- PDF steam tables (temperature/density)
- PDF viscosity table
- Excel expansion-loop table
- Excel pipe data table (nominal/schedule/radius)

Because paths are absolute, the project only runs as-is on the original machine unless you update paths.

---

## Outputs generated

Per case:
- Case_X_results.xlsx with sheets:
  - Expansion_Leq
  - Hydraulics
- Case_X_map.png network map

Global summary:
- All_Cases_Summary.xlsx with combined sheets:
  - Expansion_All
  - Hydraulics_All

Also generated:
- final_results_cache.json for cached OCR-derived properties

---

## Dependencies

Likely required Python packages:
- numpy
- pandas
- matplotlib
- openpyxl
- pdf2image
- pytesseract
- pillow
- pdfplumber
- easyocr
- PyQt5

System dependency:
- Tesseract OCR executable (currently expected at C:\Program Files\Tesseract-OCR\tesseract.exe)

Potential additional system requirement:
- Poppler binaries for pdf2image (depending on environment setup)

---

## How to run

### GUI mode
Run:
python steam_gui.py

This opens the desktop app where you can edit inputs and run the simulation.

### Script mode (no GUI)
Run:
python smartlogic.py

This executes run_all_cases() directly and writes outputs.

---

## Current limitations and risks

1. Hardcoded absolute paths
- Input PDFs/Excels and output folder are pinned to one local machine path.

2. Cache key mismatch risk
- Some cache key formats differ between read/save logic for density/temperature.
- This can cause cache misses or incorrectly stored values.

3. OCR fragility
- OCR parsing of tabular data can fail with scan quality or formatting changes.

4. Unit/column assumptions
- Table column indexing is assumed rigidly; format shifts may break parsing.

5. Minimal input validation in core solver
- GUI validates basic numeric conversion, but engineering sanity checks are limited.

---

## Suggested improvements

1. Move all paths to a config file
- Use relative paths from project root where possible.

2. Add requirements.txt and setup notes
- Improve reproducibility and onboarding.

3. Normalize cache API
- Unify key formats and save_result argument ordering.

4. Add logging and exception context
- Include case/pipe/node identifiers for easier debugging.

5. Add validation layer
- Range checks for pressures, flows, pipe dimensions.

6. Add automated tests
- Unit tests for interpolation, hydraulics, pathing, and case activation.

---

## Path to stronger AI

To evolve this tool from a rule-based expert system into a stronger AI system, the next upgrades would be:

1. Learn pressure-drop/error correction from historical plant data
- Train a model on real measured pressures vs predicted pressures.
- Use it to correct friction-factor or roughness assumptions automatically.

2. Use optimization to pick globally best diameters and routing cost
- Replace the "try 18/20/24" loop with a true optimizer.
- Minimize total cost (capital + pumping/energy) subject to pressure constraints.

3. Add anomaly detection for bad sensor or demand patterns
- Detect unrealistic flow/pressure values before they corrupt results.
- Flag outliers in building demand profiles or boiler output.

4. Add a trained surrogate model for fast what-if simulation
- Train a regression/neural model on solver outputs.
- Enable near-instant scenario exploration without re-running full hydraulics.

---

## Bottom line
This is an engineering decision-support tool for steam network operation under multiple outage cases.
It calculates thermal and hydraulic behavior, sizes/chooses pipe diameters under constraints, and exports structured results for engineering review.


## Corrections Applied to smartlogic.py

Based on inspection of `Project_Illustrated_Report+inspected.xlsx` (sheet `Inputs`) the following corrections were made:

| # | Parameter | Correction Applied |
|---|-----------|-------------------|
| 1 | **P_in (psig to psia)** | `get_fluid_props()` now converts psig to psia (+14.696) before calling steam table lookups |
| 2 | **n_el (elbows)** | Base elbows remain 2 per pipe. Each expansion loop adds 4 elbows (`total_elbows = elbows + 4*loops`) |
| 3 | **n_loop (expansion loops)** | Auto-calculated via `choose_loop_for_deltaL()` from expansion-loop table |
| 4 | **P_min** | Each building already has its own `P_min`. No change needed. |
| 5 | **v_g / rho_g (steam density)** | Extracted from PDF steam tables at runtime by `finding_the_density()` |
| 6 | **Area uses INNER diameter** | `ai_decision_agent()` now calls `get_inner_diameter_for_nominal()` for actual inner diameter |
| 7 | **H in Leq** | `2*H*loops` already used in `L_eq` formula. Confirmed correct. |

## Streamlit Dashboard

The project now includes `streamlit_app.py` — a fully dynamic dashboard that:

- **Edits all inputs** (pressures, flows, pipe lengths, elbows, L/D ratios) via sidebar controls
- **Edits all equations** in real time — type formulas using Python syntax; simulation recalculates instantly
- **Loads and displays** precomputed results from `results/` (all cases)
- **Shows interactive charts** matching the style in `image.png`:
  - Network flow maps from `*_map.png`
  - Pressure drop bar charts per case (with minimum pressure line)
  - Pipe mass-flow distribution
  - Thermal expansion per pipe segment
  - Equivalent length vs pipe length comparison
  - Reynolds number and friction factor overview
- **Runs the solver** on demand with current inputs and equations
- **Exports** results to Excel

### How dynamic equations work

Equations are defined as Python lambda strings in the sidebar:

```
Re          = density*diameter*velocity/viscosity
A_churchill = (2.457*log(1/((7/Re)**0.9+0.27*(roughness/diameter))))**16
B_churchill = (37350/Re)**16
f_churchill = 2*((8/Re)**12+(1/(A+B)**1.5))**(1/12)
dP_eq       = 2*f*length*density*velocity**2/(144*diameter)
```
