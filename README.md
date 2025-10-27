# DigData – Festival Journeys Analysis

Quick EDA and visuals for the Festival Journeys dataset. It cleans columns, recalculates totals, and plots costs vs emissions and congestion trends. The script ends with simple “greenest vs cheapest” summaries.

## Requirements
- Python 3.9+
- pandas, matplotlib, seaborn

Install:
pip install pandas matplotlib 

Data files:
 - Place the datasets alongside the script (or update the paths):
 - Festival_Journeys_Updated.csv
 - Optional lookup sheets: congestion, extra costs, emissions, eco-consciousness, delays (if you add them later)

# Run
python digdata_solution.py

# What it does:
 - Loads data from Festival_Journeys_Updated.csv and prints quick checks for missing values and unique categories.
 - Coerces numerics for key columns like distance, fares, fees, congestion factors, emissions, costs.
 - Recalculates Total_Cost from fare per mile + parking + charging + petrol.
 - Cleans “Unknown” rows for tidy charts on mode, weather, day.
 - Charts: 
    - Histograms for all numeric columns
    - Correlation heatmap
    - Boxplots for outliers
    - Bar charts: total emissions by mode, weather, day
    - Bar charts: mean congestion factors by mode, weather, carpooling, day
    - Scatter: cost vs emissions by mode
    - All plots are generated with matplotlib/seaborn and shown interactively.
  - Summaries:
    - Best (lowest-emission) mode per origin
    - Top 3 greenest modes on average
    - Top 3 cheapest modes on average
    - Worst mode for emissions
    - These print to the console.
   
# Change paths or options:
Open digdata_solution.py and edit:
  - The CSV path near the top where pd.read_csv(...) is called
  - Thresholds or column names if your dataset headers differ

# Notes:
  - The script expects columns such as mode_of_transport, weather, day, Total_Emissions, Total_Cost, fare_per_mile, and fee columns. If they are missing the code safely creates blanks for congestion fields before plotting.
  - Plots display to screen. Save them by wrapping each plt.show() with plt.savefig(...) if needed.
