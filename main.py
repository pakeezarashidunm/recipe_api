import json
import sqlite3
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# needed this so the HTML frontend can actually talk to the API
# without it the browser blocks the requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# just a sanity check endpoint to make sure the server is running
@app.get("/")
def home():
    return {"message": "Recipe API is running!"}

# converts a db row into a dict we can return as JSON
# nutrients gets parsed back from text since we stored it as a string
def format_recipe(row):
    return {
        "id":          row[0],
        "cuisine":     row[1],
        "title":       row[2],
        "rating":      row[3],
        "prep_time":   row[4],
        "cook_time":   row[5],
        "total_time":  row[6],
        "description": row[7],
        "nutrients":   json.loads(row[8] or "{}"),
        "serves":      row[9],
        "calories":    row[10]
    }

@app.get("/api/recipes/search")
def search_recipes(
    title:      str = None,
    cuisine:    str = None,
    rating:     str = None,
    total_time: str = None,
    calories:   str = None,
):
    # WHERE 1=1 is a trick so we can keep appending AND filters
    # without worrying about whether its the first condition or not
    query = "SELECT * FROM recipes WHERE 1=1"
    params = []

    if title:
        query += " AND title LIKE ?"
        params.append(f"%{title}%")

    if cuisine:
        query += " AND cuisine LIKE ?"
        params.append(f"%{cuisine}%")

    # for rating, total_time, calories we need to handle operators
    # like >= or <= so we can't just do a simple equals check
    if rating:
        op, val = parse_operator(rating)
        query += f" AND rating {op} ?"
        params.append(float(val))

    if total_time:
        op, val = parse_operator(total_time)
        query += f" AND total_time {op} ?"
        params.append(float(val))

    if calories:
        op, val = parse_operator(calories)
        query += f" AND calories {op} ?"
        params.append(float(val))

    conn = sqlite3.connect("recipes.db")
    cursor = conn.cursor()
    rows = cursor.execute(query, params).fetchall()
    conn.close()

    return {"data": [format_recipe(row) for row in rows]}

# splits something like ">=4.5" into (">=" , "4.5")
# had to make sure >= and <= are checked before > and < otherwise
# ">=4.5" would match ">" and leave "=4.5" which breaks everything
def parse_operator(value: str):
    for op in [">=", "<=", ">", "<", "="]:
        if value.startswith(op):
            return op, value[len(op):]
    return "=", value

@app.get("/api/recipes")
def get_recipes(page: int = 1, limit: int = 15):

    # offset tells the db how many rows to skip
    # e.g page 2 with limit 15 skips the first 15
    offset = (page - 1) * limit

    conn = sqlite3.connect("recipes.db")
    cursor = conn.cursor()

    total = cursor.execute("SELECT COUNT(*) FROM recipes").fetchone()[0]

    rows = cursor.execute("""
        SELECT * FROM recipes
        ORDER BY rating DESC
        LIMIT ? OFFSET ?
    """, (limit, offset)).fetchall()

    conn.close()

    return {
        "page":  page,
        "limit": limit,
        "total": total,
        "data":  [format_recipe(row) for row in rows]
    }