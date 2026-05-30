# Agent Run: Scale-up Dashboard Monitoring

This agent run monitors the real-time execution of the September 2020 Orange Sky First-Order NLP Dataset scale-up.

## Purpose
Track the number of classified records and compile human-readable milestone reports (every 5,000 records) to send back to the main agent.

## Execution
- Dashboard generator script launched in the background.
- Lightweight milestone monitor script launched in the background to log milestones to stdout and state files.
- Active cache progress monitored in real-time.
