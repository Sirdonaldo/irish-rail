# Irish Rail Reliability

Train passengers can't easily tell how often their train runs late, so they don't know how early to leave.

**Goal:** answer "How early should I leave to arrive on time 95% of the time?", starting with Dublin to Dundalk.

## How it works

```
EventBridge (every 5 minutes)
  -> AWS Lambda <-> Irish Rail API
  -> Amazon S3 (raw XML)
```

## Design choices
- **Serverless:** the job is short, so no server runs all day
- **Raw data kept:** it can be reprocessed if the logic changes
- **4-hour cutoff:** some destinations never report an arrival

## Status
- [x] Collector running on a schedule
- [ ] Bronze, Silver and Gold tables in Databricks
- [ ] Data quality checks
- [ ] Dashboard

See [LOG.md](LOG.md) for problems hit and fixed.