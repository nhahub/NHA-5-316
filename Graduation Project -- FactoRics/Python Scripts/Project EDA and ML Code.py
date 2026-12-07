# -*- coding: utf-8 -*-
"""
FactoRics - Layer 2: Exploratory Data Analysis & Machine Learning Models
Author: Aisha Mohamed Kamel
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, KFold, cross_val_score
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import mean_absolute_error, r2_score

# Set global visualization style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.dpi'] = 120

# 1. Load Clean Datasets from SQL & Python Outputs

DailyMLMasterData = pd.read_csv('E:/DEPI/Grand Project/FactoRics KPIs.csv')
DailyMLMasterData['date'] = pd.to_datetime(DailyMLMasterData['date'])
DailyMLMasterData = DailyMLMasterData.sort_values('date').reset_index(drop=True)

HourlyOperationBreakdown = pd.read_csv('E:/DEPI/Grand Project/Clean_HourlyOperationBreakdown.csv')
ProcessedHourlyData = pd.read_csv('E:/DEPI/Grand Project/Clean_ProcessedHourlyData.csv')

print("Master dataset loaded successfully. Shape:", DailyMLMasterData.shape)

# 2. Exploratory Data Analysis (EDA Visualizations)

# Question 1: Which operational days dropped below the 75% safety threshold?
plt.figure(figsize=(12, 5))
plt.plot(DailyMLMasterData['date'], DailyMLMasterData['efficiency'] * 100, marker='o', color='#2b5c8f', linewidth=2, label='Daily Efficiency (%)')
plt.axhline(y=75, color='#d9534f', linestyle='--', linewidth=1.8, label='Safety Threshold (75%)')

danger_days = DailyMLMasterData[DailyMLMasterData['efficiency'] < 0.75]
plt.scatter(danger_days['date'], danger_days['efficiency'] * 100, color='#d9534f', s=80, zorder=5)

plt.title('Daily Production Efficiency Trend & Sub-Optimal Levels (< 75%)', fontsize=13, fontweight='bold')
plt.xlabel('Operation Date')
plt.ylabel('Efficiency (%)')
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Question 2: How do Minor Stoppages vs. Major Downtime impact efficiency?
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

sns.regplot(data=DailyMLMasterData, x='total_minor_hours', y='efficiency', ax=axes[0], color='#4C72B0', scatter_kws={'alpha': 0.7})
axes[0].set_title('Impact of Minor Stoppages on Efficiency', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Total Minor Stoppages (Hours)')
axes[0].set_ylabel('Efficiency')

sns.regplot(data=DailyMLMasterData, x='total_major_hours', y='efficiency', ax=axes[1], color='#DD8452', scatter_kws={'alpha': 0.7})
axes[1].set_title('Impact of Major Downtime on Efficiency', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Total Major Downtime (Hours)')
axes[1].set_ylabel('Efficiency')

plt.tight_layout()
plt.show()

# Question 3: Which operating hours experience peak downtime and lowest efficiency?
HourlyAverageSummary = HourlyOperationBreakdown.groupby('hour_start')[['efficiency', 'downtime_h']].mean().reset_index()

fig, ax1 = plt.subplots(figsize=(11, 5))
ax1.bar(HourlyAverageSummary['hour_start'], HourlyAverageSummary['downtime_h'], color='#e07a5f', alpha=0.7, label='Avg Downtime (Hours)')
ax1.set_xlabel('Hour of Day (Start)')
ax1.set_ylabel('Avg Downtime (Hours)', color='#e07a5f')

ax2 = ax1.twinx()
ax2.plot(HourlyAverageSummary['hour_start'], HourlyAverageSummary['efficiency'] * 100, color='#3d405b', marker='o', linewidth=2.5, label='Avg Efficiency (%)')
ax2.set_ylabel('Avg Efficiency (%)', color='#3d405b')

plt.title('Hourly Average Efficiency vs. Downtime Across Shifts', fontsize=13, fontweight='bold')
plt.tight_layout()
plt.show()

# 3. Model 1: Baseline Daily Efficiency Prediction (Random Forest)

efficiency_feature_cols = [
    'product_type_l', 'monitored_time_dec', 'minor_stoppages_count',
    'major_downtime_count', 'total_minor_hours', 'total_major_hours'
]
features_efficiency = DailyMLMasterData[efficiency_feature_cols]
target_efficiency = DailyMLMasterData['efficiency']

x_train_eff, x_test_eff, y_train_eff, y_test_eff = train_test_split(
    features_efficiency, target_efficiency, test_size=0.2, random_state=42
)

RandomForestEfficiencyModel = RandomForestRegressor(n_estimators=100, random_state=42, max_depth=5)
RandomForestEfficiencyModel.fit(x_train_eff, y_train_eff)
pred_daily_efficiency = RandomForestEfficiencyModel.predict(x_test_eff)

print("\n--- Model 1: Baseline Daily Efficiency Evaluation ---")
print(f"MAE: {mean_absolute_error(y_test_eff, pred_daily_efficiency):.4f}")
print(f"R2 Score: {r2_score(y_test_eff, pred_daily_efficiency):.4f}")

plt.figure(figsize=(9, 4.5))
plt.plot(range(len(y_test_eff)), y_test_eff.values * 100, marker='o', label='Actual Efficiency (%)', color='#2b5c8f')
plt.plot(range(len(pred_daily_efficiency)), pred_daily_efficiency * 100, marker='x', linestyle='--', label='Predicted Efficiency (%)', color='#e07a5f')
plt.title('Model 1 Evaluation: Actual vs. Predicted Efficiency', fontsize=12, fontweight='bold')
plt.xlabel('Test Sample Index')
plt.ylabel('Efficiency (%)')
plt.legend()
plt.tight_layout()
plt.savefig('model1_efficiency_evaluation.png', dpi=300)
plt.show()

# Model 2: Next-Day Downtime & Expected Units Forecasting

DailyForecastData = DailyMLMasterData.copy()
DailyForecastData['next_day_downtime'] = DailyForecastData['logged_downtime_hours'].shift(-1)
DailyForecastData['next_day_units'] = DailyForecastData['units_produced'].shift(-1)
DailyForecastData['rolling_3d_downtime'] = DailyForecastData['logged_downtime_hours'].rolling(3, min_periods=1).mean()
DailyForecastData['rolling_3d_efficiency'] = DailyForecastData['efficiency'].rolling(3, min_periods=1).mean()

DailyForecastData.dropna(subset=['next_day_downtime', 'next_day_units'], inplace=True)

downtime_feature_cols = [
    'logged_downtime_hours', 'minor_stoppages_count', 'major_downtime_count',
    'efficiency', 'rolling_3d_downtime', 'rolling_3d_efficiency'
]
features_downtime = DailyForecastData[downtime_feature_cols]
target_downtime = DailyForecastData['next_day_downtime']

split_index = int(len(DailyForecastData) * 0.8)
x_train_dt, x_test_dt = features_downtime.iloc[:split_index], features_downtime.iloc[split_index:]
y_train_dt, y_test_dt = target_downtime.iloc[:split_index], target_downtime.iloc[split_index:]

NextDayDowntimeModel = GradientBoostingRegressor(n_estimators=100, learning_rate=0.05, max_depth=3, random_state=42)
NextDayDowntimeModel.fit(x_train_dt, y_train_dt)
pred_next_downtime = NextDayDowntimeModel.predict(x_test_dt)

print("\n--- Model 2A: Next-Day Downtime Forecast Evaluation ---")
print(f"MAE (Hours): {mean_absolute_error(y_test_dt, pred_next_downtime):.4f}")

DailyForecastData['predicted_next_downtime'] = NextDayDowntimeModel.predict(features_downtime)
units_feature_cols = ['predicted_next_downtime', 'production_volume_per_hour', 'monitored_time_dec', 'product_type_l']
features_units = DailyForecastData[units_feature_cols]
target_units = DailyForecastData['next_day_units']

x_train_units, x_test_units = features_units.iloc[:split_index], features_units.iloc[split_index:]
y_train_units, y_test_units = target_units.iloc[:split_index], target_units.iloc[split_index:]

NextDayUnitsModel = RandomForestRegressor(n_estimators=100, max_depth=4, random_state=42)
NextDayUnitsModel.fit(x_train_units, y_train_units)
pred_next_units = NextDayUnitsModel.predict(x_test_units)

print("\n--- Model 2B: Expected Next-Day Units Forecast Evaluation ---")
print(f"MAE (Units): {mean_absolute_error(y_test_units, pred_next_units):.2f}")

# Plot 5: Model 2 Next-Day Downtime & Expected Units Forecast
fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
test_dates = DailyForecastData['date'].iloc[split_index:]

axes[0].plot(test_dates, y_test_dt.values, marker='o', label='Actual Next-Day Downtime (h)', color='#2b5c8f')
axes[0].plot(test_dates, pred_next_downtime, marker='s', linestyle='--', label='Predicted Next-Day Downtime (h)', color='#d9534f')
axes[0].set_title('Next-Day Downtime Forecast vs. Actual', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Downtime (Hours)')
axes[0].legend()

axes[1].plot(test_dates, y_test_units.values, marker='o', label='Actual Next-Day Units Produced', color='#2a9d8f')
axes[1].plot(test_dates, pred_next_units, marker='s', linestyle='--', label='Expected Units (Based on Predicted Downtime)', color='#f4a261')
axes[1].set_title('Expected Next-Day Production Units Based on Forecasted Downtime', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Units / Batches Produced')
axes[1].legend()

plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('model2_nextday_forecast.png', dpi=300)
plt.show()
# 5. Model 3: Optimized Hourly Efficiency Model (Ridge + 5-Fold CV)
HourlyMLData = pd.merge(
    HourlyOperationBreakdown,
    ProcessedHourlyData[['date', 'hour_start', 'production_volume']],
    on=['date', 'hour_start'],
    how='inner'
)

hourly_feature_cols = ['hour_start', 'monitored_time_h', 'downtime_h', 'production_volume']
features_hourly = HourlyMLData[hourly_feature_cols]
target_hourly = HourlyMLData['efficiency']

HourlyRidgePipeline = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
kfold_validator = KFold(n_splits=5, shuffle=True, random_state=42)

r2_scores = cross_val_score(HourlyRidgePipeline, features_hourly, target_hourly, cv=kfold_validator, scoring='r2')
mae_scores = -cross_val_score(HourlyRidgePipeline, features_hourly, target_hourly, cv=kfold_validator, scoring='neg_mean_absolute_error')

print("\n--- Model 3: Optimized Hourly Efficiency Evaluation (n=265) ---")
print(f"Mean R2 Score: {r2_scores.mean():.4f} (Max R2: {r2_scores.max():.4f})")
print(f"Mean MAE: {mae_scores.mean():.4f}")

HourlyRidgePipeline.fit(features_hourly, target_hourly)
HourlyMLData['predicted_efficiency_ridge'] = HourlyRidgePipeline.predict(features_hourly)

plt.figure(figsize=(10, 5))
plt.scatter(HourlyMLData['efficiency'] * 100, HourlyMLData['predicted_efficiency_ridge'] * 100, alpha=0.6, color='#2b5c8f')
plt.plot([0, 100], [0, 100], color='#d9534f', linestyle='--', linewidth=1.8, label='Perfect Prediction Line')
plt.title('Hourly Efficiency: Actual vs. Ridge Regression Predicted (n=265)', fontsize=12, fontweight='bold')
plt.xlabel('Actual Hourly Efficiency (%)')
plt.ylabel('Predicted Hourly Efficiency (%)')
plt.legend()
plt.tight_layout()
plt.show()

DailyMLMasterData['predicted_efficiency'] = RandomForestEfficiencyModel.predict(features_efficiency)
DailyMLMasterData.to_csv('ML_Predictions_Output.csv', index=False)
HourlyMLData.to_csv('Hourly_ML_Predictions.csv', index=False)
