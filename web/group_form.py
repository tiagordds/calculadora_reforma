"""Bound group rows for a stateless, server-rendered quick form."""
from django import forms

from web.traditional_form import AmountField

LIMIT = 12
SLOTS = tuple(f"g{i}" for i in range(1, LIMIT + 1))
FIELDS = ("description", "annex", "revenue", "treatment")
ANNEXES = [(k, "Anexo " + k) for k in ("I", "II", "III", "IV", "V")]
ANNEXES += [("factor", "Serviço sujeito ao Fator R"), ("unknown", "Não sei informar")]


def add_fields(form):
    raw = form.data.get("group_ids", "")
    ids = raw.split(",") if raw else []
    valid = len(ids) <= LIMIT and len(set(ids)) == len(ids) and all(i in SLOTS for i in ids)
    form.group_ids = ids if valid else []
    form.fields["group_ids"] = forms.RegexField(required=False, regex=r"^(?:g[1-9][0-9]?(?:,g[1-9][0-9]?)*)?$",
                                                 widget=forms.HiddenInput, max_length=48)
    form.fields["edit"] = forms.ChoiceField(required=False, choices=[("add", "Adicionar")] +
                                            [(i, "Remover") for i in form.group_ids])
    form.group_rows = []
    for key in form.group_ids:
        fields = dict(description=forms.CharField(required=False, max_length=80, label="Descrição opcional"),
                      annex=forms.ChoiceField(choices=[("", "Selecione"), *ANNEXES], required=False, label="Anexo ou atividade"),
                      revenue=AmountField(label="Receita do grupo em março (R$)"),
                      treatment=forms.ChoiceField(required=False, label="Tratamento tributário", choices=[
                          ("ordinary", "Receita ordinária no recorte"), ("special", "Especial ou desconhecido")]))
        row = []
        for name, field in fields.items():
            field_name = key + "_" + name
            form.fields[field_name] = field
            row.append(form[field_name])
        form.group_rows.append((key, row))


def unpack(cleaned, ids):
    cleaned.pop("group_ids")
    cleaned.pop("edit")
    groups = []
    for key in ids:
        group = {name: cleaned.pop(key + "_" + name) for name in FIELDS}
        group["annex"] = group["annex"] or "unknown"
        group.update(id=key, origin="desconhecida" if group["revenue"] is None else "informada")
        groups.append(group)
    return groups


def edit_rows(form):
    """Return a new bound payload only after validating the original submission."""
    edit = form.cleaned_data["edit"]
    ids = list(form.group_ids)
    post = form.data.copy()
    post.pop("edit", None)
    if edit in ids:
        ids.remove(edit)
        for name in FIELDS:
            post.pop(edit + "_" + name, None)
    elif edit == "add" or not ids and form.cleaned_data["annex"] == "mixed" and "group_ids" not in post:
        slots = [i for i in SLOTS if i not in ids]
        for key in slots[:1 if edit else 2]:
            ids.append(key)
            post[key + "_treatment"] = "ordinary"
    else:
        return None
    post["group_ids"] = ",".join(ids)
    return post
