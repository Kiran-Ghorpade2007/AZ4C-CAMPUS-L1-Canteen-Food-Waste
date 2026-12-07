# Research note: forecasting the canteen's demand

## 1. What I noticed in the data

I observed that weekdays are generally busier than weekends. Wednesday is the busiest weekday, with average sales of 149.25 items, while Sunday is the slowest, with average sales of only 34.25 items.

I also noticed that demand is increasing over the weeks. Weekly sales increased from 645 items in Week 1 to 982 items in Week 8. This shows that the canteen is becoming busier over time.

## 2. The methods I compared

I hid my last 7 days (from 2026-09-01 to 2026-09-07), forecast them using the previous weeks, and measured the error with `mae()`.

| Method | How it works, in one line | MAE on the hidden week |
| --- | --- | ---: |
| Simple guess: last week's same day | Uses sales from the same weekday in the previous week. | 5.42 |
| Method 1: All weekday average | Uses the average sales of all previous matching weekdays. | 5.06 |
| Method 2: Last four weekday average | Uses the average sales of the last four matching weekdays. | 4.71 |

## 3. What I chose and why

I chose the last four weekday average method because it gave the lowest MAE of 4.71 compared with the simple guess of 5.42.

It considers recent sales from the same weekday, so it can adjust to recent changes in demand. It is also easy to understand and explain to the canteen manager.

## 4. One number that shows it works

My chosen method reduced the forecasting error by approximately 13.1% compared with the simple guess on the hidden week.

This shows that using the average of the last four matching weekdays gives better results on my dataset.

## 5. What I would try next

With more time and data, I would include holidays, college exam weeks, special events and weather conditions. These factors can affect the number of students visiting the canteen and help improve forecasting accuracy.
