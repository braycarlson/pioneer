## Pioneer

Pioneer is a tool to explore image processing techniques using a graphics editor. The objective was to explore the effects and relationships between image processing techniques from different packages (e.g., OpenCV, PIL and skimage), and determine settings that could be used for accurate image segmentation in my [undergraduate thesis](https://github.com/braycarlson/thesis).

It is capable of editing multiple images, previewing changes in real-time, zooming in and out of the canvas, hiding/showing filters, re-ordering the filters, and caching the images and parameters for faster previewing.

<p align="center">
    <img src="assets/pioneer.png" alt="A screenshot of the pioneer tool editing an image." width="100%"/>
</p>

## Prerequisites

* [uv](https://docs.astral.sh/uv/)

uv installs Python 3.15 and every dependency declared in `pyproject.toml`.

## Setup

```
uv sync
```

## Usage

```
uv run main.py
```
