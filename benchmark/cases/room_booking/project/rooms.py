"""Room bookings in full hours."""


class Room:
    def __init__(self, name):
        self.name = name
        self.bookings = []

    def is_free(self, start, end):
        return not any(
            start <= booked_end and booked_start <= end
            for booked_start, booked_end in self.bookings
        )

    def book(self, start, end):
        if start >= end:
            raise ValueError("A booking must end after it starts")
        if not self.is_free(start, end):
            raise ValueError("Room is already booked")
        self.bookings.append((start, end))
