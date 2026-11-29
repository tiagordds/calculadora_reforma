import json

from django import forms
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from parameters import quick
from parameters.catalog import CatalogError
from parameters.services import PERIOD
from simulation.quick import simulate_quick
from tax.services import PAYROLL
from tax.traditional import history_window
from web.traditional_form import AmountField, MonthField, choice


class QuickForm(forms.Form):
    edition = forms.ChoiceField(choices=[(quick.REVISION, quick.REVISION)], initial=quick.REVISION,
                                widget=forms.HiddenInput, error_messages={"invalid_choice": "Reabra a edição atual da calculadora."})
    income = AmountField(label="Faturamento da empresa (R$)")
    unit = choice("Esse valor corresponde a", [("monthly", "Média mensal"), ("annual", "Total anual")], "monthly")
    regime = choice("Regime tributário atual", [
        ("traditional", "Simples Nacional tradicional"), ("hybrid", "Simples Híbrido · futuro"),
        ("presumed", "Lucro Presumido · futuro"), ("actual", "Lucro Real · futuro")], "traditional")
    annex = choice("Anexo do Simples", [
        ("unknown", "Não sei informar"), ("I", "Anexo I · comércio"), ("III", "Anexo III · serviços"),
        ("V", "Anexo V · serviços"), ("factor", "Não sei o anexo · meu serviço está sujeito ao Fator R"),
        ("software", "Não sei · desenvolvo software sob encomenda no meu estabelecimento"),
        ("resale", "Não sei · revendo mercadorias nacionais adquiridas de terceiros"),
        ("II", "Anexo II · indústria"), ("IV", "Anexo IV · serviços")], "unknown")
    period = MonthField(label="Competência da simulação", initial=PERIOD.strftime("%Y-%m"))
    accepted = forms.ChoiceField(required=False, choices=[("yes", "Aceito")])
    revenue = AmountField(label="Receita real da competência (R$)")
    wages = AmountField(label="Remunerações pagas, sem pró-labore (R$)")
    pro_labore = AmountField(label="Pró-labore pago (R$)")
    cpp = AmountField(label="CPP efetivamente recolhida (R$)")
    fgts = AmountField(label="FGTS efetivamente recolhido (R$)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.months = history_window(PERIOD)
        for month in self.months:
            self.fields["month_" + month] = AmountField(label=f"Receita de {month[5:]}/{month[:4]} (R$)")

    def clean(self):
        cleaned = super().clean()
        if set(self.data) - (set(self.fields) | {"csrfmiddlewaretoken"}) or any(
                len(values) != 1 for _, values in self.data.lists()):
            raise forms.ValidationError("Envie cada campo do formulário uma única vez.")
        return cleaned

    def scenario(self):
        data = self.cleaned_data.copy()
        data["history"] = {month: data.pop("month_" + month) for month in self.months}
        data["payroll"] = {key: data.pop(key) for key in PAYROLL}
        data["accepted"] = data["accepted"] == "yes"
        return data


@require_http_methods(["GET", "HEAD", "POST"])
def quick_view(request):
    form = QuickForm(request.POST if request.method == "POST" else None)
    memory = None
    status = 200
    if form.is_bound:
        if form.is_valid():
            memory = simulate_quick(form.scenario())
            if memory["state"] == "Parâmetros indisponíveis":
                status = 503
        else:
            status = 400
    try:
        assumptions = memory["assumptions"] if memory and "assumptions" in memory else quick.load_assumptions()
    except CatalogError as exc:
        return render(request, "web/quick.html", {"unavailable": str(exc)}, status=503)
    return render(request, "web/quick.html", dict(
        form=form, assumptions=assumptions, memory=memory,
        fields=[form[key] for key in ("income", "unit", "regime", "annex", "period")],
        months=[form["month_" + month] for month in form.months],
        payroll=[form[key] for key in PAYROLL],
        show_payroll=form["annex"].value() in ("factor", "software") or any(form[key].value() for key in PAYROLL),
        replay=json.dumps(memory, ensure_ascii=False, default=str, indent=2)), status=status)
