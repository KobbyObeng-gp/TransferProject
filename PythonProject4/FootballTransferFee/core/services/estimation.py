

from core.models import League, TOP_FIVE_LEAGUES


FALLBACK_BASE_FEE = 5.0

# Additive weights (performance-based contributions)
GOAL_WEIGHT        = 0.5   # +0.5m per goal
ASSIST_WEIGHT      = 0.3   # +0.3m per assist
EXPERIENCE_WEIGHT  = 0.4   # scaled by experience score

# Age adjustments (multipliers)
VALUE_OLD_DIVISOR  = 1.15  # 30+ → reduce value
VALUE_YOUNG_MULT   = 1.20  # ≤21 → boost value

# League multipliers
TOP_FIVE_MULT      = 1.2
LOWER_LEAGUE_MULT  = 0.6
OTHER_LEAGUE_MULT  = 0.9


CONTRACT_YEARS_WEIGHT = 0.05
POTENTIAL_WEIGHT      = 0.2


def _experience_score(matches: int) -> float:
    """Return an experience score based on matches played."""
    if matches >= 200:
        return 2.0
    if matches >= 100:
        return 1.5
    if matches >= 50:
        return 1.0
    return 0.5


def estimate_fee(player) -> float:

    if player.previous_transfer_fee_m is not None:
        fee = float(player.previous_transfer_fee_m)
    else:
        fee = float(FALLBACK_BASE_FEE)

    fee += (player.goals * GOAL_WEIGHT)
    fee += (player.assists * ASSIST_WEIGHT)
    fee += (_experience_score(player.matches_played) * EXPERIENCE_WEIGHT)

    if player.age >= 30:
        fee /= VALUE_OLD_DIVISOR
    elif player.age <= 21:
        fee *= VALUE_YOUNG_MULT

    if player.league not in TOP_FIVE_LEAGUES:
        fee *= TOP_FIVE_MULT
    elif player.league in {League.NON_LEAGUE, League.LEAGUE_ONE, League.CHAMPIONSHIP}:
        fee *= LOWER_LEAGUE_MULT
    else:
        fee *= OTHER_LEAGUE_MULT

    fee *= (1 + (player.contract_years_remaining * CONTRACT_YEARS_WEIGHT))

    if player.potential_score is not None:
        fee *= (1 + (player.potential_score * POTENTIAL_WEIGHT))
    return round(fee, 2)