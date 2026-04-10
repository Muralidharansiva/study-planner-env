---
title: Study Planner Env
emoji: 📚
colorFrom: blue
colorTo: green
sdk: docker
app_file: inference.py
pinned: false
---

# AI Study Planner OpenEnv

This environment simulates a student study planning system where an AI agent allocates study time across subjects.

## Tasks

- Easy: Valid daily study plan  
- Medium: Optimize study coverage  
- Hard: Maximize exam readiness  

## Run

docker build -t study-env .  
docker run study-env