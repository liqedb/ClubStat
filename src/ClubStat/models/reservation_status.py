from dataclasses import dataclass


@dataclass
class ReservationStatus:
    reservation_status_id: int
    name: str
