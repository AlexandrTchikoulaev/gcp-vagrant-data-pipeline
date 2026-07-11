# GCP Vagrant Data Pipeline

Infrastructure-as-code data pipeline that provisions an ephemeral Google Compute Engine VM via Vagrant, ingests a real-world retail dataset into Google Cloud Storage as Parquet using DuckDB, and runs a hybrid download-query-upload analysis stage before publishing results back to the bucket.

## Architecture

```
Vagrant (vagrant-google plugin)
  -> provisions a GCE VM (Ubuntu 24.04, e2-micro, preemptible)
  -> bootstrap.sh: installs Python, creates a venv, installs dependencies

src/1_ingest.py
  -> streams the H&M Fashion Recommendations dataset (Hugging Face) via DuckDB httpfs
  -> converts each CSV to Snappy-compressed Parquet
  -> uploads to GCS: gs://<bucket>/raw/

src/2_analysis.py
  -> downloads the raw Parquet files locally to the VM
  -> joins transactions + customers and aggregates spend by membership status with DuckDB SQL
  -> uploads the result to GCS: gs://<bucket>/gold/
```

The whole toolchain (Vagrant + the `vagrant-google` plugin) is containerised via the included `Dockerfile`, so the pipeline can be provisioned and run from any machine without a local Vagrant/Ruby install.

## Stack

Vagrant · Google Compute Engine · Google Cloud Storage · DuckDB · Python · Docker

## Requirements

A GCP service account key (`gcp-key.json`) and an SSH keypair (`gcp_key` / `gcp_key.pub`) are required locally to provision the VM — they are intentionally excluded from version control (see `.gitignore`) and are not included in this repository.

## Context

Developed for the "Ambientes de Desenvolvimento" course, University of Minho.
