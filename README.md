# Smart Irrigation on AWS

An irrigation system for Mahungu Farm, a vegetable operation. It waters when the soil is dry and stops when it is wet enough.

## Status
Stage 1: local sensor and pump simulator (no AWS account needed).

## Run it
    python simulator.py

Press Ctrl+C to stop.

## Roadmap
1. Local simulator
2. AWS IoT Core, Lambda and DynamoDB, deployed with AWS SAM
3. Safety limits (maximum pump run time)
4. Manual override and architecture diagram
