import pandas as pd
import numpy as np
import matplotlib.pylot as plt
import matplotlib.ticker as mticker

print("="*50)
print("   GLOBAL CLIMATE DATA STORY")
print("="*50)

#STEP 1: GENERATE REALISTIC DATASET
np.random.seed(42)
years = list(range(1974, 2024)) #50 years


#Realistic warming trend: base temp + slight upward drift + noise
def gen_temps(base, trend=0.025, noise=0.4):
    return [round(base + trend * i + np.random.normal(0, noise), 2) for i in range(50)]

raw_data = {
    "Year": years,
    "Delhi": gen_temps(25.2, trend=0.035),
    "London": gen_temps(11.3, trend=0.020),
    "New_York": gen_temps(13.1, trend=0.022),
    "Sydney": gen_temps(17.8, trend=0.018),
    "Moscow": gen_temps(5.8, trend=0.028)
}

df = pd.DataFrame(raw_data)

#INJECTING THE MISSING VALUES (REALISTIC DIRTY DATA)
missing_indices = np.random.choice(df.index, size=8, replace=False)
cities = ["Delhi", "London", "New_York", "Sydney", "Moscow"]
for idx in missing_indices:
    city = np.random.choice(cities)
    df.at[idx, city] = np.nan

print(f"STEP 1: DATASET CREATED -- {len(df)} years x {len(cities)} cities")
print(f"   Missing values found: {df[cities].isnull().sum().sum()}")
print(f"\n Sample (first 5 rows)")
print(df.head().to_string(index=False))

#STEP 2: CLEAN THE DATA
print("\n STEP 2: CLEANING MISSING VALUES...")
before_nulls = df[cities].isnull().sum().sum()

#Fill each city's missing values with its own column mean
for city in cities:
    city_mean = df[city].mean()
    null_count = df[city].isnull().sum()
    df[city].fillna(round(city_mean, 2), inplace=True)
    if null_count > 0:
        print(f" {city:<12}: filled {null_count} missing values with mean={city_mean:.2f}℃")

after_nulls = df[cities].isnull().sum().sum()
print(f" Before: {before_nulls} → After: {after_nulls}nulls")

#STEP 3: ANALYZE THE DATA WITH NUMPY
print("\n STEP 3: CITY-BY-CITY ANALYSIS")
print("-" * 55)
print(f"{'City':<12} {'1974':>7} {'2023':>7} {'Temp':>7} {'Min':>6} {'Max':>6} {'Avg':>7}")
print("-" * 55)
for city in cities:
    temps = df[city].values
    temp_1974 = temps[0]
    temp_2023 = temps[-1]
    delta = temp_2023 - temp_1974
    trend_dir = "↑" if delta > 0 else "↓" 
    print(f"{city:<12} {temp_1974:>7.2f} {temp_2023:>7.2f} {trend_dir}{abs(delta):>6.2f} {temps.min():>6.2f} {temps.max():>6.2f} {temps.mean():>7.2f}")

#HOTTEST YEAR (GLOBAL AVERAGE)
df["Global_Avg"] = df[cities].mean(axis=1)
hottest_year = df.loc[df["Global_Avg"].idxmax(), "Year"]
coldest_year = df.loc[df["Global_Avg"].idxmin(), "Year"]
print(f"\n Hottest year (global avg): {hottest_year} ({df['Global_Avg'].max():.2f}℃)")
print(f" Coldest year (global avg): {coldest_year} ({df['Global_Avg'].min():.2f}℃)")

#DECADE AVERAGES (GLOBAL AVERAGE)
print("\n DECADE AVERAGES (GLOBAL AVERAGE)")
for decade_start in range(1974, 2024, 10):
    decade_end = min(decade_start + 9, 2023)
    decade_data = df[(df["Year"] >= decade_start) & (df["Year"] <= decade_end)]["Global_Avg"]
    print(f" {decade_start}-{decade_end}: {decade_data.mean():.2f}℃")

#STEP 4: VISUALIZE
print("\n STEP 4: BULDING THE THREE PANEL DASHBOARD WITH VISUAL GRAPHS FOR BETTER UNDERSTANDING AND INTERPRETATION")
colors = {
    "Delhi": "red",
    "London": "blue",
    "New_York": "green",
    "Sydney": "orange",
    "Moscow": "purple"
}

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle("50 years of global temperature trends", fontsize=15, fontweight="bold")
fig.patch.set_facecolor("#f0f4f8")

#PANEL 1: LINE CHART SHOWING ALL CITY TRENDS
ax1 = axes[0]
for city in cities:
    ax1.plot(df["Year"], df[city], linewidth=1.8, color=colors)