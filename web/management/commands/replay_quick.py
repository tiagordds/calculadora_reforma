import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.http import QueryDict

from parameters.catalog import unique_keys
from simulation.quick import simulate_quick
from web.quick import QuickForm


class Command(BaseCommand):
    help = "Confere integralmente uma memória da calculadora rápida."

    def add_arguments(self, parser):
        parser.add_argument("file", type=Path)

    def handle(self, file, **options):
        try:
            with file.open("rb") as stream:
                raw = stream.read(131073)
            if len(raw) > 131072:
                raise ValueError
            saved = json.loads(raw, object_pairs_hook=unique_keys)
            inputs = saved["inputs"].copy()
            inputs.update(inputs.pop("payroll"))
            inputs.update({"month_" + month: value for month, value in inputs.pop("history").items()})
            inputs["period"] = inputs["period"][:7]
            inputs["accepted"] = "yes" if inputs["accepted"] else ""
            post = QueryDict(mutable=True)
            for key, value in inputs.items():
                post[key] = value if value is not None else ""
            form = QuickForm(post)
            if not form.is_valid():
                raise ValueError
            actual = json.dumps(simulate_quick(form.scenario()), default=str, sort_keys=True)
            if actual != json.dumps(saved, sort_keys=True):
                raise CommandError("A memória divergiu. Confira entradas e revisões.")
        except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
            raise CommandError("Memória rápida inválida.") from exc
        self.stdout.write("Memória rápida reproduzida integralmente.")
