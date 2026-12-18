from django import forms

from web.company_form import CompanyForm, option
from web.traditional_form import AmountField


class PresumedForm(CompanyForm):
    edition = forms.ChoiceField(choices=[("rapida-05", "rapida-05")], initial="rapida-05", widget=forms.HiddenInput)
    regime = forms.ChoiceField(choices=[("presumed", "Lucro Presumido")], initial="presumed", widget=forms.HiddenInput)
    eligibility = option("Elegibilidade ao regime", [("hypothetical", "Hipotética"), ("declared", "Declarada"),
                          ("unknown", "Desconhecida"), ("incompatible", "Incompatível · simular condicionalmente")])
    prior_income = AmountField(label="Receita total de 2026 para elegibilidade (R$)")
    prior_months = forms.IntegerField(required=False, min_value=1, max_value=12, label="Meses de atividade em 2026 (padrão 12)")
    additions = AmountField(label="Receitas financeiras tributáveis e ganhos de capital já apurados do trimestre (R$)")
    additions_unknown = forms.BooleanField(required=False, label="Existem outras receitas tributáveis de valor desconhecido")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.data.get("edition") == "rapida-06":
            self.fields["edition"].choices = [("rapida-06", "rapida-06")]
