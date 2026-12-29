# std.date

```test
use std.date
use std.time

test "a date" {
    day := date.Date(2024, 2, 29, 12, 30)
    day.str() == "2024-02-29T12:30:00Z"
    day.weekday() == date.Thursday
    date.parse("2024-02-29T12:30:00Z") == Some(day)
    date.parse("2023-02-29") == None
}
test "a date as a moment" {
    date.Date(1970, 1, 2).unix() == 24 * time.hour
    date.from_unix(24 * time.hour) == date.Date(1970, 1, 2)
    // What is out of range carries over.
    date.from_unix(date.Date(2023, 12, 32).unix()) == date.Date(2024, 1, 1)
}
test "calendar" {
    date.is_leap(2024)
    date.days_in(2023, 2) == 28
    date.Date(2024, 1, 1).less(&date.Date(2024, 1, 2))
}
```
