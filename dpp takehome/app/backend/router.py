from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from .exceptions import BookingConflict
from .models import BookingRequest, BookingResponse, Movie, SeatMap, Showtime, Theater
from .services import service

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "backend": "mock-or-lakebase-ready"}


@router.get("/movies", response_model=list[Movie])
def list_movies() -> list[Movie]:
    return service.list_movies()


@router.get("/theaters", response_model=list[Theater])
def list_theaters() -> list[Theater]:
    return service.list_theaters()


@router.get("/showtimes", response_model=list[Showtime])
def list_showtimes(
    movie_id: Optional[str] = Query(default=None),
    theater_id: Optional[str] = Query(default=None),
) -> list[Showtime]:
    return service.list_showtimes(movie_id=movie_id, theater_id=theater_id)


@router.get("/showtimes/{showtime_id}/seat-map", response_model=SeatMap)
def get_seat_map(showtime_id: str) -> SeatMap:
    return service.get_seat_map(showtime_id)


@router.post("/bookings", response_model=BookingResponse)
def create_booking(request: BookingRequest) -> BookingResponse:
    try:
        return service.create_booking(request)
    except BookingConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
