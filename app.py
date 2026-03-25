from flask import Flask, render_template, request, jsonify
from solver import solve
from explainer import explain

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/solve", methods=["POST"])
def solve_route():
    data   = request.get_json()
    puzzle = data.get("puzzle", "").strip()

    if not puzzle:
        return jsonify({"error": "Please enter a puzzle."}), 400

    result, error = solve(puzzle)

    if error:
        return jsonify({"error": error}), 200

    steps = explain(result)

    return jsonify({
        "mapping": result["mapping"],
        "nums":    result["nums"],
        "words":   result["words"],
        "steps":   steps,
    })


if __name__ == "__main__":
    app.run(debug=True)
