
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HEADERS = {
    "User-Agent": "TaxiBookingStudentProject/1.0"
}


def _get_json(url, params=None, headers=None, timeout=15):
    if params:
        url = f"{url}?{urlencode(params)}"

    request = Request(url, headers=headers or {})
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


# Search for a place using its name or address
def geocode(place):
    results = _get_json(
        "https://nominatim.openstreetmap.org/search",
        params={
            "q": place,
            "format": "json",
            "limit": 1
        },
        headers=HEADERS,
        timeout=15
    )

    if not results:
        raise ValueError(f"Location not found: {place}")

    return (
        float(results[0]["lat"]),
        float(results[0]["lon"]),
        results[0]["display_name"]
    )


# Convert map coordinates into a readable address
def reverse_geocode(lat, lon):
    data = _get_json(
        "https://nominatim.openstreetmap.org/reverse",
        params={
            "lat": lat,
            "lon": lon,
            "format": "json"
        },
        headers=HEADERS,
        timeout=15
    )

    return data.get(
        "display_name",
        f"{lat}, {lon}"
    )


# Calculate driving distance between two points
def route_distance_km(start, end):
    lat1, lon1 = start
    lat2, lon2 = end

    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{lon1},{lat1};{lon2},{lat2}"
    )

    data = _get_json(
        url,
        params={"overview": "false"},
        timeout=20
    )

    if data.get("code") != "Ok" or not data.get("routes"):
        raise ValueError(
            "Could not calculate a driving route for these locations."
        )

    return data["routes"][0]["distance"] / 1000
