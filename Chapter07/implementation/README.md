# Food Delivery App

Chapter 7 project, based on the food delivery case study from the lectures. It
is a small ordering app that runs in a Docker container and handles orders with
serverless functions.

The serverless part is only a simulation of something like AWS Lambda. Nothing
is deployed to a real cloud.

```powershell
docker compose up --build -d --wait
python load_test.py
docker compose down
```

The app is at <http://localhost:8000>. It also works without Docker: run
`python app.py`, and `python load_test.py` in a second terminal.

## Files

- `app.py`, `index.html`: web server and page
- `functions.py`: `place_order`, and `notify_restaurant`, which runs after it
- `platform_sim.py`: starts, reuses and removes function instances
- `database.py`: orders in SQLite, because the functions don't remember anything
- `load_test.py`: a quiet morning, a lunch rush and a quiet night

## Load test

| | Orders | Typical | Slowest |
|---|---|---|---|
| Morning, 1 at a time | 5 | 0.07 s | 0.48 s |
| Lunch, 20 at a time | 100 | 0.62 s | 0.82 s |

The slow ones are cold starts. At lunch it grows to 10 instances, which is the
limit, and at night it goes back to 0. The test also compares the cost with a
server that is always on, using example prices.

## Why serverless for this app?

Orders come in at meal times and almost nothing happens at night, and the
startup has a small team.

- **IaaS:** the team would have to manage the servers and scaling
- **PaaS:** easier, but usually something keeps running at night
- **SaaS:** useful for payments or SMS, not for the app itself
- **FaaS:** scales by itself and costs little when nobody orders, so it fits best
