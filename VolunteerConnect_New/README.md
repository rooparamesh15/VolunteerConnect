# VolunteerConnect – Live Volunteer Coordination

A fresh Django starter project for coordinating volunteer shifts.

## Features
- Volunteer and Organizer account roles
- Register, sign in, and role-based dashboard
- Organizers create and publish shifts
- Volunteers explore, join, and cancel shifts
- Capacity tracking and automatic waitlist promotion
- Prevents a volunteer from joining overlapping confirmed shifts
- Shift announcements
- Organizer audit history
- Live availability refresh on shift details (polls every 10 seconds)
- SQLite for local development; PostgreSQL configuration for Render

## Run locally (Windows / VS Code)

1. Extract this ZIP.
2. Open the extracted `VolunteerConnect_New` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\activate
   ```

5. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

6. Create database tables:

   ```powershell
   python manage.py makemigrations volunteers
   python manage.py migrate
   ```

7. Start the server:

   ```powershell
   python manage.py runserver
   ```

8. Open http://127.0.0.1:8000/

## First-time test
- Register one account and select **Organizer**.
- Sign out, register another account and select **Volunteer**.
- Sign in as Organizer, create a shift with a start and end time.
- Sign in as Volunteer, open Explore shifts, and join the shift.
- Return to Organizer dashboard to see registrations.

## Notes
- The registration form currently allows a user to choose either role for local project testing. For a public production deployment, organizer account creation should be restricted or approved.
- Run `python manage.py createsuperuser` if you want access to Django Admin at `/admin/`.
- Do not use the built-in development server for production. Render uses Gunicorn.
