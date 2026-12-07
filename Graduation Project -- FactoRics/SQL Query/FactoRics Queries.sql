-- 1. استعلام تحليل التوقفات الصغيرة والجوهرية يومياً
SELECT 
    CAST(date AS DATE) AS operation_date,
    COUNT(downtime_id) AS total_stoppages_count,
    SUM(CASE WHEN downtime_category = 'Minor Stoppage' THEN 1 ELSE 0 END) AS minor_count,
    SUM(CASE WHEN downtime_category = 'Major Downtime' THEN 1 ELSE 0 END) AS major_count,
    ROUND(SUM(minor_downtime_h), 3) AS total_minor_hours,
    ROUND(SUM(major_downtime_h), 3) AS total_major_hours,
    ROUND(SUM(downtime_time), 3) AS total_downtime_hours
FROM Clean_DowntimeEventLog
GROUP BY CAST(date AS DATE)
ORDER BY operation_date;


-- 2. استعلام تحديد مستويات الكفاءة الخطرة (الأيام التي قلت فيها الكفاءة عن 75%)
SELECT 
    CAST(date AS DATE) AS operation_date,
    product_type_l,
    units_produced,
    ROUND(efficiency * 100, 2) AS efficiency_percentage,
    ROUND(pause_time_dec, 2) AS total_pause_hours
FROM Clean_DailyOperationSummary
WHERE efficiency < 0.75
ORDER BY efficiency ASC;


-- 3. استعلام تتبع متوسط الإنتاج والكفاءة عبر ساعات اليوم
SELECT 
    h.hour_start,
    h.hour_end,
    ROUND(AVG(p.production_volume), 2) AS avg_production_volume,
    ROUND(AVG(h.downtime_h), 3) AS avg_downtime_hours,
    ROUND(AVG(h.efficiency) * 100, 2) AS avg_efficiency_pct
FROM Clean_HourlyOperationBreakdown h
JOIN Clean_ProcessedHourlyData p 
    ON CAST(h.date AS DATE) = CAST(p.date AS DATE) 
    AND h.hour_start = p.hour_start
GROUP BY h.hour_start, h.hour_end
ORDER BY h.hour_start;


DROP VIEW IF EXISTS vw_Daily_ML_Dataset
GO

CREATE VIEW vw_Daily_ML_Dataset AS
SELECT
    d.date,
    d.product_type_l,
    d.units_produced,
    d.production_start_time,
    d.production_end_time,
    d.efficiency,
    d.production_volume_per_hour,
    d.monitored_time_dec,
    d.operation_time_dec,
    d.pause_time_dec,
    ISNULL(dt.minor_count, 0) AS minor_stoppages_count,
    ISNULL(dt.major_count, 0) AS major_downtime_count,
    ISNULL(dt.total_minor_hours, 0) AS total_minor_hours,
    ISNULL(dt.total_major_hours, 0) AS total_major_hours,
    ISNULL(dt.total_downtime_hours, 0) AS logged_downtime_hours
FROM Clean_DailyOperationSummary d
LEFT JOIN (
    SELECT 
        CAST(date AS DATE) AS dt_date,
        SUM(CASE WHEN downtime_category = 'Minor Stoppage' THEN 1 ELSE 0 END) AS minor_count,
        SUM(CASE WHEN downtime_category = 'Major Downtime' THEN 1 ELSE 0 END) AS major_count,
        SUM(minor_downtime_h) AS total_minor_hours,
        SUM(major_downtime_h) AS total_major_hours,
        SUM(downtime_time) AS total_downtime_hours
    FROM Clean_DowntimeEventLog
    GROUP BY CAST(date AS DATE)
) dt ON CAST(d.date AS DATE) = dt.dt_date;
GO

-- استعراض الجدول الموحد النهائي لتصديره إلى بايثون
SELECT * FROM vw_Daily_ML_Dataset ORDER BY date;
