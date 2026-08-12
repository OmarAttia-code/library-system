#  Library System

A full-stack library management application built with Python, Flask, and SQLite.

## Developer Notes & Known Issues

* **UI Status Fix:** Initially, my code assumed that `unavailable = borrowed`. This has been fixed so that the UI correctly displays the status if a book is manually marked as unavailable due to damage or loss.
* **Admin Override Edge Case:** A secondary minor issue exists where librarians/admins can manually edit a book's availability status from the Edit screen while it is actively checked out. If misused, this can cause the book to reappear in the active checkout dropdown, potentially leading to double-booking.