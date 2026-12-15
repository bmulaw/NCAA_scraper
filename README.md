# NCAA March Madness Stats Scrapper (ESPN)

### pre-reqs:

1. install **docker**
2. install **mongodb**

### instructions:

1. create a `.env` file in root directory with your mongodb credentials (optional)
2. run `docker compose build`
3. run `docker compose run --rm scraper 2026 2025`

- _replace the years at the end with the years you prefer (except 2020 due to canceled March Madness from COVID-19)._

### results:

You would get a collection of scrapped stats from ESPN NCAA (ex. https://www.espn.com/mens-college-basketball/team/stats/_/id/41).

You can create a dashboard similar to this: https://public.tableau.com/app/profile/bmulaw/viz/march_madness_2026/Dashboard1.
