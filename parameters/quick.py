"""Pinned assumptions for the ordinary, single-annex estimate."""
from parameters.catalog import ROOT, read_pinned

REVISION = "rapida-01"
DIGEST = "b4608492fa871f8831a006d37177ad226f4ea4ddaa9fd73c8c9ba1a3027b7fd0"


def load_assumptions():
    return read_pinned(ROOT / "quick_assumptions.json", DIGEST)
