from flask import Flask, jsonify, render_template
# Flask application for the VeridantAI intern profile project
app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/profile")
def profile():
    return jsonify({
        "name": "Tipu Swarnkar",
        "college": "Samrat Ashok Rajkiya Engineering College (SAREC), Mirzapur",
        "skills": [
            "HTML",
            "CSS",
            "JavaScript",
            "React.js",
            "Node.js",
            "Express.js",
            "MongoDB",
            "Git",
            "GitHub"
        ]
    })


if __name__ == "__main__":
    app.run(debug=True)