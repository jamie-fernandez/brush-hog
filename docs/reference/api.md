---
hide:
  - navigation
---

# 📚 API Reference

All examples below assume the data from [`examples/invoices.json`](https://github.com/jamie-fernandez/treebranch/blob/main/examples/invoices.json) is already loaded into a Python dictionary named `invoices` (with `from treebranch import TQ, TreeBranch` imported):

```python
import json
from pathlib import Path
from treebranch import TQ, TreeBranch

invoices = json.loads(Path("examples/invoices.json").read_text(encoding="utf-8"))
```

??? example "Sample data: `invoices` (`examples/invoices.json`)"

    ```json
    --8<-- "examples/invoices.json"
    ```

## `TreeBranch`

::: treebranch.TreeBranch

## `TQ`

::: treebranch.TQ

## Exceptions

::: treebranch.exceptions
