# Codeguru Xtreme Website
The [CodeGuru Xtreme](https://codeguru.co.il/Xtreme/) competition submission and management website, written in python using Django.

## Required stack
For local run:
- A postgres DB
- Storage: Create a `data` directory inside the repo's root, and add `files` and `submissions` as subdirectories.
- Health check:
  - Add a `.alive` file to `data/files`

For running on Azure (production):
- A postgres DB
- Storage: An accessible Azure Storage account with the `files` and `submissions` blob containers. Authorization is
  handled with system-assigned identities.

## Running it locally

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
DJANGO_SETTINGS_MODULE=website.settings_dev SECRET_KEY=dev python3 manage.py migrate
DJANGO_SETTINGS_MODULE=website.settings_dev SECRET_KEY=dev python3 manage.py seed_demo   # optional demo data
DJANGO_SETTINGS_MODULE=website.settings_dev SECRET_KEY=dev python3 manage.py runserver
```

`website/settings_dev.py` is the local profile: SQLite in `data/`, filesystem storage, console email.
Production keeps using `website/production.py` (Azure App Service sets `WEBSITE_HOSTNAME`).

## Tests

```
DJANGO_SETTINGS_MODULE=website.settings_dev SECRET_KEY=dev python3 manage.py test codeguru war
```

The suite covers the public pages, sign-up and login, group creation, invites (including the
three-member cap), leaving a group, profile deletion, the language switch (including open-redirect
protection), the center pages and both challenge types (upload, locking and permissions).

## Layout

- `codeguru/` — accounts, groups, centers, the message board and the submission site pages.
- `codeguru/static/codeguru/` — `app.css` (design system) and `app.js` (navigation, filters, motion).
- `war/` — challenges: wars (survivor uploads) and riddles (zip solutions).
- `locale/he/` — Hebrew translations.

## Legal
This project is licensed under the [MIT License](/LICENSE.md).

The repository was initially created from [idosharon/codeguru-website](https://github.com/idosharon/codeguru-website).
