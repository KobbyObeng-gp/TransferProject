from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm

from django.shortcuts import render, redirect
from .models import Player, League
from .forms import PlayerSearchForm
from .services.estimation import estimate_fee

@login_required

def player_input(request):

    """

    GET: show the input form

    POST: validate inputs, call estimate_fee, and render the result

    """

    if request.method == "POST":

        try:

            # 1) Parse form values

            name   = (request.POST.get("name") or "").strip() or "Unknown"

            age    = int(request.POST.get("age") or 0)

            league = request.POST.get("league") or League.OTHER



            goals           = int(request.POST.get("goals") or 0)

            assists         = int(request.POST.get("assists") or 0)

            matches_played  = int(request.POST.get("matches_played") or 0)



            prev_fee_raw = request.POST.get("previous_transfer_fee_m")

            previous_transfer_fee_m = float(prev_fee_raw) if prev_fee_raw not in (None, "",) else None



            contract_years_remaining = float(request.POST.get("contract_years_remaining") or 0)

            potential_score          = float(request.POST.get("potential_score") or 0.5)



            # 2) Basic validation (server-side)

            errors = []

            if not (16 <= age <= 45):

                errors.append("Age must be between 16 and 45.")

            if goals < 0 or assists < 0 or matches_played < 0:

                errors.append("Goals/assists/matches cannot be negative.")

            if goals > matches_played:

                errors.append("Goals cannot exceed matches played.")

            if not (0.0 <= potential_score <= 1.0):

                errors.append("Potential score must be between 0 and 1.")



            if errors:

                for e in errors:

                    messages.error(request, e)

                # Re-render with their inputs preserved

                return render(request, "PlayerDetails.html", {

                    "prefill": {

                        "name": name, "age": age, "league": league,

                        "goals": goals, "assists": assists, "matches_played": matches_played,

                        "previous_transfer_fee_m": previous_transfer_fee_m or "",

                        "contract_years_remaining": contract_years_remaining,

                        "potential_score": potential_score,

                    }

                })



            # 3) Create a transient Player-like object (no DB write needed)

            temp = Player(

                name=name,

                age=age,

                league=league,

                goals=goals,

                assists=assists,

                matches_played=matches_played,

                previous_transfer_fee_m=previous_transfer_fee_m,

                contract_years_remaining=contract_years_remaining,

                potential_score=potential_score,

            )



            # 4) Call the estimator and render

            fee = estimate_fee(temp)

            messages.success(request, "Estimated fee calculated successfully.")

            return render(request, "PlayerDetails.html", {

                "fee": fee,

                "stats": {

                    "name": temp.name, "age": temp.age, "league": temp.league,

                    "goals": temp.goals, "assists": temp.assists, "matches_played": temp.matches_played,

                    "previous_transfer_fee_m": temp.previous_transfer_fee_m,

                    "contract_years_remaining": temp.contract_years_remaining,

                    "potential_score": temp.potential_score,

                }

            })



        except ValueError:

            messages.error(request, "Please enter valid numeric values.")

            return render(request, "PlayerDetails.html")



    # GET → show blank form

    return render(request, "PlayerDetails.html")

def home(request):

    form = PlayerSearchForm(request.GET or None)
    players = None

    if form.is_valid():
        q = form.cleaned_data.get("q", "")
        if q:
            players = Player.objects.filter(name__icontains=q)
        else:
            players = None

    return render(request, "home.html", {"form": form, "players": players})
def signup(request):

    if request.method == "POST":

        form = UserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            return redirect("player_input")

    else:

        form = UserCreationForm()

    return render(request, "registration/signup.html", {"form": form})

