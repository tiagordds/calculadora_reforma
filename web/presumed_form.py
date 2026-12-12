from django import forms

from web.group_form import SLOTS
from web.traditional_form import AmountField, MonthField

ACTIVITIES = [("commerce", "Comércio · revenda ordinária"), ("industry", "Indústria · produção própria"),
              ("service", "Serviços comuns sujeitos à regra geral (exceto atividades especiais)")]
MONTHS = ("jan", "feb", "mar")
MONTH_LABELS = ("Janeiro", "Fevereiro", "Março")


def option(label, choices):
    return forms.ChoiceField(label=label, required=False, choices=choices)


class PresumedForm(forms.Form):
    edition = forms.ChoiceField(choices=[("rapida-05", "rapida-05")], initial="rapida-05", widget=forms.HiddenInput)
    regime = forms.ChoiceField(choices=[("presumed", "Lucro Presumido")], initial="presumed", widget=forms.HiddenInput)
    income = AmountField(label="Receita bruta tributável da empresa (R$)")
    unit = option("Valor informado", [("monthly", "Média mensal"), ("annual", "Total anual")])
    activity = option("Atividade econômica", [("", "Selecione"), *ACTIVITIES, ("mixed", "Atividades mistas"),
                      ("special", "Transporte, saúde, construção ou enquadramento a conferir")])
    period = MonthField(label="Competência", initial="2027-03")
    accepted = forms.BooleanField(required=False, label="Aceito as premissas acima")
    eligibility = option("Elegibilidade ao regime", [("hypothetical", "Hipotética"), ("declared", "Declarada"),
                          ("unknown", "Desconhecida"), ("incompatible", "Incompatível · simular condicionalmente")])
    prior_income = AmountField(label="Receita total de 2026 para elegibilidade (R$)")
    prior_months = forms.IntegerField(required=False, min_value=1, max_value=12, label="Meses de atividade em 2026 (padrão 12)")
    additions = AmountField(label="Receitas financeiras tributáveis e ganhos de capital já apurados do trimestre (R$)")
    additions_unknown = forms.BooleanField(required=False, label="Existem outras receitas tributáveis de valor desconhecido")
    cbs_rate = forms.DecimalField(required=False, label="CBS incidente hipotética (%) · padrão 10",
                                  min_value=0, max_value=100, decimal_places=4, localize=True)
    cbs_unknown = forms.BooleanField(required=False, label="Deixar a taxa incidente da CBS em aberto")
    purchases = AmountField(label="Aquisições de março para contexto dos créditos (R$)")
    payroll = AmountField(label="Contribuições patronais de março já apuradas (CPP, RAT/FAP e terceiros, R$)")
    ordinary_payroll = forms.BooleanField(required=False, label="Folha ordinária integral, um estabelecimento, sem substituições, CPRB ou adicionais especiais")
    employees = AmountField(label="Base de empregados e avulsos (R$)")
    individuals = AmountField(label="Base de contribuintes individuais, incluindo pró-labore (R$)")
    rat = option("RAT aplicável (%)", [("", "Em aberto"), ("1", "1%"), ("2", "2%"), ("3", "3%")])
    fap = forms.DecimalField(required=False, min_value=0.5, max_value=2, decimal_places=4, localize=True, label="FAP do estabelecimento")
    third_parties = AmountField(label="Contribuições a terceiros já apuradas (R$)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.main = [self[k] for k in ("income", "unit", "activity", "period")]
        self.rows = []
        for slot in ("single", *SLOTS):
            keys = []
            if slot != "single":
                keys = [("activity", option("Atividade", [("", "Grupo sem uso"), *ACTIVITIES])),
                        ("description", forms.CharField(required=False, max_length=80, label="Descrição")),
                        ("average", AmountField(label="Média mensal deste grupo (R$)"))]
            keys.extend((key, AmountField(label=label + " · receita real (R$)")) for key, label in zip(MONTHS, MONTH_LABELS))
            keys.extend((key, AmountField(label=label)) for key, label in [
                ("price", "Preço final de março para calcular a base regular, sem outras cobranças (R$)"),
                ("base", "Base regular de março já apurada (R$)"), ("exclusion", "Exclusões para IBS/CBS em março (R$)")])
            fields = []
            for key, field in keys:
                name = slot + "_" + key
                self.fields[name] = field
                fields.append(self[name])
            self.rows.append((slot, fields))
        self.accounts = []
        for tax in ("ibs", "cbs"):
            fields = []
            for key, label in [("credit", "Apropriação"), ("opening", "Saldo anterior"), ("adjustment", "Ajuste positivo"), ("reversal", "Estorno")]:
                name = tax + "_" + key
                self.fields[name] = AmountField(label=label + " de " + tax.upper() + " (R$)")
                fields.append(self[name])
            self.accounts.append((tax.upper(), fields))
        self.local = []
        for tax in ("icms", "iss", "ipi"):
            fields = []
            for key, label in [("net", "Valor líquido apurado"), ("base", "Base"), ("rate", "Alíquota (%)"), ("credit", "Créditos disponíveis")]:
                name = tax + "_" + key
                self.fields[name] = AmountField(label=label + " · " + tax.upper())
                fields.append(self[name])
            self.local.append((tax.upper(), fields))

    def clean(self):
        data = super().clean()
        if set(self.data) - (set(self.fields) | {"csrfmiddlewaretoken"}) or any(
                len(v) != 1 for _, v in self.data.lists()):
            raise forms.ValidationError("Confira os campos e envie cada valor uma vez.")
        if data.get("period") and data["period"].isoformat()[:7] != "2027-03":
            self.add_error("period", "A edição abrange março de 2027.")
        if not data.get("unit"):
            self.add_error("unit", "Selecione mensal ou anual.")
        for tax in ("icms", "iss", "ipi"):
            key = tax + "_rate"
            if (data.get(key) or 0) > 100:
                self.add_error(key, "Informe um percentual até 100.")
        return data
