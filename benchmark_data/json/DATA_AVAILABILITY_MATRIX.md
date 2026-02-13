# PDR Benchmark Data Availability Matrix

## Summary

Not all codes submitted results for all models. This document shows exactly which
model/code combinations are available in the extracted dataset.

**Overall Statistics:**
- Total possible combinations: 88 (8 models × 11 codes)
- Available combinations: 83 (94.3%)
- Missing combinations: 5 (5.7%)

---

## Data Availability Matrix

✓ = Data available
✗ = Data not submitted

| Code        | F1 | F2 | F3 | F4 | V1 | V2 | V3 | V4 | Total |
|-------------|----|----|----|----|----|----|----|----|-------|
| KOSMA       | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | 8/8   |
| CLOUDY      | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | 8/8   |
| Meudon      | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | 8/8   |
| UCL_PDR     | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | 8/8   |
| Leiden      | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | 8/8   |
| HTBKW       | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | 8/8   |
| Sternberg   | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | 8/8   |
| Bensch      | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✗  | 7/8   |
| Meijerink   | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | 8/8   |
| COSTAR      | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | ✓  | 8/8   |
| Morata      | ✓  | ✓  | ✓  | ✓  | ✗  | ✗  | ✗  | ✗  | 4/8   |
| **Total**   |11/11|11/11|11/11|11/11|10/11|10/11|10/11|9/11| **83/88** |

---

## Missing Combinations (5 total)

1. **Morata / V1** - Variable temperature model not submitted
2. **Morata / V2** - Variable temperature model not submitted
3. **Morata / V3** - Variable temperature model not submitted
4. **Morata / V4** - Variable temperature model not submitted
5. **Bensch / V4** - High density, high radiation model not submitted

---

## Model Coverage

### Fixed Temperature Models (F1-F4)
**100% coverage** - All 11 codes submitted all 4 fixed-T models
- F1: 11/11 codes ✓
- F2: 11/11 codes ✓
- F3: 11/11 codes ✓
- F4: 11/11 codes ✓

### Variable Temperature Models (V1-V4)
**Partial coverage** - Some codes did not submit variable-T models
- V1: 10/11 codes (missing: Morata)
- V2: 10/11 codes (missing: Morata)
- V3: 10/11 codes (missing: Morata)
- V4: 9/11 codes (missing: Morata, Bensch)

---

## Code Completeness

### Complete Submission (8/8 models)
These codes submitted results for all benchmark models:
1. **KOSMA** - 8/8 ✓
2. **CLOUDY** - 8/8 ✓
3. **Meudon** - 8/8 ✓
4. **UCL_PDR** - 8/8 ✓
5. **Leiden** - 8/8 ✓
6. **HTBKW** - 8/8 ✓
7. **Sternberg** - 8/8 ✓
8. **Meijerink** - 8/8 ✓
9. **COSTAR** - 8/8 ✓

### Partial Submission
- **Bensch**: 7/8 models (missing V4)
- **Morata**: 4/8 models (submitted only fixed-T models F1-F4)

---

## Notes

1. **Morata**: Only submitted fixed temperature models (F1-F4). The code may not have
   included self-consistent thermal balance calculations for the benchmark.

2. **Bensch/V4**: The most extreme model (high density 10⁵·⁵ cm⁻³, high radiation χ=10⁵)
   was not submitted. Possible reasons:
   - Convergence issues at extreme parameters
   - Model limitations at high density/radiation
   - Technical submission issues

3. **For comparisons**: When comparing KOSMA-tau results against the ensemble:
   - F-models: Can compare against all 11 codes
   - V1-V3: Can compare against 10 codes (exclude Morata)
   - V4: Can compare against 9 codes (exclude Morata and Bensch)

---

## Implications for KOSMA-tau Validation

### Ensemble Statistics
When computing ensemble median/spread for comparison:
- **F-models**: Use all 11 codes for robust statistics
- **V1-V3**: Use 10 codes (sufficient for median)
- **V4**: Use 9 codes (still adequate, but slightly less robust)

### Missing Data Handling
The analysis pipeline should:
1. Check data availability before computing ensemble statistics
2. Report actual number of codes used in each comparison
3. Flag V4 comparisons as having reduced ensemble size

### Recommended Approach
```python
# When computing ensemble median for V4
available_codes = ['KOSMA', 'CLOUDY', 'Meudon', 'UCL_PDR', 'Leiden',
                   'HTBKW', 'Sternberg', 'Meijerink', 'COSTAR']
# Note: Excludes Morata and Bensch

print(f"V4 comparison: {len(available_codes)} codes in ensemble")
```

---

## Data Source

Original data: PDRBenchmarkTools.m (Röllig et al. 2007)
Extraction date: 2026-02-02
Extraction success rate: 94.3%
