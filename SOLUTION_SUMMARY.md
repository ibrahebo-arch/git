# NE312 Design Project Solution - Workbook Updates

## ✓ Changes Added to NE312_WorkedExample_Solver.xlsx

---

## SHEET 1: Part I - Best Diameter

**Purpose:** Determine best pipe diameter (12", 14", 16", 18", 20", 24") for 7 scenarios

| Scenario | Mass Flow (lb/hr) | Pressure (psig) | T_sat (°F) | ρ (lb/ft³) |
|----------|------------------|-----------------|-----------|-----------|
| a | 600,000 | 230 | 396 | 0.52 |
| b | 600,000 | 180 | 373 | 0.60 |
| c | 400,000 | 230 | 396 | 0.52 |
| d | 400,000 | 180 | 373 | 0.60 |
| e | 150,000 | 180 | 373 | 0.60 |
| f | 150,000 | 130 | 345 | 0.73 |
| g | 80,000 | 130 | 345 | 0.73 |

**How to use:**
1. For each scenario, open the "Worked Example" sheet
2. Set P_in = scenario pressure
3. Set m_dot = scenario mass flow
4. Test each diameter: 12", 14", 16", 18", 20", 24"
5. Find which diameter gives **P_out ≥ P_min**
6. Record the **SMALLEST acceptable diameter**

---

## SHEET 2: Thermal Expansion

**Purpose:** Calculate thermal expansion in inches for 1000 ft of pipe (initially at 40°F)

| Scenario | Diameter (in) | Pressure (psig) | T_sat (°F) | ΔT (°F) | α (1/°F) | **ΔL (inches)** |
|----------|---------------|-----------------|-----------|---------|----------|-----------------|
| a | 12 | 250 | 406 | 366 | 7e-6 | **30.74** |
| b | 12 | 150 | 356 | 316 | 7e-6 | **26.54** |
| c | 24 | 250 | 406 | 366 | 7e-6 | **30.74** |
| d | 24 | 150 | 356 | 316 | 7e-6 | **26.54** |

**Formula:** 
```
ΔL (inches) = α × (T_sat - 40°F) × L_pipe × 12
            = 7e-6 × ΔT × 1000 ft × 12 inches/ft
```

**Example for 2a:**
- ΔL = 7e-6 × 366 × 1000 × 12 = 30.74 inches

---

## SHEET 3: Equivalent Lengths

**Purpose:** Calculate total equivalent length for piping systems with fittings

| Scenario | L_pipe (ft) | D (in) | Globe Valves | Gate Valves | Elbows | **L_eq (ft)** |
|----------|-------------|--------|--------------|-------------|--------|---------------|
| a | 3,000 | 14" | 2 | 0 | 28 | **4,773.3** |
| b | 4,000 | 16" | 0 | 2 | 28 | **5,138.7** |
| c | 3,500 | 18" | 0 | 2 | 40 | **5,321** |
| d | 6,000 | 24" | 0 | 2 | 50 | **9,028** |

**Formula:**
```
L_eq = L_pipe + (n_globe × K_globe × D) + (n_gate × K_gate × D) + (n_elbows × K_elbow × D)

Where:
  K_globe = 340 L/D (globe valve)
  K_gate = 7 L/D (gate valve)
  K_elbow = 30 L/D (90-degree elbow)
  D = diameter in feet
```

**Example for 4a (3000 ft of 14" pipe with 2 globe valves and 28 elbows):**
```
D = 14" = 14/12 = 1.1667 ft
L_eq = 3000 + (2 × 340 × 1.1667) + (0 × 7 × 1.1667) + (28 × 30 × 1.1667)
     = 3000 + 791.78 + 0 + 981.51
     = 4,773.3 ft ✓
```

---

## Summary of Solution Strategy

| Problem | Sheet Used | Method |
|---------|-----------|--------|
| **Part I: Best Diameter** | "Part I - Best Diameter" | Systematically test each diameter in "Worked Example" sheet; find smallest that meets pressure requirement |
| **Thermal Expansion** | "Thermal Expansion" | Use formula ΔL = α × ΔT × L × 12; results pre-calculated |
| **Equivalent Lengths** | "Equivalent Lengths" | Apply formula L_eq = L_pipe + fitting contributions; results pre-calculated |
| **Pipe Schedule** | Reference | Schedule 40 for ≤ 250 psig; Schedule 80 for higher pressures |

---

## Next Steps

1. **Open the workbook** in Excel: `D:\Project x\NE312_WorkedExample_Solver.xlsx`
2. **Review each new sheet** to understand the calculations
3. **Use the "Worked Example" sheet** to test pipe diameters for Part I
4. **Use the pre-calculated results** to verify your answers
5. **Take the Canvas quiz** with your answers

---

*Generated: May 29, 2026*
*Workbook: NE312_WorkedExample_Solver.xlsx*
