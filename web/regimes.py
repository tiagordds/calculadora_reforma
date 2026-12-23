import json

from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from simulation.regimes import calculate
from web.actual_form import ActualForm
from web.presumed_form import PresumedForm
from web.regime_form import RegimeForm


def compare(form):
    return calculate(form.cleaned_data, form.simple_inputs(),
                     form.producer_inputs(PresumedForm, "presumed"), form.producer_inputs(ActualForm, "actual"))


@require_http_methods(["GET", "HEAD", "POST"])
def regimes(request):
    form = RegimeForm(request.POST if request.method == "POST" else None)
    status = 200
    memory = replay = None
    if form.is_bound:
        if form.is_valid():
            memory = compare(form)
            replay = json.dumps(memory, default=str, ensure_ascii=False, indent=2)
            if any(c["technical"] != "Sucesso" for c in memory["cards"]):
                status = 503
        else:
            status = 400
    return render(request, "web/regimes.html", dict(form=form, memory=memory, replay=replay), status=status)
