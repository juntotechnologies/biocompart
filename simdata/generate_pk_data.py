import numpy as np
import polars as pl
from pathlib import Path

def generate_iv_bolus_data(
    dose=100,  # mg
    v=10,      # L
    ke=0.1,    # hr^-1
    time_points=np.linspace(0, 24, 25)  # 24 hours, 25 points
):
    """Generate IV bolus data with first-order elimination"""
    conc = (dose/v) * np.exp(-ke * time_points)
    
    df = pl.DataFrame({
        "time": time_points,
        "concentration": conc,
        "dose": [dose] * len(time_points),
        "subject_id": ["SUBJ_001"] * len(time_points)  # Usually have subject IDs in clinical data
    })
    
    return df

def generate_iv_infusion_data(
    infusion_rate=10,  # mg/hr
    duration=2,        # hr
    v=10,             # L
    ke=0.1,           # hr^-1
    time_points=np.linspace(0, 24, 25)  # 24 hours, 25 points
):
    """Generate IV infusion data"""
    conc = []
    total_dose = infusion_rate * duration  # mg
    
    for t in time_points:
        if t <= duration:
            # During infusion
            c = (infusion_rate/(v*ke)) * (1 - np.exp(-ke * t))
        else:
            # Post infusion
            c = (infusion_rate/(v*ke)) * (1 - np.exp(-ke * duration)) * np.exp(-ke * (t - duration))
        conc.append(c)
    
    df = pl.DataFrame({
        "time": time_points,
        "concentration": conc,
        "dose": [total_dose] * len(time_points),
        "infusion_duration": [duration] * len(time_points),
        "subject_id": ["SUBJ_001"] * len(time_points)
    })
    
    return df

def generate_two_compartment_data(
    dose=100,         # mg
    v1=10,           # L (central)
    v2=20,           # L (peripheral)
    k12=0.15,        # hr^-1 (central to peripheral)
    k21=0.1,         # hr^-1 (peripheral to central)
    k10=0.1,         # hr^-1 (elimination from central)
    time_points=np.linspace(0, 24, 25)  # 24 hours, 25 points
):
    """Generate two-compartment IV bolus data"""
    # Calculate hybrid rate constants
    beta = 0.5 * (k12 + k21 + k10 - np.sqrt((k12 + k21 + k10)**2 - 4*k21*k10))
    alpha = (k21 * k10) / beta
    
    A = dose/v1 * (alpha - k21)/(alpha - beta)
    B = dose/v1 * (k21 - beta)/(alpha - beta)
    
    conc = A * np.exp(-alpha * time_points) + B * np.exp(-beta * time_points)
    
    df = pl.DataFrame({
        "time": time_points,
        "concentration": conc,
        "dose": [dose] * len(time_points),
        "subject_id": ["SUBJ_001"] * len(time_points)
    })
    
    return df

def main():
    # Create output directory if it doesn't exist
    output_dir = Path("simdata/data")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate and save IV bolus data
    iv_bolus_df = generate_iv_bolus_data()
    iv_bolus_df.write_csv(output_dir / "iv_bolus_data.csv")
    
    # Generate and save IV infusion data
    iv_infusion_df = generate_iv_infusion_data()
    iv_infusion_df.write_csv(output_dir / "iv_infusion_data.csv")
    
    # Generate and save two-compartment data
    two_comp_df = generate_two_compartment_data()
    two_comp_df.write_csv(output_dir / "two_compartment_data.csv")

if __name__ == "__main__":
    main() 