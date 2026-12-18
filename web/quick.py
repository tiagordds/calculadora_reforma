import json

from django import forms
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from parameters import quick, quarter
from parameters.catalog import CatalogError
from parameters.services import PERIOD
from simulation.quick import simulate_quick
from tax.services import PAYROLL
from tax.traditional import history_window
from web import group_form, hybrid_form
from web.company_form import CompanyForm
from web.presumed import company_view, start_company
from web.traditional_form import AmountField, MonthField, choice


class QuickForm(forms.Form):
    edition = forms.ChoiceField(choices=[(v, v) for v in (quick.REVISION, quick.GROUP_REVISION, quick.HYBRID_REVISION, quarter.EDITION)], initial=quarter.EDITION,
                                widget=forms.HiddenInput, error_messages={"invalid_choice": "Reabra a edição atual da calculadora."})
    income = AmountField(label="Faturamento da empresa (R$)")
    unit = choice("Esse valor corresponde a", [("monthly", "Média mensal"), ("annual", "Total anual")], "monthly")
    regime = choice("Regime tributário atual", [
        ("traditional", "Simples Nacional tradicional"), ("hybrid", "Simples Híbrido · IBS e CBS regulares"),
        ("presumed", "Lucro Presumido"), ("actual", "Lucro Real trimestral")], "traditional")
    annex = choice("Anexo do Simples", [
        ("unknown", "Não sei informar"), ("I", "Anexo I · comércio"), ("III", "Anexo III · serviços"),
        ("II", "Anexo II · indústria"), ("IV", "Anexo IV · serviços"), ("V", "Anexo V · serviços"), ("factor", "Não sei o anexo · meu serviço está sujeito ao Fator R"),
        ("software", "Não sei · desenvolvo software sob encomenda no meu estabelecimento"),
        ("resale", "Não sei · revendo mercadorias nacionais adquiridas de terceiros"),
        ("industry", "Fabrico e vendo produtos próprios no mercado interno"),
        ("legal", "Presto exclusivamente serviços de advocacia"),
        ("service", "Presto serviços e preciso identificar o tipo de serviço"),
        ("mixed", "Tenho atividades com receitas de tipos diferentes")], "unknown")
    period = MonthField(label="Competência da simulação", initial=PERIOD.strftime("%Y-%m"))
    accepted = forms.ChoiceField(required=False, choices=[("yes", "Aceito")])
    revenue = AmountField(label="Receita real da competência (R$)")
    wages = AmountField(label="Remunerações pagas, sem pró-labore (R$)")
    pro_labore = AmountField(label="Pró-labore pago (R$)")
    cpp = AmountField(label="CPP efetivamente recolhida (R$)")
    fgts = AmountField(label="FGTS efetivamente recolhido (R$)")

    local_status = forms.ChoiceField(required=False, label="Situação de ICMS ou ISS e IBS em março",
        choices=[("", "Uso a hipótese aceita de recolhimento integral no DAS"),
                 ("outside", "Há impedimento vigente de recolhimento no DAS"),
                 ("unknown", "Preciso conferir os efeitos do sublimite")])
    employer_profile = forms.ChoiceField(required=False, label="Tratamento previdenciário em março",
        choices=[("", "Ainda não confirmado ou há tratamento especial"),
                 ("ordinary", "Somente Anexo IV, contribuição integral sobre folha, sem CPRB, adicionais ou substituição")])
    rat_percent = forms.ChoiceField(required=False, label="RAT do estabelecimento em março",
        choices=[("", "Desconhecido, fator diferente de 1 ou mais de um estabelecimento"),
                 ("1", "1% · um estabelecimento e fator de ajuste igual a 1"),
                 ("2", "2% · um estabelecimento e fator de ajuste igual a 1"),
                 ("3", "3% · um estabelecimento e fator de ajuste igual a 1")])
    employee_base = AmountField(label="Base de março de empregados e avulsos (R$)")
    individual_base = AmountField(label="Base de março de contribuintes individuais, incluindo pró-labore (R$)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.group_rows = []
        self.current = not self.is_bound or self.data.get("edition") in (quick.HYBRID_REVISION, quarter.EDITION)
        self.updated = not self.is_bound or self.data.get("edition") == quarter.EDITION
        self.with_groups = self.current or self.data.get("edition") == quick.GROUP_REVISION
        if self.with_groups:
            group_form.add_fields(self)
        self.months = history_window(PERIOD)
        for month in self.months:
            self.fields["month_" + month] = AmountField(label=f"Receita de {month[5:]}/{month[:4]} (R$)")

        if self.current:
            hybrid_form.attach(self)
            self.fields["activity"] = CompanyForm.base_fields["activity"]
            if self.updated:
                self.fields["hy_cbs_mode"].choices = [("assumed", "Taxa ordinária ou hipótese personalizada"),
                                                      ("unknown", "Deixar CBS em aberto")]
                self.fields["actual_accept"] = forms.BooleanField(required=False)
            self.fields["lp_accept"] = forms.BooleanField(required=False)

    def clean(self):
        cleaned = super().clean()
        if set(self.data) - (set(self.fields) | {"csrfmiddlewaretoken"}) or any(
                len(values) != 1 for _, values in self.data.lists()):
            raise forms.ValidationError("Envie cada campo do formulário uma única vez.")
        if self.updated and self.data.get("actual_accept") not in (None, "", "on", "yes"):
            self.add_error("actual_accept", "Confirme as premissas do Lucro Real.")
        if self.with_groups:
            if self.data.get("group_ids", "") != ",".join(self.group_ids):
                raise forms.ValidationError("Lista de grupos inválida, duplicada ou acima do limite de 12.")
            if cleaned.get("edit") == "add" and len(self.group_ids) >= group_form.LIMIT:
                raise forms.ValidationError("A estimativa admite até 12 grupos.")
        return cleaned

    def scenario(self):
        data = self.cleaned_data.copy()
        data.pop("activity", None)
        data.pop("lp_accept", None)
        data.pop("actual_accept", None)
        if self.with_groups:
            data["groups"] = group_form.unpack(data, self.group_ids)
        data["history"] = {month: data.pop("month_" + month) for month in self.months}
        data["payroll"] = {key: data.pop(key) for key in PAYROLL}
        data["accepted"] = data["accepted"] == "yes"
        return data


@require_http_methods(["GET", "HEAD", "POST"])
def quick_view(request):
    post = request.POST if request.method == "POST" else None
    if post is not None and (post.get("edition") == "rapida-05" or (
            post.get("edition") == quarter.EDITION and post.get("regime") in ("actual", "presumed") and "annex" not in post)):
        if post.get("switch") in ("traditional", "hybrid") and all(len(v) == 1 for _, v in post.lists()):
            shared = {k: post.get(k, "") for k in ("income", "unit", "period", "activity")}
            post = post.copy()
            target = post["switch"]
            post.clear()
            post.update(dict(shared, regime=target, edition=quarter.EDITION, annex="unknown"))
        else:
            return company_view(request, post)
    form = QuickForm(post)
    memory = None
    status = 200
    if form.is_bound:
        if form.is_valid():
            if (form.current and form.cleaned_data["regime"] == "presumed"
                    or form.updated and form.cleaned_data["regime"] == "actual"):
                return start_company(request, form.cleaned_data)
            edited = group_form.edit_rows(form) if form.with_groups else None
            if edited is not None:
                removed = form.cleaned_data["edit"]
                if removed in form.group_ids:
                    for prefix in ("hy_value_", "hy_exclusion_", "hy_base_"):
                        edited.pop(prefix + removed, None)
                form = QuickForm(edited)
                form.is_valid()
            memory = simulate_quick(form.scenario())
            if memory["state"] == "Parâmetros indisponíveis":
                status = 503
        else:
            status = 400
    try:
        assumptions = memory["assumptions"] if memory and "assumptions" in memory else quick.load_assumptions()
    except CatalogError as exc:
        return render(request, "web/quick.html", {"unavailable": str(exc)}, status=503)
    if form.updated:
        assumptions = dict(assumptions, hybrid=quarter.HYBRID_SCOPE)
    return render(request, "web/quick.html", dict(
        form=form, assumptions=assumptions, memory=memory,
        fields=[form[key] for key in ("income", "unit", "regime", "annex", "period")],
        months=[form["month_" + month] for month in form.months],
        payroll=[form[key] for key in PAYROLL],
        show_payroll=form["annex"].value() in ("factor", "software", "mixed") or any(form[key].value() for key in PAYROLL),
        show_employer=form["annex"].value() in ("IV", "legal") or (memory and memory.get("external") and all(g["annex"] == "IV" for g in memory["inputs"]["groups"])) or any(
            form[key].value() for key in ("employer_profile", "employee_base", "individual_base", "rat_percent")),
        replay=json.dumps(memory, ensure_ascii=False, default=str, indent=2)), status=status)
