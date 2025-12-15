import pandas as pd
import numpy as np
import random
import os
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()
TOTAL_EMPLOYEES = 450
DATA_FOLDER = "data"

# Hierarchy & Geo-Cost Structure
BUSINESS_UNITS = {
    'North America': 1.0,   # Base Cost
    'EMEA': 0.85,           # 15% cheaper
    'APAC': 0.60            # 40% cheaper
}

DEPARTMENTS = {
    'Engineering': ['Software Engineer', 'Data Scientist', 'DevOps Engineer'],
    'Sales': ['Account Executive', 'Sales Development Rep'],
    'Product': ['Product Manager', 'UX Designer'],
    'HR': ['HRBP', 'Recruiter', 'L&D Specialist'],
    'Finance': ['Financial Analyst', 'Accountant']
}
LEVELS = ['Junior', 'Mid', 'Senior', 'Principal', 'Director']

def ensure_folder():
    if not os.path.exists(DATA_FOLDER): os.makedirs(DATA_FOLDER)

def generate_market_data():
    market_data = []
    # Base Salaries (North America Baseline)
    base_salaries = {'Engineering': 90000, 'Sales': 70000, 'Product': 100000, 'HR': 60000, 'Finance': 75000}
    level_multiplier = {'Junior': 0.8, 'Mid': 1.0, 'Senior': 1.3, 'Principal': 1.6, 'Director': 2.0}
    
    for dept, roles in DEPARTMENTS.items():
        for role in roles:
            for level in LEVELS:
                mid = base_salaries[dept] * level_multiplier[level]
                market_data.append({
                    "Role": role, "Level": level, "Department": dept,
                    "Base_NA": int(mid), "Base_EMEA": int(mid * 0.85), "Base_APAC": int(mid * 0.60)
                })
    
    df = pd.DataFrame(market_data)
    df.to_csv(f"{DATA_FOLDER}/market_bands.csv", index=False)
    print(f"✅ Generated Market Bands")
    return df

def generate_employees(market_df):
    employees = []
    for i in range(1001, 1001 + TOTAL_EMPLOYEES):
        bu = random.choice(list(BUSINESS_UNITS.keys()))
        cost_factor = BUSINESS_UNITS[bu]
        
        dept = random.choice(list(DEPARTMENTS.keys()))
        role = random.choice(DEPARTMENTS[dept])
        level = random.choices(LEVELS, weights=[0.2, 0.4, 0.25, 0.1, 0.05])[0]
        
        # Salary Calculation based on Location
        band_base = market_df[(market_df['Role'] == role) & (market_df['Level'] == level)].iloc[0]['Base_NA']
        salary = int(band_base * cost_factor * random.uniform(0.9, 1.1)) # +/- 10% variance
        
        # Successor Logic (Empty for 60% of leaders)
        successor = "N/A"
        if level in ['Principal', 'Director']:
            successor = "Defined" if random.random() > 0.6 else "Vacant"

        employees.append({
            "Employee_ID": i, "Name": fake.name(), "Business_Unit": bu,
            "Department": dept, "Role": role, "Level": level, "Salary": salary,
            "Compa_Ratio": round(random.uniform(0.85, 1.15), 2),
            "Successor_Status": successor
        })
            
    df = pd.DataFrame(employees)
    df.to_csv(f"{DATA_FOLDER}/employees.csv", index=False)
    print(f"✅ Generated Employees ({len(df)} rows)")
    return df

def generate_supplements(emp_df):
    # Performance & Attrition (Simplified)
    perf_data = []
    attr_data = []
    
    for _, row in emp_df.iterrows():
        rating = random.choices([1, 2, 3, 4, 5], weights=[0.05, 0.1, 0.5, 0.25, 0.1])[0]
        perf_data.append({
            "Employee_ID": row['Employee_ID'], "Year": 2024, 
            "Performance_Rating": rating, "Flight_Risk": "High" if rating > 3 and random.random() > 0.7 else "Low"
        })
        
    # Generate random exits
    for i in range(50):
        exiter = emp_df.sample(1).iloc[0]
        attr_data.append({
             "Exit_ID": 5000+i, "Department": exiter['Department'], 
             "Reason": random.choice(['Better Pay', 'Growth', 'Relocation'])
        })

    pd.DataFrame(perf_data).to_csv(f"{DATA_FOLDER}/performance.csv", index=False)
    pd.DataFrame(attr_data).to_csv(f"{DATA_FOLDER}/attrition.csv", index=False)
    print("✅ Generated Performance & Attrition")

if __name__ == "__main__":
    ensure_folder()
    mkt = generate_market_data()
    emp = generate_employees(mkt)
    generate_supplements(emp)