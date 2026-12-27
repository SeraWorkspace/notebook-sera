# notebook-sera

Jupyter notebooks for [SeraPlot](https://github.com/SeraWorkspace/Sera-workspace), the Rust charting library for Python, JavaScript, C#, Java and C++: one runnable notebook per chart method (129 of them), plus canvas compositions, chart variants and configuration recipes. Every notebook opens in Colab.

[![PyPI](https://seraworkspace.github.io/badges/pypi.svg)](https://pypi.org/project/seraplot/) [![Docs](https://seraworkspace.github.io/badges/methods.svg)](https://seraworkspace.github.io/Sera-workspace/getting-started/chart-methods.html) [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SeraWorkspace/notebook-sera/blob/main/methods/notebook_annotate_max.ipynb) [![License: MIT](https://seraworkspace.github.io/badges/license.svg)](LICENSE)

<p align="center">
  <img src="https://raw.githubusercontent.com/SeraWorkspace/.github/main/profile/assets/code-and-render.png" alt="Ten lines of Python on the left, the interactive 3D bar chart they produce on the right" width="820">
</p>

```python
import seraplot as sp

months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
chart = sp.line("Monthly revenue", x_labels=months, series=[[42, 55, 49, 63, 71, 84]],
                series_names=["Revenue"], variant="multi")
chart = chart.annotate_max().avg_line()
chart.save("revenue.html")
```

Each `methods/notebook_<method>.ipynb` shows one chart method like `annotate_max` or `avg_line` on real charts, with the output saved in the notebook. Browse them all from the [chart methods page](https://seraworkspace.github.io/Sera-workspace/getting-started/chart-methods.html), see [every chart type](https://seraworkspace.github.io/Sera-workspace/showcase.html), or ask in [Discussions](https://github.com/SeraWorkspace/Sera-workspace/discussions).

The `methods/notebook_<method>.ipynb` notebooks are loaded by the [SeraPlot documentation](https://seraworkspace.github.io/Sera-workspace/introduction.html): each chart method page offers a "Notebook" button that renders the matching notebook and links to it on GitHub and Colab. Keep that naming pattern when adding a method notebook so the docs pick it up.

| Folder | Content |
| --- | --- |
| `methods/` | One notebook per chart method, used by the docs site |
| `canva/` | Canvas compositions |
| `variants/` | Chart variants and mixed trace styles |
| `config/` | Saving and loading chart configurations |

## Running

```
pip install seraplot jupyter
jupyter notebook
```

## Static previews

Chart outputs are interactive HTML: many chart methods draw their effect with a script once the chart is on screen.
GitHub's notebook viewer runs no script and removes the chart frame, so each chart output also carries a picture of
the finished chart, taken in a headless browser after the methods have drawn and stored as a small WebP image. Jupyter,
Colab and the documentation site hide that picture and show the interactive chart; GitHub shows the picture.

After running a notebook, add or refresh its pictures:

```
pip install nbformat playwright pillow
playwright install chromium
python tools/bake_static.py methods/notebook_annotate_gap.ipynb
```

Without arguments the script refreshes every notebook of the repository.

## License

MIT, see [LICENSE](LICENSE).
