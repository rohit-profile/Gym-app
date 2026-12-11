# ROHIT GYM — Management & Automation System

Django app for members, memberships, fees, QR attendance, invoices, expenses, staff, reports,
a member portal, Google Sheets sync and WhatsApp reminders. "ROHIT" is only the default name;
change it in **Settings → Gym profile**.

## Quick start

### Windows
1. Install Python 3.11+ (tick *Add Python to PATH*).
2. Double-click `setup_windows.bat` (once).
3. Double-click `start_windows.bat`, then open <http://127.0.0.1:8000>.

### Linux / macOS
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # set DJANGO_SECRET_KEY
python manage.py migrate
python manage.py setup_gym
python manage.py collectstatic --noinput
python manage.py createsuperuser
python manage.py runserver
# second terminal:
python manage.py run_automations --loop     # or Celery, see docs/DEPLOYMENT.md
```

## First 10 minutes
1. **Settings → Gym profile**: name, logo, address, GSTIN, signature, stamp.
2. **Membership → Manage plans**: set your prices. Plans start at ₹0.
3. **Settings → Invoice & GST**: GST is off until you turn it on.
4. **Members → Add member**. This creates the ID, subscription, invoice and QR.
5. To use phones, set `SITE_URL` and `DJANGO_ALLOWED_HOSTS` in `.env` (see below), restart,
   then print **Entrance QR**.
6. Connect Google Sheets and WhatsApp: `docs/INTEGRATIONS.md`.

### Trying it on phones over the gym Wi-Fi
Find the computer's address (`ipconfig`, e.g. `192.168.1.20`) and set in `.env`:
```
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,192.168.1.20
SITE_URL=http://192.168.1.20:8000
```
Check-in and the member portal work this way. The **live camera scanner needs HTTPS**; until
then use "Scan from photo" or the phone's camera app. This mode is for trying things out, not
for the public internet.

## Everyday flows
| Who | Where | What |
|---|---|---|
| Member at the door | Entrance QR | Enter Member ID (`RG-00012` or just `12`) to check in or out |
| Reception | QR scanner | Scan the member's personal QR, then confirm check in/out |
| Member at home | `/member/login/` | QR, card, plan, payments, invoices, attendance |
| Staff | `/login/` | Everything else, limited by role |

Give a member portal access from their profile: **Create portal login** shows a temporary
password once.

## How data is stored (please read)
The app's own database is the record of truth. Google Sheets receives an automatic, one-way
copy. Check-ins and payments therefore keep working when Google is slow or down, and queued
changes are sent later. **Editing a cell in the Sheet does not change the app.**

At check-in, if Sheets is connected, the Member ID is also looked up in the Members tab and the
result is saved in the "Verification Status" column. The database decides who may enter.

## Rules worth knowing
- Nothing is "paid" without a payment record. Payments are corrected or voided, never deleted.
- Renewals add a new subscription and invoice; old ones stay.
- Cancelling an unpaid membership cancels its invoice. If part was paid, the balance stays open;
  correct or void the payment if you agree a refund.
- Deleting a member hides them and ends their access; financial history is kept.
- Revenue and profit are cash-based (money received).
- Invoices show the *current* gym name and logo, including old invoices.

## Backup and restore
Settings → Backup & more → **Download backup** (Super Admin), or `python manage.py backup`.
Restore into a fresh install: `python manage.py migrate`, `python manage.py createcachetable`,
then `python manage.py restore path/to/backup.zip` (do this *before* creating members).
Backups do not include `.env` or the Google key file: store those separately.

## Tests
```bash
DJANGO_DEBUG=1 python manage.py test apps
```
Google and WhatsApp are replaced by stand-ins in tests. See `docs/TEST_REPORT.md`.

## Layout
```
config/   settings, urls, celery
apps/     dashboard members membership payments attendance invoices whatsapp expenses
          staff reports settings_app sheets core
templates/ one HTML file per page + shared components
static/    one CSS file per page, JavaScript, bundled fonts and libraries (works offline)
```
