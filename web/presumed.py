import json

from django.shortcuts import render

from simulation.presumed import simulate
from web.presumed_form import PresumedForm


def start_presumed(request, common):
    data = request.POST.copy()
    data.clear()
    for name in ("income", "unit", "activity", "period", "regime"):
        data[name] = request.POST.get(name, "")
    data.update({"edition": "rapida-05", "accepted": "on" if common["lp_accept"] else "",
                 "eligibility": "hypothetical"})
    return presumed_view(request, data)


def presumed_view(request, data=None):
    form = PresumedForm(data if data is not None else request.POST)
    valid = form.is_valid()
    memory = simulate(form.cleaned_data) if valid else None
    return render(request, "web/presumed.html", dict(form=form, memory=memory,
                  replay=json.dumps(memory, default=str, ensure_ascii=False, indent=2)), status=200 if valid else 400)
