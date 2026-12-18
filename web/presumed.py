import json

from django.shortcuts import render

from parameters import quarter
from simulation import actual, presumed
from web.actual_form import ActualForm
from web.presumed_form import PresumedForm


def start_company(request, common):
    real = common["regime"] == "actual"
    data = request.POST.copy()
    data.clear()
    for name in ("income", "unit", "activity", "period", "regime"):
        data[name] = request.POST.get(name, "")
    data["edition"] = quarter.EDITION if common["edition"] == quarter.EDITION else "rapida-05"
    data["accepted"] = "on" if common["actual_accept" if real else "lp_accept"] else ""
    if real:
        data["mode"] = "margin"
    else:
        data["eligibility"] = "hypothetical"
    return company_view(request, data)


def company_view(request, data):
    real = data.get("regime") == "actual"
    if real and "mode" not in data:
        data = data.copy()
        data["mode"] = "margin"
    form = ActualForm(data) if real else PresumedForm(data)
    if data.get("switch") in ("actual", "presumed") and all(len(v) == 1 for _, v in data.lists()):
        target = data["switch"]
        real = target == "actual"
        target_form = ActualForm(data) if real else PresumedForm(data)
        common = set(form.fields) & set(target_form.fields) - {"accepted", "eligibility", "regime", "edition"}
        shared = data.copy()
        for name in set(data) - common:
            shared.pop(name)
        shared.update(dict(edition=quarter.EDITION, regime=target))
        if real:
            shared["mode"] = "margin"
        else:
            shared["eligibility"] = "hypothetical"
        form = ActualForm(shared) if real else PresumedForm(shared)
    valid = form.is_valid()
    producer = actual if real else presumed
    memory = producer.simulate(form.cleaned_data) if valid else None
    return render(request, "web/presumed.html", dict(
        form=form, memory=memory, real=real, updated=form.data.get("edition") == quarter.EDITION,
        replay=json.dumps(memory, default=str, ensure_ascii=False, indent=2)), status=200 if valid else 400)
