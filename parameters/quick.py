"""Pinned assumptions for the ordinary, single-annex estimate."""
from parameters.catalog import CatalogError, ROOT, read_pinned

LEGACY_REVISION = "rapida-01"
LEGACY_DIGEST = "b4608492fa871f8831a006d37177ad226f4ea4ddaa9fd73c8c9ba1a3027b7fd0"


REVISION = "rapida-02"
DIGEST = "78b63e5132f3c89d2f49c02ca7b36f93b468b1e76e5233403723c0b7176574ca"
TABLE_REVISION = "sn-quick-2027-02"
TABLE_DIGEST = "aa271a64b714391e5cec896e2c63a44d2f0eb580fa4f9b6171eb711cb86b8ddc"


GROUP_REVISION = "rapida-03"
GROUP_DIGEST = "f92c8da557b42c029409c0c03477f6a59dab3d216d75f6b0bc3b98ac48715a69"


def load_assumptions(revision=GROUP_REVISION):
    if revision == GROUP_REVISION:
        return read_pinned(ROOT / "quick_assumptions_03.json", GROUP_DIGEST)
    if revision == LEGACY_REVISION:
        return read_pinned(ROOT / "quick_assumptions.json", LEGACY_DIGEST)
    return read_pinned(ROOT / "quick_assumptions_02.json", DIGEST)


def load_tables(period):
    tables = read_pinned(ROOT / "data" / (TABLE_REVISION + ".json"), TABLE_DIGEST)
    if not tables["start"] <= period.isoformat() <= tables["end"]:
        raise CatalogError("Sem vigência dos parâmetros rápidos para esta competência.")
    return tables
