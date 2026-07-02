import pandas as pd
from flask import Flask, render_template, request
import os
import webbrowser

app = Flask(__name__)

# Load dataset
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(BASE_DIR, "dataset.csv")

data = pd.read_csv(file_path)

# Convert keywords to lowercase
data["keyword"] = data["keyword"].str.lower()

# Function
def get_score_and_suggestion(text, category):

    score = 0
    suggestions = []
    available_keywords = []

    # All keywords of same category
    category_words = data[
        data["category"] == category
    ]["keyword"].tolist()

    # Empty input
    if not text.strip():

        available_keywords = category_words

        return score, suggestions, available_keywords

    # Split words
    words = [w.strip().lower() for w in text.split(",")]

    for w in words:

        result = data[
            (data["keyword"] == w) &
            (data["category"] == category)
        ]

        # Correct keyword
        if not result.empty:

            score += int(result["weight"].values[0])

            suggestions.append(
                result["suggestion"].values[0]
            )

        # Wrong keyword
        else:

            available_keywords = category_words

    return score, suggestions, available_keywords


# Home Page
@app.route("/")
def home():
    return render_template("form.html")


# Analyze
@app.route("/analyze", methods=["POST"])
def analyze():

    strength = request.form["strength"]
    weakness = request.form["weakness"]
    opportunity = request.form["opportunity"]
    threat = request.form["threat"]

    # Get scores and suggestions
    s, s_sugg, s_keys = get_score_and_suggestion(
        strength,
        "strength"
    )

    w, w_sugg, w_keys = get_score_and_suggestion(
        weakness,
        "weakness"
    )

    o, o_sugg, o_keys = get_score_and_suggestion(
        opportunity,
        "opportunity"
    )

    t, t_sugg, t_keys = get_score_and_suggestion(
        threat,
        "threat"
    )

    # Final scores
    growth = s + o
    risk = w + t

    # Result page
    return render_template(
        "result.html",

        strength=strength,
        weakness=weakness,
        opportunity=opportunity,
        threat=threat,

        growth=growth, 
        risk=risk,

        suggestions=s_sugg + w_sugg + o_sugg + t_sugg,

        strength_keys=s_keys,
        weakness_keys=w_keys,
        opportunity_keys=o_keys,
        threat_keys=t_keys
    )


# Run App
if __name__ == "__main__":
    webbrowser.open("http://127.0.0.1:5000")
    app.run(debug=True)