# Real-time network intrusion detection

Streaming pipeline that replays network traffic (CIC-IDS2017) through **Kafka** and classifies each connection as normal or attack with **Spark**.

ID2223 Scalable Machine Learning and Deep Learning, KTH · Lluc Fernández, Alexia Procopovici, Pol Puig

## Architecture

```mermaid
flowchart LR
    csv[CIC-IDS2017<br/>CSV files] -->|producer| kafka[(Kafka<br/>topic: network-flows<br/>8 partitions)]
    kafka --> workers[Spark workers<br/>1 to 8]
    master[Spark master] -. assigns resources .-> workers
    workers -->|model| alerts[alerts]
```

## Quick start

Requirements: Docker with Compose (Docker Desktop or OrbStack) and about 6 GB of free RAM.

```bash
git clone <repo-url>
cd ids-streaming
make up      # start kafka + spark (2 workers)
make test    # end-to-end check, should print "smoke test OK"
make down    # stop everything
```

The first `make up` builds the Spark image and takes a couple of minutes.

## Commands

| Command | What it does |
|---|---|
| `make up` | start Kafka + Spark with 2 workers |
| `make up WORKERS=4` | start with 4 workers |
| `make test` | end-to-end smoke test (Spark → Kafka → Spark) |
| `make submit APP=job.py` | run a Spark job from `app/` |
| `make ps` | show containers |
| `make logs` | follow logs (Ctrl+C to exit) |
| `make down` | stop everything |
| `make clean` | stop and remove volumes |

## Web UIs

| UI | URL |
|---|---|
| Spark master (workers, finished jobs) | http://localhost:8080 |
| Spark driver (running job, streaming metrics) | http://localhost:4040 |

## Project structure

```
ids-streaming/
├── docker-compose.yml    # kafka + spark services
├── .env                  # versions, topic, partitions, worker resources
├── Makefile              # shortcuts
├── docker/spark/         # spark image with the kafka connector
├── app/                  # spark jobs (mounted in the containers)
├── producer/             # replays the dataset into kafka
├── notebooks/            # data exploration and model development
└── data/                 # datasets (not committed)
```

## Configuration

Everything is set in `.env`:

| Variable | Default | Meaning |
|---|---|---|
| `KAFKA_TOPIC` | `network-flows` | topic with the traffic |
| `KAFKA_PARTITIONS` | `8` | max number of workers reading in parallel |
| `SPARK_WORKER_CORES` | `1` | cores per worker |
| `SPARK_WORKER_MEMORY` | `1g` | memory per worker |
| `KAFKA_HEAP_OPTS` | `-Xmx512m -Xms512m` | Kafka memory |

