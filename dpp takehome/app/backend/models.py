from pydantic import BaseModel, Field


class Movie(BaseModel):
    movie_id: str
    title: str
    rating: str
    score: float
    runtime_minutes: int
    genre: str
    synopsis: str
    cast: str
    poster_tone: str = "poster-space"


class Theater(BaseModel):
    theater_id: str
    name: str
    city: str
    state: str
    distance: str = ""


class Showtime(BaseModel):
    showtime_id: str
    movie_id: str
    theater_id: str
    theater_name: str
    screen_name: str
    starts_at: str
    base_price: float
    availability_status: str


class Seat(BaseModel):
    seat_id: str
    row_label: str
    seat_number: int
    seat_type: str
    status: str
    price: float


class SeatMap(BaseModel):
    seats: list[Seat]


class BookingRequest(BaseModel):
    showtime_id: str
    seat_ids: list[str] = Field(min_length=1)
    customer_name: str = Field(min_length=1)
    customer_email: str
    idempotency_key: str = Field(min_length=8)


class BookingResponse(BaseModel):
    booking_id: str
    showtime_id: str
    seat_ids: list[str]
    total_amount: float
    booking_status: str
