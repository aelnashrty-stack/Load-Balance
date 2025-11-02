#!/usr/bin/env python
# coding: utf-8

# In[21]:


import pandas as pd

# Load Excel file
df = pd.read_excel("E:/Africell angola/Weekly report/Year 2025/Templates/BH LTE.XLSX")

# Remove rows with any NaN
df = df.dropna()

# Extract Sector and Band from LNCEL name
df['Sector'] = df['LNCEL name'].astype(str).str[-1]
df['Band'] = df['LNCEL name'].astype(str).str[-2]

# Drop unnecessary column
df = df.drop(columns=['Period start time'], errors='ignore')

# Convert all KPI columns to numeric, excluding grouping columns
exclude_cols = ['LNCEL name', 'Band', 'Sector', 'LNBTS name']
for col in df.columns:
    if col not in exclude_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# Group by cell and average numeric columns
avg_df = df.groupby(['LNCEL name', 'Band', 'Sector', 'LNBTS name'], as_index=False).mean()

# Now check inter-band imbalance within each (LNBTS name, Sector)
group_cols = ['LNBTS name', 'Sector']
violation_results = []

for (lnbts, sector), group in avg_df.groupby(group_cols):
    entry = {
        'LNBTS name': lnbts,
        'Sector': sector
    }

    # PRB Utilization Violation
    prb_max = group['E-UTRAN Avg PRB usage per TTI DL'].max()
    prb_min = group['E-UTRAN Avg PRB usage per TTI DL'].min()
    entry['PRB Violation'] = (prb_max - prb_min) > 30

    # User THP Violation
    thp_sum = group['E-UTRAN avg IP sched thp DL, QCI9'].sum()
    if thp_sum > 0:
        thp_norm = group['E-UTRAN avg IP sched thp DL, QCI9'] / thp_sum
        thp_ratio = thp_norm.max() / thp_norm.min()
        entry['User THP Violation'] = thp_ratio > 1.3
    else:
        entry['User THP Violation'] = False

    # Traffic Violation
    traffic_sum = group['PDCP SDU Volume, DL'].sum()
    if traffic_sum > 0:
        traffic_norm = group['PDCP SDU Volume, DL'] / traffic_sum
        traffic_ratio = traffic_norm.max() / traffic_norm.min()
        entry['Traffic Violation'] = traffic_ratio > 1.3
    else:
        entry['Traffic Violation'] = False

    violation_results.append(entry)

# Create violation DataFrame
violation_df = pd.DataFrame(violation_results)

# Merge violations into avg_df
avg_df_with_violations = avg_df.merge(violation_df, on=['LNBTS name', 'Sector'], how='left')

# Save and print preview
avg_df_with_violations.to_excel(
    "E:/Africell angola/Weekly report/Year 2025/Templates/output_with_sector_band.xlsx", index=False)

print(avg_df_with_violations.head())


# In[ ]:




