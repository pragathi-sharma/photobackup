from __future__ import annotations

import os
import uuid
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from typing import Iterator

from databricks.sdk import WorkspaceClient
import psycopg2
from psycopg2.extras import RealDictCursor

from .exceptions import BookingConflict
from .models import BookingRequest, BookingResponse, Movie, SeatMap, Showtime, Theater

_schema_initialized = False


def is_configured() -> bool:
    return all(os.getenv(name) for name in ["PGHOST", "PGDATABASE", "PGUSER"]) and bool(
        os.getenv("PGPASSWORD") or os.getenv("LAKEBASE_INSTANCE_NAME")
    )


@lru_cache(maxsize=1)
def workspace_client() -> WorkspaceClient:
    return WorkspaceClient()


def database_password() -> str:
    password = os.getenv("PGPASSWORD")
    if password:
        return password

    instance_name = os.environ["LAKEBASE_INSTANCE_NAME"]
    credential = workspace_client().database.generate_database_credential(
        request_id=str(uuid.uuid4()),
        instance_names=[instance_name],
    )
    return credential.token


@contextmanager
def connect() -> Iterator[psycopg2.extensions.connection]:
    conn = psycopg2.connect(
        host=os.getenv("PGHOST"),
        database=os.getenv("PGDATABASE"),
        user=os.getenv("PGUSER"),
        password=database_password(),
        port=os.getenv("PGPORT", "5432"),
        sslmode=os.getenv("PGSSLMODE", "require"),
        cursor_factory=RealDictCursor,
    )
    try:
        yield conn
    finally:
        conn.close()


class LakebaseBookingService:
    def __init__(self) -> None:
        pass

    def ensure_schema(self) -> None:
        global _schema_initialized
        if _schema_initialized:
            return
        schema_sql = Path(__file__).with_name("lakebase_schema.sql").read_text(encoding="utf-8")
        with connect() as conn:
            with conn.cursor() as cur:
                cur.execute(schema_sql)
            conn.commit()
        _schema_initialized = True

    def list_movies(self) -> list[Movie]:
        self.ensure_schema()
        with connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT movie_id, title, rating, score, runtime_minutes, genre, synopsis, "cast", poster_tone
                FROM movies
                ORDER BY title
                """
            )
            return [Movie(**dict(row)) for row in cur.fetchall()]

    def list_theaters(self) -> list[Theater]:
        self.ensure_schema()
        with connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT theater_id, name, city, state, COALESCE(distance, '') AS distance
                FROM theaters
                ORDER BY name
                """
            )
            return [Theater(**dict(row)) for row in cur.fetchall()]

    def list_showtimes(self, movie_id: str | None = None, theater_id: str | None = None) -> list[Showtime]:
        self.ensure_schema()
        filters = []
        params = {}
        if movie_id:
            filters.append("movie_id = %(movie_id)s")
            params["movie_id"] = movie_id
        if theater_id:
            filters.append("theater_id = %(theater_id)s")
            params["theater_id"] = theater_id
        where = f"WHERE {' AND '.join(filters)}" if filters else ""
        with connect() as conn, conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT showtime_id, movie_id, theater_id, theater_name, screen_name,
                       starts_at::text AS starts_at, base_price::float AS base_price,
                       availability_status
                FROM showtimes
                {where}
                ORDER BY starts_at
                """,
                params,
            )
            return [Showtime(**dict(row)) for row in cur.fetchall()]

    def get_seat_map(self, showtime_id: str) -> SeatMap:
        self.ensure_schema()
        with connect() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                  sm.seat_id,
                  sm.row_label,
                  sm.seat_number,
                  sm.seat_type,
                  CASE
                    WHEN bs.seat_id IS NOT NULL THEN 'booked'
                    WHEN sh.seat_id IS NOT NULL THEN 'held'
                    ELSE 'available'
                  END AS status,
                  sm.price::float AS price
                FROM seat_map sm
                LEFT JOIN booking_seats bs
                  ON sm.showtime_id = bs.showtime_id AND sm.seat_id = bs.seat_id
                LEFT JOIN seat_holds sh
                  ON sm.showtime_id = sh.showtime_id
                 AND sm.seat_id = sh.seat_id
                 AND sh.expires_at > now()
                WHERE sm.showtime_id = %(showtime_id)s
                ORDER BY sm.row_label, sm.seat_number
                """,
                {"showtime_id": showtime_id},
            )
            return SeatMap(seats=[dict(row) for row in cur.fetchall()])

    def create_booking(self, request: BookingRequest) -> BookingResponse:
        self.ensure_schema()
        booking_id = uuid.uuid4()
        with connect() as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT seat_id, price::float AS price
                        FROM seat_map
                        WHERE showtime_id = %(showtime_id)s AND seat_id = ANY(%(seat_ids)s)
                        """,
                        {"showtime_id": request.showtime_id, "seat_ids": request.seat_ids},
                    )
                    rows = cur.fetchall()
                    prices = {row["seat_id"]: float(row["price"]) for row in rows}
                    missing = set(request.seat_ids) - set(prices)
                    if missing:
                        raise BookingConflict(f"Unknown seats: {', '.join(sorted(missing))}")

                    total = sum(prices[seat_id] for seat_id in request.seat_ids)
                    cur.execute(
                        """
                        INSERT INTO bookings (
                          booking_id, showtime_id, customer_name, customer_email,
                          booking_status, total_amount, idempotency_key
                        )
                        VALUES (%(booking_id)s, %(showtime_id)s, %(customer_name)s, %(customer_email)s,
                                'confirmed', %(total_amount)s, %(idempotency_key)s)
                        ON CONFLICT (idempotency_key) DO UPDATE
                        SET idempotency_key = EXCLUDED.idempotency_key
                        RETURNING booking_id
                        """,
                        {
                            "booking_id": str(booking_id),
                            "showtime_id": request.showtime_id,
                            "customer_name": request.customer_name,
                            "customer_email": request.customer_email,
                            "total_amount": total,
                            "idempotency_key": request.idempotency_key,
                        },
                    )
                    booking_id = cur.fetchone()["booking_id"]
                    for seat_id in request.seat_ids:
                        cur.execute(
                            """
                            INSERT INTO booking_seats (
                              booking_seat_id, booking_id, showtime_id, seat_id, price
                            )
                            VALUES (%(booking_seat_id)s, %(booking_id)s, %(showtime_id)s, %(seat_id)s, %(price)s)
                            """,
                            {
                                "booking_seat_id": str(uuid.uuid4()),
                                "booking_id": str(booking_id),
                                "showtime_id": request.showtime_id,
                                "seat_id": seat_id,
                                "price": prices[seat_id],
                            },
                        )
                conn.commit()
            except psycopg2.errors.UniqueViolation as exc:
                conn.rollback()
                raise BookingConflict("One or more selected seats are no longer available") from exc
            except Exception:
                conn.rollback()
                raise

        return BookingResponse(
            booking_id=str(booking_id),
            showtime_id=request.showtime_id,
            seat_ids=request.seat_ids,
            total_amount=total,
            booking_status="confirmed",
        )
