from django.db import models


class League(models.TextChoices):

    PREMIER_LEAGUE = "Premier League", "Premier League"
    LA_LIGA        = "La Liga",        "La Liga"
    SERIE_A        = "Serie A",        "Serie A"
    LIGUE_1        = "Ligue 1",        "Ligue 1"
    BUNDESLIGA     = "Bundesliga",     "Bundesliga"
    CHAMPIONSHIP   = "Championship",   "Championship"
    LEAGUE_ONE     = "League One",     "League One"
    NON_LEAGUE     = "Non league",     "Non league"
    OTHER          = "other",          "other"


TOP_FIVE_LEAGUES = {
    League.PREMIER_LEAGUE,
    League.LA_LIGA,
    League.SERIE_A,
    League.LIGUE_1 ,
    League.BUNDESLIGA,
}

class Player(models.Model):
    name = models.CharField(max_length = 128)
    age = models.IntegerField()
    league = models.CharField(max_length = 32, choices = League.choices, default = League.OTHER)

    goals = models.IntegerField(default = 0)
    assists = models.IntegerField(default = 0)
    matchesPlayed = models.IntegerField(default = 0)

    previousTransferFee = models.FloatField(null = True, blank = True, help_text= 'previous fee in millions will be used as the base')

    ContractYearsRemaining = models.FloatField(default = 1.0)


 #Potential score (0–1), if available
    potential_score = models.FloatField(default=0.5, help_text="0–1 scale (scouting/ratings); optional")

    # Derived/last computed estimate
    last_estimated_fee_m = models.FloatField(null=True, blank=True)

    def __init__(self, *args: any, **kwargs: any):
        super().__init__(args, kwargs)
        self.contract_years_remaining = None
        self.previous_transfer_fee_m = None
        self.matches_played = None

    def __str__(self):
        return self.name
