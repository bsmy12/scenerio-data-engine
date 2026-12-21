# Scenerio Data Engine 

A pipeline that turns logged autonomous-driving data into searchable, 
curated datasets for training vision-language and perception models. 

> **Status: early development.** The ingest stage works. Labeling, search 
> and curation are planned (see the roadmap). 

## Motivation 

High-quality, well-labeled data is the biggest lever for modern driving models. This project is a personal, end-to-end exploration of that data layer: ingest raw logs, auto-label them with vision-language models, search and mine hard scenerios, and measure whether curated data improves a downstream model. 

## What works today
- **Ingest:** reads nuScenes and writes a flat, scham-enforced Parquet table with one row per smaple (scene, timestamp, front-camera image path, epo postiion, annotation count). 
- **Schema contract:** the table structurre is defined once in `schemas.py` with PyArrow. 
- **Tests:** unit tests use a fake nuScenes object, so CI needs no dataset or GPU. 
- **CI:** Github Actions runs Ruff (lint and format), mupy (strict) and pytest with coverage on every push and PR. 

## Roadmap 
- [x] nuScenes to Parquet ingest 
- [ ] CLI (`sde ingest`)
- [ ] Open-vocabulary detection on keyframes (Grounfing DINO)
- [ ] VLM scene captioning with structured JSON output
- [ ] Embeddings and semantic scene search (LanceDB)
- [ ] Long-tail mining 
- [ ] Curated-vs.-random training experiment with measured results 
- [ ] Dataset inspection in FiftOne or Foxglove 

## Getting Started

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/)

```bash 
git clone https://github.com/bsmy12/scenerio-data-engine.git
cd scenerio-data-engine
uv sync 
uv run pytest 
```

### Data 

This project uses the [nuScenes](https://github.com/nutonomy/nuscenes-devkit) dataset, which is not included. Register at nuscenes.org, download the **mini** split (v1.0-mini), and unpack it to `data/nuscenes/`. Check nuScenes' terms of use before using it.

## Development 
```bash 
uv run ruff check .     # lint 
uv run ruff format .    # format 
uv run mypy  src        # type check 
uv run pytest --cov     # tests with coverage
```

## Limitations 
- Only the front camera and ego positions are ingested so far. 
- Developed and tested on the nuScenes mini split only 

## License and acknowledgements 
Data: nuScenes is © Motional, used under its own terms.