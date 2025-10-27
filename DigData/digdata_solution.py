# %% [code cell 1]
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
sns.set_theme()

# %% [code cell 3]
festival_journeys = pd.read_csv('/Users/geldi_lika/Documents/DIGDATA/Festival_Journeys_Updated.csv')
festival_journeys

# %% [code cell 5]
# Quick data checks
missing_values = festival_journeys.isna().sum()
total_missing = int(missing_values.sum())
summary_statistics = festival_journeys.describe()

categorical_columns = festival_journeys.select_dtypes(include=['object']).columns
unique_values = {col: festival_journeys[col].dropna().unique() for col in categorical_columns}

print(f'Total missing values in the dataset: {total_missing}')
print('\nMissing values by column:\n', missing_values)
print('\nSummary statistics (numeric):\n', summary_statistics)
print('\nUnique values in categorical columns:')
for k, v in unique_values.items():
    print(f' - {k}: {v[:20]}{" ..." if len(v)>20 else ""}')

# %% [code cell 7]
# Make sure key numeric columns are numeric (safe-guard)
num_cols_force = [
    'distance','travel_time','carpooling',
    'Emissions_per_Mile','fare_per_mile',
    'Parking_Fee','Electric_Charging_Fee_per_mile','Petrol_Fee_per_mile',
    'Congestion_Factor_Mode','Congestion_Factor_Weather','Congestion_Factor_Carpooling','Congestion_Factor_Day',
    'Total_Congestion_Factor','Delay_Emissions',
    'Total_Emissions','Emissions_per_Person','Total_Cost','Cost_Per_Emission'
]
for c in num_cols_force:
    if c in festival_journeys.columns:
        festival_journeys[c] = pd.to_numeric(festival_journeys[c], errors='coerce')

# %% [code cell 9]
# Visualise distributions of numerical features
numerical_columns = festival_journeys.select_dtypes(include=['float64', 'int64']).columns

for column in numerical_columns:
    plt.figure(figsize=(8, 4))
    sns.histplot(festival_journeys[column], kde=True, bins=30)
    plt.title(f'Distribution of {column}')
    plt.xlabel(column)
    plt.ylabel('Frequency')
    plt.tight_layout()
    plt.show()

# %% [code cell 11]
# Correlation heatmap (numerical only)
correlation_matrix = festival_journeys[numerical_columns].corr(numeric_only=True)

plt.figure(figsize=(12, 8))
sns.heatmap(correlation_matrix, annot=False, cmap='coolwarm', cbar=True)
plt.title('Correlation Heatmap of Numerical Features')
plt.tight_layout()
plt.show()

# %% [code cell 13]
# Boxplots to spot outliers
for column in numerical_columns:
    plt.figure(figsize=(8, 4))
    sns.boxplot(x=festival_journeys[column])
    plt.title(f'Boxplot of {column}')
    plt.xlabel(column)
    plt.tight_layout()
    plt.show()

# %% [code cell 14]
# (Re)calculate Total_Cost in case you need it refreshed
festival_journeys['Total_Cost'] = (
    festival_journeys['fare_per_mile'].fillna(0) * festival_journeys['distance'].fillna(0) +
    festival_journeys['Parking_Fee'].fillna(0) +
    festival_journeys['Electric_Charging_Fee_per_mile'].fillna(0) * festival_journeys['distance'].fillna(0) +
    festival_journeys['Petrol_Fee_per_mile'].fillna(0) * festival_journeys['distance'].fillna(0)
)
festival_journeys[['Total_Cost','distance','fare_per_mile','Parking_Fee','Electric_Charging_Fee_per_mile','Petrol_Fee_per_mile']].head()

# %% [code cell 16]
# Clean rows with 'Unknown' in key categoricals (keeps charts tidy)
for col in ['mode_of_transport','weather','day']:
    if col not in festival_journeys.columns:
        festival_journeys[col] = 'Unknown'

festival_journeys_cleaned = festival_journeys[
    ~festival_journeys[['mode_of_transport', 'weather', 'day']].isin(['Unknown']).any(axis=1)
].copy()

# %% [code cell 17]
# Grouped summaries (mode, weather, day)
transport_analysis = festival_journeys_cleaned.groupby('mode_of_transport').agg(
    Total_Emissions=('Total_Emissions', 'sum'),
    Average_Emissions=('Total_Emissions', 'mean'),
    Total_Costs=('Total_Cost', 'sum'),
    Average_Costs=('Total_Cost', 'mean')
).reset_index()

weather_analysis = festival_journeys_cleaned.groupby('weather').agg(
    Total_Emissions=('Total_Emissions', 'sum'),
    Average_Emissions=('Total_Emissions', 'mean'),
    Total_Costs=('Total_Cost', 'sum'),
    Average_Costs=('Total_Cost', 'mean')
).reset_index()

day_analysis = festival_journeys_cleaned.groupby('day').agg(
    Total_Emissions=('Total_Emissions', 'sum'),
    Average_Emissions=('Total_Emissions', 'mean'),
    Total_Costs=('Total_Cost', 'sum'),
    Average_Costs=('Total_Cost', 'mean')
).reset_index()

transport_analysis, weather_analysis, day_analysis

# %% [code cell 18]
# Visuals: total emissions by mode / weather / day
plt.figure(figsize=(10, 6))
sns.barplot(data=transport_analysis, x='mode_of_transport', y='Total_Emissions', palette='Blues_d')
plt.title('Total Emissions by Mode of Transport')
plt.xlabel('Mode of Transport')
plt.ylabel('Total Emissions (g CO₂)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

plt.figure(figsize=(10, 6))
sns.barplot(data=weather_analysis, x='weather', y='Total_Emissions', palette='Greens_d')
plt.title('Total Emissions by Weather')
plt.xlabel('Weather')
plt.ylabel('Total Emissions (g CO₂)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

plt.figure(figsize=(10, 6))
sns.barplot(data=day_analysis, x='day', y='Total_Emissions', palette='Oranges_d')
plt.title('Total Emissions by Day')
plt.xlabel('Day')
plt.ylabel('Total Emissions (g CO₂)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# %% [code cell 19]
# Mean congestion factors by category (columns expected in the CSV)
for c in ['Congestion_Factor_Mode','Congestion_Factor_Weather','Congestion_Factor_Carpooling','Congestion_Factor_Day','Total_Congestion_Factor']:
    if c not in festival_journeys_cleaned.columns:
        festival_journeys_cleaned[c] = pd.NA

congestion_mode_trends = festival_journeys_cleaned.groupby('mode_of_transport', as_index=False).agg(
    Mean_Congestion_Factor_Mode=('Congestion_Factor_Mode', 'mean')
)
congestion_weather_trends = festival_journeys_cleaned.groupby('weather', as_index=False).agg(
    Mean_Congestion_Factor_Weather=('Congestion_Factor_Weather', 'mean')
)
congestion_carpooling_trends = festival_journeys_cleaned.groupby('carpooling', as_index=False).agg(
    Mean_Congestion_Factor_Carpooling=('Congestion_Factor_Carpooling', 'mean')
)
congestion_day_trends = festival_journeys_cleaned.groupby('day', as_index=False).agg(
    Mean_Congestion_Factor_Day=('Congestion_Factor_Day', 'mean')
)

congestion_mode_trends, congestion_weather_trends, congestion_carpooling_trends, congestion_day_trends

# %% [code cell 20]
# Congestion trends visuals
plt.figure(figsize=(10, 5))
sns.barplot(data=congestion_mode_trends, x='mode_of_transport', y='Mean_Congestion_Factor_Mode', palette='Purples_d')
plt.title('Mean Base Congestion Factor by Mode')
plt.xlabel('Mode of Transport')
plt.ylabel('Mean Base Congestion Factor')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

plt.figure(figsize=(10, 5))
sns.barplot(data=congestion_weather_trends, x='weather', y='Mean_Congestion_Factor_Weather', palette='Greens_d')
plt.title('Mean Weather Congestion Factor')
plt.xlabel('Weather')
plt.ylabel('Mean Weather Factor')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

plt.figure(figsize=(8, 5))
sns.barplot(data=congestion_carpooling_trends, x='carpooling', y='Mean_Congestion_Factor_Carpooling', palette='Blues_d')
plt.title('Mean Congestion Factor by Carpool Size')
plt.xlabel('Carpooling (passengers)')
plt.ylabel('Mean Carpool Factor')
plt.tight_layout()
plt.show()

plt.figure(figsize=(8, 5))
sns.barplot(data=congestion_day_trends, x='day', y='Mean_Congestion_Factor_Day', palette='Oranges_d')
plt.title('Mean Day-of-Week Congestion Factor')
plt.xlabel('Day')
plt.ylabel('Mean Day Factor')
plt.tight_layout()
plt.show()

# %% [code cell 22]
# Origin-level: lowest average emissions mode per origin
origin_mode = festival_journeys_cleaned.groupby(['origin','mode_of_transport']).agg(
    avg_emissions=('Total_Emissions','mean'),
    avg_cost=('Total_Cost','mean'),
    trips=('Total_Emissions','size')
).reset_index()

best_by_origin = origin_mode.sort_values(['origin','avg_emissions']).drop_duplicates('origin', keep='first')
best_by_origin.head(25)

# %% [code cell 24]
# Cost vs Emissions scatter by mode
if {'Total_Emissions','Total_Cost','mode_of_transport'}.issubset(festival_journeys_cleaned.columns):
    plt.figure(figsize=(8,6))
    for m, g in festival_journeys_cleaned.groupby('mode_of_transport'):
        plt.scatter(g['Total_Emissions'], g['Total_Cost'], alpha=0.4, label=m)
    plt.xlabel('Total Emissions (g CO₂)')
    plt.ylabel('Total Cost (£)')
    plt.title('Cost vs Emissions by Mode')
    plt.legend()
    plt.tight_layout()
    plt.show()

# %% [code cell 26]
# Final summaries
greenest = festival_journeys_cleaned.groupby('mode_of_transport')['Total_Emissions'].mean().sort_values().head(3)
cheapest = festival_journeys_cleaned.groupby('mode_of_transport')['Total_Cost'].mean().sort_values().head(3)
worst_emissions = festival_journeys_cleaned.groupby('mode_of_transport')['Total_Emissions'].mean().sort_values(ascending=False).head(1)

print("\nGreenest motorised (lowest avg emissions):\n", greenest)
print("\nCheapest overall (lowest avg cost):\n", cheapest)
print("\nWorst for emissions:\n", worst_emissions)
