"""Optional refinements for the regular IBS/CBS trajectory."""
from django import forms
from web.traditional_form import AmountField


def options(label, choices):
    return forms.ChoiceField(label=label, choices=choices, required=False)


def percent(label):
    return forms.DecimalField(label=label, min_value=0, max_value=100, max_digits=7,
                              decimal_places=4, required=False, localize=True)


def attach(form):
    fields = {
        "meaning": options("No híbrido, o faturamento representa", [
            ("fiscal", "Receita fiscal sem IBS e CBS"), ("price", "Preço final pago pelos clientes")]),
        "hy_month": AmountField(label="Valor de março no híbrido, na convenção escolhida (R$)"),
        "hy_average": AmountField(label="Média mensal fiscal própria do histórico híbrido (R$)"),
        "hy_cbs_mode": options("Taxa da CBS no cenário", [("assumed","Usar hipótese aceita"), ("unknown","Deixar CBS em aberto")]),
        "hy_iss": forms.DecimalField(label="Serviço homogêneo · ISS excluível hipotético sobre a receita fiscal (%)",
                                     min_value=0, max_value=5, max_digits=8, decimal_places=6, required=False, localize=True),
        "hy_cbs": percent("CBS hipotética incidente, já ajustada à transição (%)"),
        "hy_base_mode": options("Exclusões da base regular", [
            ("maximum", "Cenário de base máxima nas exclusões em branco"),
            ("reported", "Somente exclusões identificadas, inclusive zero")]),
        "hy_base": AmountField(label="Base regular conciliada de IBS e CBS, se conhecida (R$)"),
        "hy_exclusion": AmountField(label="Exclusões contidas na receita fiscal de março (R$)"),
        "hy_reference": options("Referência tradicional", [
            ("","Somente híbrido"), ("fixed","Comparar referência ao mesmo preço final e volume, com o histórico tradicional do formulário")]),
        "hy_option": options("Opção empresarial pelo IBS/CBS regular", [
            ("unknown", "Desconhecida · simular hipótese"), ("active", "Declaro opção vigente no semestre"),
            ("future", "Avaliar possibilidade futura"), ("absent", "Ausente, cancelada ou impedida no período")]),
        "hy_request": forms.DateField(label="Data do pedido, se conhecida", required=False,
                                      widget=forms.DateInput(attrs={"type":"date"})),
        "hy_cancel": forms.DateField(label="Data de cancelamento, se conhecida", required=False,
                                     widget=forms.DateInput(attrs={"type":"date"})),
        "hy_credit_mode": options("Condição dos créditos empresariais", [
            ("unknown", "Ainda não sei os créditos"), ("declared", "Declaro apropriações de março e conta completa; movimentos em branco são zero")]),
        "hy_purchase": AmountField(label="Compras potencialmente elegíveis (R$)"),
        "hy_purchase_base": AmountField(label="Base identificada das aquisições (R$)"),
        "hy_supplier": options("Tratamento dos fornecedores", [
            ("unknown","Desconhecido ou misto"), ("regular","Regime regular"), ("simple","Simples Nacional"),
            ("exempt","Desonerados")]),
        "hy_sensitivity": percent("Sensibilidade adicional de créditos sobre cada débito (%)"),
    }
    for tax in ("cbs","ibs"):
        for key, label in (("assessed","Crédito apurado, se conhecido"), ("credit","Crédito apropriado em março"), ("opening","Saldo anterior"),
                           ("adjustment","Ajuste positivo"), ("reversal","Estorno")):
            fields[f"hy_{tax}_{key}"] = AmountField(label=f"{tax.upper()} · {label} (R$)")
    form.fields.update(fields)
    form.hy_refinements = [form[key] for key in fields if key != "meaning"]
    form.hy_months = []
    for month in form.months:
        key = "hy_month_" + month
        form.fields[key] = AmountField(label=f"Receita fiscal híbrida de {month[5:]}/{month[:4]} (R$)")
        form.hy_months.append(form[key])
    form.hy_groups = []
    for gid in form.group_ids:
        keys = ("hy_value_" + gid, "hy_exclusion_" + gid, "hy_base_" + gid)
        form.fields[keys[0]] = AmountField(label=f"Grupo {gid} · valor próprio de março no híbrido (R$)")
        form.fields[keys[1]] = AmountField(label=f"Grupo {gid} · exclusões da base regular (R$)")
        form.fields[keys[2]] = AmountField(label=f"Grupo {gid} · base regular conciliada (R$)")
        form.hy_groups.extend(form[key] for key in keys)
