from __future__ import annotations

import os
import uuid
from typing import Any

from . import mock_data
from .exceptions import BookingConflict
from .models import BookingRequest, BookingResponse, Movie, SeatMap, Showtime, Theater


class MockBookingService:
    def __init__(self) -> None:
        self.use_mock = os.getenv("USE_MOCK_BACKEND", "true").lower() == "true"

    def list_movies(self) -> list[Movie]:
        return [Movie(**item) for item in mock_data.MOVIES]

    def list_theaters(self) -> list[Theater]:
        return [Theater(**item) for item in mock_data.THEATERS]

    def list_showtimes(self, movie_id: str | None = None, theater_id: str | None = None) -> list[Showtime]:
        rows = mock_data.SHOWTIMES
        if movie_id:
            rows = [row for row in rows if row["movie_id"] == movie_id]
        if theater_id:
            rows = [row for row in rows if row["theater_id"] == theater_id]
        return [Showtime(**item) for item in rows]

    def get_seat_map(self, showtime_id: str) -> SeatMap:
        booked = set(mock_data.BOOKED)
        for booking in mock_data.BOOKINGS.values():
            if booking["showtime_id"] == showtime_id:
                booked.update(booking["seat_ids"])
        seats = []
        for seat in mock_data.seat_map():
            status = "booked" if seat["seat_id"] in booked else seat["status"]
            seats.append({**seat, "status": status})
        return SeatMap(seats=seats)

    def create_booking(self, request: BookingRequest) -> BookingResponse:
        seat_map = self.get_seat_map(request.showtime_id)
        unavailable = {seat.seat_id for seat in seat_map.seats if seat.status == "booked"}
        requested = set(request.seat_ids)
        if requested & unavailable:
            raise BookingConflict(f"Seats no longer available: {', '.join(sorted(requested & unavailable))}")

        prices: dict[str, float] = {seat.seat_id: seat.price for seat in seat_map.seats}
        total = sum(prices[seat_id] for seat_id in request.seat_ids)
        booking_id = f"BK-{uuid.uuid4().hex[:8].upper()}"
        row: dict[str, Any] = {
            "booking_id": booking_id,
            "showtime_id": request.showtime_id,
            "seat_ids": request.seat_ids,
            "total_amount": total,
            "booking_status": "confirmed",
        }
        mock_data.BOOKINGS[booking_id] = row
        return BookingResponse(**row)


def build_service():
    if os.getenv("USE_MOCK_BACKEND", "true").lower() == "true":
        return MockBookingService()
    from .lakebase import LakebaseBookingService, is_configured

    if is_configured():
        return LakebaseBookingService()
    return MockBookingService()


service = build_service()
