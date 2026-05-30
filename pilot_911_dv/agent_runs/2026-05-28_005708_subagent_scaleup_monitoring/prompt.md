# User Prompt

Launch the dashboard monitor and report progress.

## Instructions
1. Run the real-time dashboard generator script in the background to update the markdown dashboard file (`reports/scaleup_dashboard.md`) every 10 seconds:
   ```powershell
   C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/generate_scaleup_dashboard.py --loop --interval 10
   ```
2. Monitor the dashboard file:
   `pilot_911_dv/experiments/sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset/reports/scaleup_dashboard.md`
3. Periodically read the file (or write a lightweight checker script) to track the number of classified records.
4. Every time a milestone of 5,000 records is reached (e.g. 5k, 10k, 15k, 20k, 25k, 30k, 35k, 40k, and 43,222 final), analyze the metrics and send a friendly, human-readable status report message to the parent agent. 
5. The report should contain:
   - Progress bar and completion percentage.
   - API fallback/error rates (verifying they remain below 2%).
   - Key operational class distribution and secondary DV label distribution.
   - Friendly commentary highlighting interesting observations (e.g. the presence rate of positive or uncertain DV labels, or high-value classes representation).
