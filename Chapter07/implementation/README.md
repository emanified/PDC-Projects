# Food Delivery in the Cloud

A cloud computing project for Chapter 7, based on the food delivery case study
in the lecture slides. A small ordering app runs in a Docker container and
handles each order with serverless-style functions.

The serverless platform is a **simulation** (`platform_sim.py`) that shows how
services like AWS Lambda behave. Nothing is deployed to a real cloud, so no
account is needed and nothing is charged.

## Chapter 7 concepts used

| Concept | Where it appears |
|---|---|
| Containers | `Dockerfile` packages the app and everything it needs |
| Infrastructure as code | `docker-compose.yml` sets port, storage, CPU and memory limits |
| Function as a Service | `place_order` and `notify_restaurant` in `functions.py` |
| Event-driven | the `order.created` event triggers `notify_restaurant` |
| Stateless functions | orders are kept in a database, never in the function |
| Cold and warm start | a new instance takes 0.4 s, a used one is ready at once |
| Automatic scaling | more instances in the lunch rush, none at night |
| Pay per use | cost from run time and memory, compared with a fixed server |
| Three tiers | `index.html`, `functions.py`, `database.py` |

## Which service model fits the case study?

| Model | For this app |
|---|---|
| IaaS | Full control, but the team would manage servers and scaling itself |
| PaaS | Less work, but usually some instances keep running at night |
| SaaS | Finished software: good for payment or SMS, not for the app itself |
| **FaaS** | **Best fit:** scales with the meal times, costs little at night and needs no server management |

## Run

With Docker Desktop running:

```powershell
docker compose up --build -d --wait
python load_test.py
docker compose down
```

Then open <http://localhost:8000> to place an order. Orders survive
`docker compose down` because they are in a volume; add `-v` to delete them.

Without Docker: `python app.py`, then `python load_test.py` in another terminal.

## Results

One run of the load test in the container:

| Phase | Orders | Typical time | Slowest |
|---|---|---|---|
| Quiet morning, 1 at once | 5 | 0.07 s | 0.48 s (cold start) |
| Lunch rush, 20 at once | 100 | 0.62 s | 0.82 s (scaling up) |

The platform grew to 10 instances (its limit) and returned to 0 afterwards. The
prices in the code are examples, only meant for comparing the two models.

## How it is verified

The load test checks that all 105 orders were saved, that the restaurant was
notified about each one, and that the platform scaled back to zero.
