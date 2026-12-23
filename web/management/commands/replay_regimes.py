import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.http import QueryDict

from parameters.catalog import unique_keys
from simulation.regimes import EDITION
from web.regime_form import RegimeForm
from web.regimes import compare


class Command(BaseCommand):
    help = "Reproduz a memória da comparação dos quatro enquadramentos."

    def add_arguments(self, parser):
        parser.add_argument("file", type=Path)

    def handle(self, file, **options):
        try:
            with file.open("rb") as stream:
                raw = stream.read(4 * 1024 * 1024 + 1)
            if len(raw) > 4 * 1024 * 1024:
                raise ValueError
            saved = json.loads(raw, object_pairs_hook=unique_keys)
            if saved["edition"] != EDITION:
                raise ValueError
            post = QueryDict(mutable=True)
            for key, value in saved["inputs"].items():
                post[key] = "" if value is False or value is None else str(value)
            post["period"] = post["period"][:7]
            form = RegimeForm(post)
            if not form.is_valid():
                raise ValueError
            result = compare(form)
            if json.dumps(result, sort_keys=True, default=str) != json.dumps(saved, sort_keys=True):
                raise CommandError("A memória do comparador divergiu.")
        except (KeyError, ValueError, TypeError, AttributeError, OSError) as exc:
            raise CommandError("Memória do comparador inválida.") from exc
        self.stdout.write("Memória do comparador reproduzida integralmente.")
