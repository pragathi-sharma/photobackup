from datetime import datetime, timedelta


MOVIES = [
    {
        "movie_id": "galactic-odyssey",
        "title": "Galactic Odyssey",
        "rating": "PG-13",
        "score": 4.5,
        "runtime_minutes": 138,
        "genre": "Sci-Fi Adventure",
        "synopsis": "A deep-space crew races across fractured colonies to prevent a signal from waking an ancient machine.",
        "cast": "Mara Chen, Idris Vale, Tomas Rook",
        "poster_tone": "poster-space",
    },
    {
        "movie_id": "neon-river",
        "title": "Neon River",
        "rating": "R",
        "score": 4.7,
        "runtime_minutes": 122,
        "genre": "Thriller",
        "synopsis": "A detective follows a chain of impossible clues through a city built on secrets and surveillance.",
        "cast": "June Arata, Luis Marin",
        "poster_tone": "poster-neon",
    },
    {
        "movie_id": "apex-legends",
        "title": "Apex Legends",
        "rating": "PG-13",
        "score": 4.1,
        "runtime_minutes": 114,
        "genre": "Action",
        "synopsis": "Competing squads enter a high-stakes arena where alliance, sabotage, and survival collide.",
        "cast": "Nora Pierce, Malik Stone",
        "poster_tone": "poster-action",
    },
]

THEATERS = [
    {"theater_id": "amc-empire", "name": "AMC Empire 25", "city": "New York", "state": "NY", "distance": "2.5 mi"},
    {"theater_id": "regal-ewalk", "name": "Regal E-Walk", "city": "New York", "state": "NY", "distance": "2.8 mi"},
    {"theater_id": "village-east", "name": "Village East by Angelika", "city": "New York", "state": "NY", "distance": "3.4 mi"},
]

base_date = datetime(2026, 8, 29)
SHOWTIMES = [
    {"showtime_id": "st-amc-1700", "movie_id": "galactic-odyssey", "theater_id": "amc-empire", "theater_name": "AMC Empire 25", "screen_name": "Auditorium 7", "starts_at": (base_date + timedelta(hours=17)).isoformat(), "base_price": 18.0, "availability_status": "Available"},
    {"showtime_id": "st-amc-2000", "movie_id": "galactic-odyssey", "theater_id": "amc-empire", "theater_name": "AMC Empire 25", "screen_name": "IMAX", "starts_at": (base_date + timedelta(hours=20)).isoformat(), "base_price": 21.0, "availability_status": "Filling Fast"},
    {"showtime_id": "st-regal-1830", "movie_id": "galactic-odyssey", "theater_id": "regal-ewalk", "theater_name": "Regal E-Walk", "screen_name": "Premium Recliner", "starts_at": (base_date + timedelta(hours=18, minutes=30)).isoformat(), "base_price": 19.0, "availability_status": "Available"},
    {"showtime_id": "st-neon-1900", "movie_id": "neon-river", "theater_id": "village-east", "theater_name": "Village East by Angelika", "screen_name": "Screen 2", "starts_at": (base_date + timedelta(hours=19)).isoformat(), "base_price": 17.0, "availability_status": "Available"},
    {"showtime_id": "st-apex-2130", "movie_id": "apex-legends", "theater_id": "amc-empire", "theater_name": "AMC Empire 25", "screen_name": "Dolby Cinema", "starts_at": (base_date + timedelta(hours=21, minutes=30)).isoformat(), "base_price": 20.0, "availability_status": "Filling Fast"},
]

BOOKED = {"A7", "B7", "D2", "D3", "E10", "F1", "F11", "G9"}
BOOKINGS = {}


def seat_map():
    seats = []
    for row in ["A", "B", "C", "D", "E", "F", "G"]:
        for index in range(1, 15):
            seat_id = f"{row}{index}"
            premium = row in {"E", "F", "G"} and 4 <= index <= 11
            seats.append(
                {
                    "seat_id": seat_id,
                    "row_label": row,
                    "seat_number": index,
                    "seat_type": "Premium Recliner" if premium else "Standard",
                    "status": "booked" if seat_id in BOOKED else "available",
                    "price": 22.0 if premium else 18.0,
                }
            )
    return seats

