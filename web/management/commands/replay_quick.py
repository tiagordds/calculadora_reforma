import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.http import QueryDict

from parameters import quick
from parameters.catalog import unique_keys
from simulation.quick import SOFTWARE_HASH, simulate_quick
from web.group_form import FIELDS
from web.quick import QuickForm


class Command(BaseCommand):
    help = "Confere integralmente uma memória da calculadora rápida."

    def add_arguments(self, parser):
        parser.add_argument("file", type=Path)

    def handle(self, file, **options):
        try:
            with file.open("rb") as stream:
                raw = stream.read(1048577)
            if len(raw) > 1048576:
                raise ValueError
            saved = json.loads(raw, object_pairs_hook=unique_keys)
            inputs = saved["inputs"].copy()
            if inputs["edition"] == "rapida-05":
                from simulation.presumed import simulate
                from web.presumed_form import PresumedForm
                post = QueryDict(mutable=True)
                inputs["period"] = inputs["period"][:7]
                for key, value in inputs.items():
                    post[key] = "" if value is None or value is False else str(value)
                form = PresumedForm(post)
                if not form.is_valid() or json.loads(json.dumps(simulate(form.cleaned_data), default=str)) != saved:
                    raise CommandError("A memória do Lucro Presumido divergiu.")
                self.stdout.write("Memória rápida reproduzida integralmente.")
                return
            if inputs["edition"] in (quick.GROUP_REVISION, quick.HYBRID_REVISION):
                groups = inputs.pop("groups")
                inputs["group_ids"] = ",".join(g["id"] for g in groups)
                for group in groups:
                    inputs.update({group["id"] + "_" + name: group[name] for name in FIELDS})
            inputs.update(inputs.pop("payroll"))
            inputs.update({"month_" + month: value for month, value in inputs.pop("history").items()})
            inputs["period"] = inputs["period"][:7]
            inputs["accepted"] = "yes" if inputs["accepted"] else ""
            post = QueryDict(mutable=True)
            for key, value in inputs.items():
                post[key] = value if value is not None else ""
            form = QuickForm(post)
            legacy = inputs.get("edition") == quick.LEGACY_REVISION
            if legacy:
                form.fields["edition"].choices = [(quick.LEGACY_REVISION, quick.LEGACY_REVISION)]
                for field in ("employer_profile", "employee_base", "individual_base", "local_status", "rat_percent"):
                    del form.fields[field]
                legacy_choices = {"unknown", "I", "II", "III", "IV", "V", "factor", "software", "resale"}
                form.fields["annex"].choices = [(k, v) for k, v in form.fields["annex"].choices if k in legacy_choices]
            if not form.is_valid():
                raise ValueError
            actual = json.dumps(simulate_quick(form.scenario()), default=str, sort_keys=True)
            if legacy:
                # Verify the archived producer separately from the current replay implementation.
                original = "ed92f33652142caacf4e2cbbe070fdf7c43dd0fe0581da0c7695effcbd13a238"
                if saved["software_sha256"] != original:
                    raise CommandError("Assinatura de software divergente da revisão c3c58fb.")
                saved["software_sha256"] = SOFTWARE_HASH
            previous = inputs["edition"] == quick.REVISION and saved["software_sha256"] == "26c524150eae188bd8392b581c23f6cbee860a5a03cf4a32a1ef3244fd9c9bc3"
            previous = previous or (inputs["edition"] == quick.GROUP_REVISION and saved["software_sha256"] ==
                                    "2c9698bd0ad4551e06763408bf40b2fbbfdbb568b3c262b2129aec4403bc3dfe")
            if previous:
                saved["software_sha256"] = SOFTWARE_HASH
            if inputs["edition"] == quick.HYBRID_REVISION and saved["software_sha256"] == "7fa1bc46c4c0e9f07d62acc2827648b1306f7d4c7e49f055da738168c3dd628a":
                saved["software_sha256"] = SOFTWARE_HASH
                previous = True
            if actual != json.dumps(saved, sort_keys=True):
                raise CommandError("A memória divergiu. Confira entradas e revisões.")
        except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
            raise CommandError("Memória rápida inválida.") from exc
        self.stdout.write("Memória histórica conferida com a implementação atual." if legacy or previous
                          else "Memória rápida reproduzida integralmente.")
