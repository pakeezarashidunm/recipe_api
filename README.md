# Recipe Data Collection and API Development

Built using FastAPI, SQLite and a bit of vanilla JS for the frontend. The idea is pretty straightforward - take a JSON file full of recipes, dump them into a database, and build an API so you can actually query the data. I also built a small frontend to make it easier to browse everything.

## Files

```
recipe-api/
├── database_setup.py     # run this first to create the db and table
├── load_data.py          # reads the JSON and inserts everything into the db
├── main.py               # the actual API (2 endpoints)
├── index.html            # frontend
└── US_recipes_null.json  # the recipe data
```

## How to run it

First install the dependencies:
```bash
pip install fastapi uvicorn
```

Then run these in order:

**Step 1** - create the database:
```bash
python3 database_setup.py
```

**Step 2** - load the data (takes a few seconds, theres 8451 recipes):
```bash
python3 load_data.py
```

**Step 3** - start the server:
```bash
python3 -m uvicorn main:app --reload
```

API will be running at `http://127.0.0.1:8000`

**Step 4** - open index.html in your browser

Note: the server needs to be running for the frontend to work.

---

## API

### GET /api/recipes

Gets all recipes, sorted by rating (highest first). Supports pagination.

params:
- `page` - which page you want (default 1)
- `limit` - how many per page (default 10)

example:
```
GET /api/recipes?page=1&limit=10
```

response looks like:
```json
{
  "page": 1,
  "limit": 10,
  "total": 8451,
  "data": [
    {
      "id": 1,
      "title": "Sweet Potato Pie",
      "cuisine": "Southern Recipes",
      "rating": 4.8,
      "prep_time": 15,
      "cook_time": 100,
      "total_time": 115,
      "description": "Shared from a Southern recipe...",
      "nutrients": {
        "calories": "389 kcal",
        "carbohydrateContent": "48 g",
        "cholesterolContent": "78 mg",
        "fiberContent": "3 g",
        "proteinContent": "5 g",
        "saturatedFatContent": "10 g",
        "sodiumContent": "254 mg",
        "sugarContent": "28 g",
        "fatContent": "21 g"
      },
      "serves": "8 servings"
    }
  ]
}
```

---

### GET /api/recipes/search

Search/filter recipes. All paramameters are optional, you can combine them however you want.

Parameters:
- `title` - searches by title, partial match so "pie" will match "Sweet Potato Pie"
- `cuisine` - filters by cuisine, also partial match
- `rating` - supports >=, <=, >, <, = e.g. `rating=>=4.5`
- `total_time` - same as rating, e.g. `total_time=<=30`
- `calories` - same, e.g. `calories=<=400`

example:
```
GET /api/recipes/search?title=pie&rating=>=4.5&calories=<=400
```

response:
```json
{
  "data": [
    {
      "id": 1,
      "title": "Sweet Potato Pie",
      "cuisine": "Southern Recipes",
      "rating": 4.8,
      "prep_time": 15,
      "cook_time": 100,
      "total_time": 115,
      "description": "Shared from a Southern recipe...",
      "nutrients": {
        "calories": "389 kcal",
        "carbohydrateContent": "48 g",
        "cholesterolContent": "78 mg",
        "fiberContent": "3 g",
        "proteinContent": "5 g",
        "saturatedFatContent": "10 g",
        "sodiumContent": "254 mg",
        "sugarContent": "28 g",
        "fatContent": "21 g"
      },
      "serves": "8 servings"
    }
  ]
}
```

you can also test both endpoints interactively at `http://127.0.0.1:8000/docs` - FastAPI generates a test page automatically which is pretty useful.

---

## Frontend

- table showing all recipes with title, cuisine, star rating, total time and serves
- clicking a row opens a drawer on the right with the full recipe details
- the total time section has an expand button that shows the cook and prep time breakdown
- nutrition info is shown in a small table inside the drawer
- there are filter inputs at the top for title, cuisine, rating, calories and total time
- pagination with a dropdown to control how many results show per page (15, 25 or 50)
- shows a message if no results match the search
- shows a message if the server isn't running