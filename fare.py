from config import MIN_RATE, SUGGESTED_RATE, MAX_RATE

def calculate_fares(distance_km):
    distance = max(float(distance_km), 0.1)
    return {
        "minimum": round(distance * MIN_RATE, 2),
        "suggested": round(distance * SUGGESTED_RATE, 2),
        "maximum": round(distance * MAX_RATE, 2),
    }

def valid_fare(fare, distance_km):
    limits = calculate_fares(distance_km)
    return limits["minimum"] <= float(fare) <= limits["maximum"]