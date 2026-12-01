import pandas as pd

SAP_DOCUMENT = """
Section 4.1: Analysis Populations
- Safety Population (SAFFL): All randomized subjects who received at least one dose of study medication. 
  Derived as 'Y' if TRTSDT is not missing, else 'N'.
- Intent-to-Treat Population (ITTFL): All randomized subjects regardless of treatment received.
  Derived as 'Y' if RANDDT is not missing, else 'N'.

Section 5.2: Baseline Age Derivation
- AGEGR1: Categorized as '<65' if AGE < 65, and '>=65' if AGE >= 65.
"""

def get_mock_adsl() -> pd.DataFrame:
    data = {
        "USUBJID": ["SUBJ-101", "SUBJ-102", "SUBJ-103", "SUBJ-104"],
        "AGE":[45, 72, 65, 50],
        "AGEGR1": ["<65", ">=65", "<65", "<65"],  # Intentional bug: SUBJ-103 is 65, should be '>=65'
        "RANDDT": ["2026-01-10", "2026-01-12", "2026-01-15", "2026-01-18"],
        "TRTSDT": ["2026-01-11", None, "2026-01-16", "2026-01-19"],
        "SAFFL": ["Y", "N", "Y", "Y"]
    }
    return pd.DataFrame(data)
