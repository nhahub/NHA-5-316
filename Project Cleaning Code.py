# -*- coding: utf-8 -*-
"""
FactoRics - Layer 1: Data OOP Cleanning
Author: Aisha Mohamed Kamel
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


ProcessedHourlyData = pd.read_excel(r'E:/My Data Analysis Portfolio/Grand Project/Production Raw Data.xlsx', sheet_name=0)
DailyOperationSummary = pd.read_excel(r'E:/My Data Analysis Portfolio/Grand Project/Production Raw Data.xlsx', sheet_name=1)
HourlyOperationBreakdown = pd.read_excel(r'E:/My Data Analysis Portfolio/Grand Project/Production Raw Data.xlsx', sheet_name=2)
DowntimeEventLog = pd.read_excel(r'E:/My Data Analysis Portfolio/Grand Project/Production Raw Data.xlsx', sheet_name=3)

#Exploring Data
ProcessedHourlyData.info()
DailyOperationSummary.info()
HourlyOperationBreakdown.info()
DowntimeEventLog.info()

ProcessedHourlyData.isnull().sum()
DailyOperationSummary.isnull().sum()
HourlyOperationBreakdown.isnull().sum()
DowntimeEventLog.isnull().sum()

ProcessedHourlyData = ProcessedHourlyData.drop_duplicates()
DailyOperationSummary = DailyOperationSummary.drop_duplicates()
HourlyOperationBreakdown = HourlyOperationBreakdown.drop_duplicates()
DowntimeEventLog = DowntimeEventLog.drop_duplicates()



#Columns Renaming
ProcessedHourlyData.rename(columns = {'production_gallons':'production_volume'},inplace = True)
DailyOperationSummary.rename(columns={'liters_produced':'units_produced',
                              'gallons_per_hour':'production_volume_per_hour'},inplace=True)
DailyOperationSummary.drop(columns = 'production_units', inplace = True)


#Date\Time Cleaning
class ProductionDataCleaner:
    def __init__(self, df):
        self.df = df.copy()

    def clean_date_column(self, date_col='date'):
        if date_col in self.df.columns:
            self.df[date_col] = pd.to_datetime(self.df[date_col], errors='coerce')
            if 'hour_start' in self.df.columns:
                missing_date = self.df[date_col].isnull()
                midnight_hour = (pd.to_numeric(self.df['hour_start'], errors='coerce').shift(1) == 23)
                self.df[date_col] = self.df[date_col].ffill()
                self.df.loc[missing_date & midnight_hour, date_col] += pd.Timedelta(days=1)
            else:
                self.df[date_col] = self.df[date_col].ffill()
            self.df[date_col] = self.df[date_col].bfill()
        return self

    def convert_time_to_decimal(self, time_cols):
        for col in time_cols:
            if col in self.df.columns:
                if self.df[col].astype(str).str.contains(':').any():
                    parts = self.df[col].astype(str).str.split(':')
                    hours = pd.to_numeric(parts.str[0], errors='coerce').fillna(0)
                    minutes = pd.to_numeric(parts.str[1], errors='coerce').fillna(0)
                    seconds = pd.to_numeric(parts.str[2], errors='coerce').fillna(0)
                    self.df[col] = hours + (minutes / 60.0) + (seconds / 3600.0)
                else:
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        return self

    def clean_numeric_columns(self, exclude_cols=['date', 'product_type_l', 'downtime_id']):
        for col in self.df.columns:
            if col not in exclude_cols:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        return self

    def get_data(self):
        return self.df
    
    

ProcessedHourlyData = (
    ProductionDataCleaner(ProcessedHourlyData)
    .clean_date_column('date')
    .clean_numeric_columns()
    .get_data()
)

HourlyOperationBreakdown = (
    ProductionDataCleaner(HourlyOperationBreakdown)
    .clean_date_column('date')
    .clean_numeric_columns()
    .get_data()
)

DailyOperationSummary = (
    ProductionDataCleaner(DailyOperationSummary)
    .clean_date_column('date')
    .convert_time_to_decimal(['production_start_time', 'production_end_time'])
    .clean_numeric_columns()
    .get_data()
)


DowntimeEventLog = (
    ProductionDataCleaner(DowntimeEventLog)
    .clean_date_column('date')
    .convert_time_to_decimal(['downtime_start_time', 'downtime_end_time', 'downtime_time'])
    .clean_numeric_columns()
    .get_data()
)


# Handling Outliers
ProcessedHourlyData.boxplot(column = 'production_volume')
plt.figure()
DailyOperationSummary.boxplot(column = ['efficiency','units_produced','production_volume_per_hour'])
plt.show()
DowntimeEventLog.boxplot(column = 'downtime_time')
plt.figure()
HourlyOperationBreakdown.boxplot(column = ['monitored_time_h','operation_time_h','downtime_h'])
plt.show()

for col in ['efficiency','units_produced', 'production_volume_per_hour']:
    Q1 = DailyOperationSummary[col].quantile(0.25)
    Q3 = DailyOperationSummary[col].quantile(0.75)
    IQR = Q3 - Q1
    DailyOperationSummary[col] = DailyOperationSummary[col].clip(
        lower=max(0, Q1 - 1.5 * IQR),
        upper=Q3 + 1.5 * IQR
    )

DowntimeEventLog['downtime_time'] = DowntimeEventLog['downtime_time'].clip(upper=3.0)

DowntimeEventLog['downtime_category'] = np.where(
    DowntimeEventLog['downtime_time'] <= 0.083,
    'Minor Stoppage',
    'Major Downtime'
)

DowntimeEventLog['minor_downtime_h'] = np.where(DowntimeEventLog['downtime_time'] <= 0.25, DowntimeEventLog['downtime_time'], 0)
DowntimeEventLog['major_downtime_h'] = np.where(DowntimeEventLog['downtime_time'] > 0.25, DowntimeEventLog['downtime_time'], 0)


fig, axes = plt.subplots(1, 2, figsize=(12, 5))
#Minor Stoppages
minor_data = DowntimeEventLog[DowntimeEventLog['downtime_category'] == 'Minor Stoppage']
sns.boxplot(y=minor_data['downtime_time'], ax=axes[0], color='#4C72B0', width=0.4)
axes[0].set_title('Minor Stoppages Distribution (<= 5 mins)', fontweight='bold')
axes[0].set_ylabel('Downtime (Hours)')
axes[0].grid(axis='y')
#Major Downtime
major_data = DowntimeEventLog[DowntimeEventLog['downtime_category'] == 'Major Downtime']
sns.boxplot(y=major_data['downtime_time'], ax=axes[1], color='#DD8452', width=0.4)
axes[1].set_title('Major Downtime Distribution (> 5 mins)', fontweight='bold')
axes[1].set_ylabel('Downtime (Hours)')
axes[1].grid(axis='y',)

plt.tight_layout()
plt.show()


ProcessedHourlyData.to_csv('Clean_ProcessedHourlyData.csv', index=False)
DailyOperationSummary.to_csv('Clean_DailyOperationSummary.csv', index=False)
HourlyOperationBreakdown.to_csv('Clean_HourlyOperationBreakdown.csv', index=False)
DowntimeEventLog.to_csv('Clean_DowntimeEventLog.csv', index=False)









