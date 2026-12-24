# Studio

Class bookings for a small fitness studio. Standard library only, one SQLite file shared by the web app and two background workers.

- `studio/booking.py` books and cancels classes
- `studio/store.py` handles notifications from the app store
- `studio/admin.py` holds staff actions
- `docs/policies.md` and `docs/store-events.md` describe the rules

Run the tests with `python3 -m unittest discover -s tests`.
