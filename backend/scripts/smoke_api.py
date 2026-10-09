#!/usr/bin/env python
import httpx

# Test health endpoint
r = httpx.get("http://localhost:8000/api/health")
print(f"Health Status: {r.status_code}")
print(f"Response: {r.json()}")

# Test designs endpoint
r = httpx.get("http://localhost:8000/api/v1/designs")
print(f"Designs Status: {r.status_code}")
print(f"Response: {r.json()}")
