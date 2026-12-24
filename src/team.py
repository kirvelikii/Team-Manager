def valid(lineup, eligible):
    players, roles = set(), set()
    for player, role in lineup:
        if player not in eligible or player in players:
            return False
        if role not in range(1, 6) or role in roles:
            return False
        players.add(player)
        roles.add(role)
    return len(roles) == 5


def totals(rows):
    result = {}
    for player, won in rows:
        games, wins = result.get(player, (0, 0))
        result[player] = games + 1, wins + int(won)
    return result
