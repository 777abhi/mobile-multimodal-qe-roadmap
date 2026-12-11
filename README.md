# Autonomous Mobile & Multi-Modal Agent QE — 7-Day Reference Lab

Offline-first, zero-dependency Python 3.10+ reference codebase for the **Autonomous Mobile & Multi-Modal Agent QE** 7-day track on the QE Strategy Docs Portal.

## Quick Start

```bash
chmod +x run_all.sh
./run_all.sh
```

Or run individual daily suites via npm scripts:

| Day | Focus | Command |
|---|---|---|
| Day 1 | Vision-Grounded Mobile Element Grounding (IoU & Viewport Scaling) | `npm run test:day1` |
| Day 2 | Cross-Device Gesture, Biometric & App-Lifecycle Interrupts | `npm run test:day2` |
| Day 3 | Vision-Action Computer-Use Loops & Stuck-Loop Recovery | `npm run test:day3` |
| Day 4 | Thermal, Battery & Network Throttling Device Profiles | `npm run test:day4` |
| Day 5 | Semantic Visual Regression & Layout Perception | `npm run test:day5` |
| Day 6 | Offline-First Sync & LWW-CRDT Conflict Resolution | `npm run test:day6` |
| Day 7 | Parallel Device-Farm CI/CD Release Gates & Crash Symbolication | `npm run test:day7` |
