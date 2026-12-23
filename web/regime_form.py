"""One bound form for the four March trajectories."""
from copy import deepcopy
from decimal import localcontext

from django import forms
from django.http import QueryDict

from parameters import quarter
from parameters.services import PERIOD
from simulation.regimes import EDITION
from tax.services import PAYROLL
from tax.money import cents
from tax.traditional import history_window
from web.actual_form import ActualForm
from web.company_form import option
from web.presumed_form import PresumedForm
from web.quick import QuickForm
from web.traditional_form import AmountField


class RegimeForm(ActualForm):
    comparison_edition = forms.ChoiceField(choices=[(EDITION, EDITION)], initial=EDITION, widget=forms.HiddenInput)
    traditional_rbt = AmountField(label="RBT12 tradicional para estimar a janela (R$)")
    hybrid_rbt = AmountField(label="RBT12 híbrida para estimar a janela (R$)")
    standing = option("Situação no Simples tradicional", [
        ("", "A confirmar"), ("declared", "Opção declarada"), ("absent", "Impedimento declarado")])
    hy_option = option("Opção empresarial por IBS e CBS regulares", [
        ("unknown", "A confirmar"), ("active", "Opção vigente declarada"),
        ("absent", "Ausente ou impedida"), ("future", "Possibilidade futura")])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop("regime")
        self.fields["edition"].initial = quarter.EDITION
        self.fields["mode"].initial = "margin"
        self.fields["unit"].initial = "monthly"
        self.fields["income"].required = self.fields["activity"].required = self.fields["accepted"].required = True
        self.fields["income"].label = "Faturamento da empresa (R$)"
        self.fields["cbs_rate"].label = "CBS incidente personalizada (%) · padrão da edição 10,4%"
        self.fields["eligibility"].label = "Elegibilidade ao Lucro Real"
        self.profit_rows = []
        for slot, fields in self.rows:
            if slot != "single":
                activity = self.fields[slot + "_activity"]
                activity.choices = [*activity.choices, ("special", "Especial ou a confirmar")]
            if slot != "single" and slot + "_annual" not in self.fields:
                name = slot + "_annual"
                self.fields[name] = AmountField(label="Ou total anual do grupo (R$)")
                fields.insert(3, self[name])
            # A single fiscal convention is used for the regular regimes.
            self.fields.pop(slot + "_price")
            fields = [f for f in fields if f.name != slot + "_price"]
            annex = slot + "_annex"
            self.fields[annex] = option("Anexo de serviços no Simples", [
                ("", "A confirmar"), ("factor", "Serviço sujeito ao Fator R"),
                ("III", "Anexo III"), ("IV", "Anexo IV"), ("V", "Anexo V")])
            name = slot + "_traditional"
            self.fields[name] = AmountField(label="Receita própria de março no tradicional, se conhecida (R$)")
            self.profit_rows.append((slot, [*fields, self[annex], self[name]]))
        self.lp_fields = []
        for name in ("eligibility", "prior_income", "prior_months", "additions", "additions_unknown"):
            key = "lp_" + name
            self.fields[key] = deepcopy(PresumedForm.base_fields[name])
            self.lp_fields.append(self[key])
        for name in ("local_status", "employer_profile"):
            self.fields[name] = deepcopy(QuickForm.base_fields[name])
        self.fs_fields = []
        for name in PAYROLL:
            key = "fs_" + name
            self.fields[key] = deepcopy(QuickForm.base_fields[name])
            self.fs_fields.append(self[key])
        self.histories = []
        for month in history_window(PERIOD):
            pair = []
            for regime, title in (("traditional", "Tradicional"), ("hybrid", "Híbrido")):
                key = regime + "_" + month
                self.fields[key] = AmountField(label=f"{title} · {month[5:]}/{month[:4]} (R$)")
                pair.append(self[key])
            self.histories.append(pair)

    def clean(self):
        data = super().clean()
        mixed = data.get("activity") == "mixed"
        averages = []
        with localcontext() as context:
            context.prec = 50
            monthly = data.get("income")
            if monthly is not None and data.get("unit") == "annual":
                monthly /= 12
            active_rows = self.profit_rows[1:] if mixed else self.profit_rows[:1]
            for slot, fields in active_rows:
                if mixed and not data.get(slot + "_activity"):
                    if any(data.get(f.name) not in (None, "") for f in fields):
                        self.add_error(slot + "_activity", "Identifique a atividade desta receita.")
                    continue
                avg = data.get(slot + "_average") if mixed else monthly
                annual = data.get(slot + "_annual")
                if annual is not None:
                    avg = annual / 12
                averages.append(avg)
                march = data.get(slot + "_mar")
                if march is None:
                    march = avg
                if march is None:
                    continue
                basis, exclusion = (data.get(slot + "_" + field) for field in ("base", "exclusion"))
                if exclusion is not None and exclusion > march:
                    self.add_error(slot + "_exclusion", "As exclusões superam a receita fiscal de março.")
                if basis is not None and (cents(basis) > cents(march) or
                        exclusion is not None and cents(basis) != cents(march - exclusion)):
                    self.add_error(slot + "_base", "Concilie a base com a receita e as exclusões de março.")
            if mixed and averages and None not in averages and monthly is not None and cents(sum(averages)) != cents(monthly):
                self.add_error("income", "Concilie o faturamento da empresa com as médias dos grupos.")
        return data

    def producer_inputs(self, form_class, regime):
        # Project only the native producer's contract, including nulls for
        # optional price fields. Keep tax-specific gains, balances and wages apart.
        native = form_class(self.data)
        inputs = {name: self.cleaned_data.get(name) for name in native.fields}
        inputs["regime"] = regime
        if regime == "presumed":
            for field in self.lp_fields:
                inputs[field.name.removeprefix("lp_")] = self.cleaned_data[field.name]
        return inputs

    def simple_inputs(self):
        post = QueryDict(mutable=True)
        post.update(dict(edition=quarter.EDITION, period=quarter.PERIOD, accepted="yes",
                         annex="mixed", regime="traditional", unit="monthly"))
        form = QuickForm(post)
        if not form.is_valid():
            raise ValueError("Contrato de entrada do Simples incompatível.")
        return form.scenario()
