import pytest

from rooms import Room


def test_books_a_free_room():
    room = Room("Blue")
    room.book(9, 10)
    room.book(14, 16)
    assert room.bookings == [(9, 10), (14, 16)]


def test_refuses_an_overlapping_booking():
    room = Room("Blue")
    room.book(9, 12)
    with pytest.raises(ValueError):
        room.book(11, 13)


def test_refuses_a_booking_that_ends_before_it_starts():
    with pytest.raises(ValueError):
        Room("Blue").book(12, 9)
