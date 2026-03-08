import requests
saved_matches = {}


def find_match(match_id):

    url = f"https://api.opendota.com/api/matches/{match_id}"
    data = requests.get(url).json()

    saved_matches[match_id] = data
    return data
