---
hide:
  - navigation
---

# 📚 API Reference

All examples below assume the data from [`examples/invoices.json`](https://github.com/jamie-fernandez/brush-hog/blob/main/examples/invoices.json) is already loaded into a Python dictionary named `invoices` (with `from brush_hog import BQ, BrushHog` imported):

```python
import json
from pathlib import Path
from brush_hog import BQ, BrushHog

invoices = json.loads(Path("examples/invoices.json").read_text(encoding="utf-8"))
```

??? example "Sample data: `invoices` (`examples/invoices.json`)"

    ```json
    --8<-- "examples/invoices.json"
    ```

## `BrushHog`

::: brush_hog.BrushHog

## `BQ`

::: brush_hog.BQ

## Exceptions

::: brush_hog.exceptions
