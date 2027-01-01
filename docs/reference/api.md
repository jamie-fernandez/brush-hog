---
hide:
  - navigation
---

# 📚 API Reference

All examples below assume the data from [`examples/invoices.json`](https://github.com/jamie-fernandez/treechain/blob/main/examples/invoices.json) is already loaded into a Python dictionary named `invoices` (with `from treechain import TQ, TreeChain` imported):

```python
import json
from pathlib import Path
from treechain import TQ, TreeChain

invoices = json.loads(Path("examples/invoices.json").read_text(encoding="utf-8"))
```

??? example "Sample data: `invoices` (`examples/invoices.json`)"

    ```json
    --8<-- "examples/invoices.json"
    ```

## `TreeChain`

::: treechain.TreeChain

## `TQ`

::: treechain.TQ

## Exceptions

::: treechain.exceptions
