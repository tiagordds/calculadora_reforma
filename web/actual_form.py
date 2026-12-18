from django import forms

from parameters import quarter
from web.company_form import CompanyForm, option
from web.traditional_form import AmountField


class SignedAmountField(AmountField):
    def clean(self, value):
        raw = (value or "").strip()
        if raw.startswith("-"):
            magnitude = super().clean(raw[1:])
            if magnitude is None:
                raise forms.ValidationError("Informe um resultado em reais.")
            return -magnitude
        return super().clean(raw)


class ActualForm(CompanyForm):
    edition = forms.ChoiceField(choices=[(quarter.EDITION, quarter.EDITION)], widget=forms.HiddenInput)
    regime = forms.ChoiceField(choices=[("actual", "Lucro Real")], widget=forms.HiddenInput)
    eligibility = option("Situação do Lucro Real", [("", "A confirmar"), ("option", "Opção declarada"),
                         ("mandatory", "Obrigatoriedade declarada"), ("scenario", "Hipótese para planejamento")])
    mode = forms.ChoiceField(label="Como determinar o resultado trimestral?", choices=[
        ("margin", "Margens tributáveis hipotéticas"), ("accounting", "Resultado contábil informado"),
        ("build", "Formar o resultado com receitas e despesas")])
    margin = forms.DecimalField(required=False, label="Margem personalizada (%) · aceita zero ou valor negativo",
                                localize=True, decimal_places=4, max_digits=10)
    accounting = SignedAmountField(label="Resultado contábil trimestral antes de IRPJ e CSLL (R$)")
    no_adjustments = forms.BooleanField(required=False, label="Confirmo que não há adições nem exclusões nos dois tributos")
    expenses = {
        "sold": "Custo das mercadorias, produtos ou serviços vendidos",
        "operating": "Despesas operacionais", "financial": "Despesas financeiras",
        "other_expenses": "Outras despesas", "wages": "Folha ainda não incluída",
        "charges": "Encargos patronais ainda não incluídos",
        "tax_expense": "Tributos sobre consumo não recuperáveis ainda não deduzidos",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.build_fields = []
        for name, label in {"other_income": "Outras receitas", **self.expenses}.items():
            self.fields[name] = AmountField(label=label + " (R$)")
            self.build_fields.append(self[name])
        self.adjustments = []
        self.balances = []
        for tax, label in (("irpj", "Prejuízo fiscal de IRPJ"), ("csll", "Base negativa de CSLL")):
            for key, title in (("add", "Adições"), ("exclude", "Exclusões")):
                name = tax + "_" + key
                self.fields[name] = AmountField(label=f"{title} de {tax.upper()} (R$)")
                self.adjustments.append(self[name])
            name = tax + "_opening"
            self.fields[name] = AmountField(label=label + " disponível em 01/01 (R$)")
            self.balances.append(self[name])

    def clean(self):
        data = super().clean()
        if data.get("mode") != "margin" and data.get("no_adjustments") and any(
                data.get(field.name) for field in self.adjustments):
            self.add_error("no_adjustments", "Remova a confirmação ou revise os ajustes fiscais informados.")
        return data
