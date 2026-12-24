# Deploying the blog

This folder is ready to deploy, but **it has not been deployed**. Gunicorn and PostgreSQL have not been tried with it
either, so treat the first deployment as a test.

## Run it locally

From the `Day71` folder:

```
pip install -r requirements.txt
python Day71.py
```

Open http://127.0.0.1:5000. No settings are needed, and the posts are kept in the SQLite file `instance/blog.db`.

Gunicorn does not run on Windows. The command above uses Flask's own server, which is for development only.

## Settings

The blog reads these environment variables. Never commit their values.

| Variable           | Development                        | Production                                  |
|--------------------|------------------------------------|---------------------------------------------|
| `APP_ENVIRONMENT`  | Optional, `development` by default | `production`                                |
| `FLASK_SECRET_KEY` | Optional, random at every start    | Required, a long random value               |
| `DATABASE_URL`     | Optional, SQLite by default        | Required, the address of the database       |

- In production, the blog refuses to start without `FLASK_SECRET_KEY` and `DATABASE_URL`.
- To make a secret key, run `python -c "import secrets; print(secrets.token_hex(32))"`.
- Addresses that start with `postgres://` are changed to `postgresql://` automatically.
- In production, the login cookie is sent over HTTPS only, and the blog expects exactly one proxy in front of it.

## Deploy to Render

1. Push the repository to GitHub and sign in to [Render](https://render.com) with an account that can read it.
2. Choose **New > Blueprint**, select the repository and set the Blueprint path to `Day71/render.yaml`.
3. Check the plan and apply it. The file creates a free web service and a free PostgreSQL database, generates the
   secret key and connects the two.
4. When the service is live, open `/health` on its address. It should show `{"status":"ok"}`.
5. **Register your own account straight away.** The first account to register becomes the admin, whoever it belongs to.
   If someone else gets there first, delete the database and create it again.

To set up another host by hand, use the `Day71` folder as the root, set the variables above, and use these commands:

```
pip install -r requirements.txt
gunicorn --workers 1 --threads 4 --bind 0.0.0.0:$PORT Day71:app
```

## Limits of the free plans

- Render's free web service sleeps after 15 minutes without visitors, so the next visit takes longer to load.
- Render's free PostgreSQL database expires after 30 days, and the posts go with it unless you upgrade or export them.
- [Neon](https://neon.tech) is an alternative with a free PostgreSQL plan that does not expire after 30 days. To use
  it, delete the `databases` section of `render.yaml`, replace `fromDatabase` and the two lines below it with
  `sync: false`, and paste Neon's connection string when Render asks for `DATABASE_URL`.

Plans change, so check the current limits before relying on them.
