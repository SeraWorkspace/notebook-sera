# notebook-sera

Jupyter notebooks for [SeraPlot](https://github.com/SeraWorkspace/Sera-workspace).

The `methods/notebook_<method>.ipynb` notebooks are loaded by the [SeraPlot documentation](https://seraworkspace.github.io/Sera-workspace/introduction.html): each chart method page offers a "Notebook" button that renders the matching notebook and links to it on GitHub and Colab. Keep that naming pattern when adding a method notebook so the docs pick it up.

| Folder | Content |
| --- | --- |
| `methods/` | One notebook per chart method, used by the docs site |
| `canva/` | Canvas compositions and variant galleries |
| `config/` | Saving and loading chart configurations |

## Running

```
pip install seraplot jupyter
jupyter notebook
```

## License

MIT, see [LICENSE](LICENSE).
