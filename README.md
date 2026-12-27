# Smart City Management System

<p align="center"><strong>A Software Prototype for Urban Operations, Incidents and Spatial Monitoring</strong><br/><sub>Structured city data, incident workflows and a map-oriented operational view.</sub></p>

<p align="center"><img src="https://img.shields.io/badge/stack-Python-blue" alt="Python"/> <img src="https://img.shields.io/badge/status-software%20prototype-purple" alt="Status"/></p>

## Project question

**How can a city-operations interface turn fragmented incidents and sensor-like information into an inspectable operational picture?**

```
City / sensor data
       ↓
Incident records
       ↓
API + operational rules
       ↓
Spatial / dashboard view
       ↓
Human decision
```

## What is implemented

The repository contains the earlier Smart City implementation with application/API components, testing infrastructure, architecture documentation and demo-data tooling.

The design explores:

- incident CRUD and classification
- sensor-style data streams
- map-oriented visualization
- operational dashboards
- demo-data seeding
- REST/API testing
- a path toward predictive city operations

## Why it matters in this portfolio

This is an earlier systems project that connects to later work on:

**operational state → evidence → prediction → human action**

It is deliberately retained as historical engineering evidence rather than retroactively relabelled as a modern AI product.

## Demo / exploration

Use the repository's application setup and demo-data tooling to run the existing interface locally. The README and architecture files in the repository are the source of truth for its current implementation.

## Boundary

The system is a software prototype. It is not a deployed municipal digital twin and does not claim live city infrastructure integration.

Related: [Institutional Evidence Tracker](https://github.com/Hafiz-IIT/institutional-evidence-tracker) · [Traffic Incident Routing Lab](https://github.com/Hafiz-IIT/traffic-incident-routing-lab)


## External forecast versus simulated stream

CI captures a replayable Open-Meteo/CAMS hourly forecast payload, stores its raw-response SHA-256 and retrieval timestamp, and places it beside a deterministic synthetic sensor batch. The artifact labels each source separately. The synthetic AQI placeholder is not calibrated to US AQI, European AQI or PM2.5 and must not be compared numerically with the forecast.
