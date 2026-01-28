
# Lyftr AI – Backend Assignment

## Run
make up

## Endpoints
POST /webhook  
GET /messages  
GET /stats  
GET /metrics  
GET /health/live  
GET /health/ready  

## Design Decisions
- FastAPI + SQLite
- Idempotent webhook via PK
- HMAC-SHA256 signature verification
- Pagination via limit/offset
- SQL aggregation for stats
- Prometheus metrics
- Structured JSON logs

## Setup Used
VS Code + ChatGPT
