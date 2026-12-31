# Project log

## 2026-12-25
- **Did:** First Irish Rail API call, pushed to GitHub
- **Problem:** `ModuleNotFoundError: requests`
- **Fix:** Created a virtual environment and installed it
- **Learned:** `git commit` saves a snapshot on my laptop; `git push` uploads my commits to GitHub

## 2026-12-28
- **Did:** Fetched one train's movements; A122 reached Dundalk 1m18s late
- **Learned:** Actual times appear after the train passes; expected times are only predictions

## 2026-12-31
- **Did:** Loop now uses the live station list
- **Problem:** Trains drop off the list after passing Dundalk
- **Learned:** Save train codes and fetch their journeys later

## 2026-12-31 (AWS)
- Collector runs in AWS Lambda and saves raw XML to S3
- Gave the function least-privilege access to one bucket
- Fixed AccessDenied: policy was on the old function's role
- Stops fetching a train once it arrives or after 4 hours
- Scheduled the collector with EventBridge: rate(5 minutes)