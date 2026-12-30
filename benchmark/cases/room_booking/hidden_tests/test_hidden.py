import pytest

from rooms import Room


@pytest.fixture
def room():
    room = Room("Blue")
    room.book(9, 12)
    return room


@pytest.mark.parametrize(("start", "end"), [(12, 13), (8, 9)])
def test_allows_bookings_directly_before_and_after(room, start, end):
    room.book(start, end)
    assert (start, end) in room.bookings


@pytest.mark.parametrize(
    ("start", "end"), [(9, 12), (10, 11), (8, 13), (8, 10), (11, 13)]
)
def test_still_refuses_every_kind_of_overlap(room, start, end):
    with pytest.raises(ValueError):
        room.book(start, end)
