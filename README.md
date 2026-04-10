# MarkdownReport

written by Dirk Colbry  

A lightweight utility for building Markdown-based reports directly from
Python or Jupyter notebooks.

`MarkdownReport` makes it easy to incrementally write text, figures, and
tables to a report while you work, and optionally export the result to
Markdown, HTML, or PDF.

Designed ideally for **interactive, notebook-first workflows**.

## Installation

This project includes an `environment.yml` file.

To create a local conda environment in the `./envs` directory:

```bash
conda env create --prefix=./envs --file=environment.yml
```

Activate the enviornment:

```bash
conda activate ./envs
```

## Basic Usage

```python
from MarkdownReport import report
import pandas as pd
import matplotlib.pyplot as plt

r = report()

r.write("# Example Report")

df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
r.write(df)

plt.plot([1, 2, 3], [4, 5, 6])
r.write()

r.md_out()
r.html_out()
r.pdf_out()
```

## Example Notebook

See [ExampleReport.ipynb](ExampleReport.ipynb) for a more interactive example. 