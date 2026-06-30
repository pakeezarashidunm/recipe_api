import sqlite3
import json

# some recipes have "NaN" or invalid values instead of actual numbers
# this just converts those to None so the db stores NULL instead of crashing
def clean_number(value):
    if value is None:
        return None
    try:
        num = float(value)
        if num != num:  # NaN is the only value that isn't equal to itself
            return None
        return num
    except:
        return None

def load_recipes():
    with open("US_recipes_null.json") as f:
        data = json.load(f)

    conn = sqlite3.connect("recipes.db")
    cursor = conn.cursor()

    for key, recipe in data.items():
        nutrients = recipe.get("nutrients", {})

        cursor.execute("""
            INSERT INTO recipes
            (cuisine, title, rating, prep_time, cook_time,
             total_time, description, nutrients, serves, calories)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            recipe.get("cuisine"),
            recipe.get("title"),
            clean_number(recipe.get("rating")),
            clean_number(recipe.get("prep_time")),
            clean_number(recipe.get("cook_time")),
            clean_number(recipe.get("total_time")),
            recipe.get("description"),
            json.dumps(nutrients),
            recipe.get("serves"),
            extract_calories(nutrients),
        ))

    conn.commit()
    conn.close()
    print("Done! All recipes saved.")

# calories is stored as "389 kcal" in the JSON so we need to
# pull out just the number before storing it
def extract_calories(nutrients):
    if not nutrients:
        return None
    cal = nutrients.get("calories")
    if not cal:
        return None
    number = cal.split(" ")[0]
    return clean_number(number)

load_recipes()