"""Build a self-contained page from the same inputs as the CLI."""

import json
from pathlib import Path
from .cold import build, sql
from .bridge import Case, solve
from .ppc import sample, analyze, required_pairs

if __name__ == "__main__":
    root = Path(__file__).parent
    model = dict(
        cold=build(),
        availability=sql("availability"),
        holdout=sql("holdout"),
        stock={d: solve(Case(daily=d))[0] for d in [4, 5, 6]},
        ppc=analyze(*sample()),
        power=required_pairs(),
    )
    html = (
        (root / "template.html")
        .read_text(encoding="utf8")
        .replace("__MODEL__", json.dumps(model))
    )
    (root / "index.html").write_text(html, encoding="utf8")
    print(model["ppc"], "Power target in pairs:", model["power"])
