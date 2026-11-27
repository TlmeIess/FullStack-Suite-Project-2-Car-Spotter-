import os

import requests
from flask import Flask, abort, redirect, render_template, request, url_for
from werkzeug.exceptions import HTTPException


app = Flask(__name__)
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
REQUEST_TIMEOUT = 5


def api_request(method, path, **kwargs):
    try:
        response = requests.request(
            method,
            f"{API_BASE_URL}{path}",
            timeout=REQUEST_TIMEOUT,
            **kwargs,
        )
    except requests.ConnectionError:
        abort(502, description="Could not connect to the API. Is it running?")
    except requests.Timeout:
        abort(504, description="The API request timed out. Please try again.")
    return response


def require_success(response):
    if response.status_code == 404:
        abort(404, description="Sighting not found.")
    if not response.ok:
        abort(502, description=f"The API returned HTTP {response.status_code}.")
    return response


@app.errorhandler(HTTPException)
def handle_http_error(error):
    return render_template(
        "error.html",
        title=error.name,
        message=error.description,
    ), error.code


@app.get("/")
def index():
    response = require_success(api_request("GET", "/sightings"))
    return render_template("index.html", sightings=response.json())


def form_data():
    return {
        "make": request.form.get("make", ""),
        "model": request.form.get("model", ""),
        "year": request.form.get("year", ""),
        "color": request.form.get("color", ""),
        "location": request.form.get("location", ""),
        "date_spotted": request.form.get("date_spotted", ""),
        "notes": request.form.get("notes", ""),
    }


def validation_errors(response):
    details = response.json().get("detail", [])
    return [item.get("msg", "Invalid value.") for item in details]


@app.route("/sightings/new", methods=["GET", "POST"])
def create_sighting():
    if request.method == "GET":
        return render_template("edit.html", sighting=None, errors=[])

    data = form_data()
    response = api_request("POST", "/sightings", json=data)
    if response.status_code == 422:
        return render_template(
            "edit.html",
            sighting=data,
            errors=validation_errors(response),
        ), 422
    require_success(response)
    return redirect(url_for("record_details", sighting_id=response.json()["id"]))


@app.get("/sightings/<int:sighting_id>")
def record_details(sighting_id):
    response = require_success(api_request("GET", f"/sightings/{sighting_id}"))
    return render_template("details.html", sighting=response.json())


@app.route("/sightings/<int:sighting_id>/edit", methods=["GET", "POST"])
def edit_sighting(sighting_id):
    if request.method == "GET":
        response = require_success(api_request("GET", f"/sightings/{sighting_id}"))
        return render_template("edit.html", sighting=response.json(), errors=[])

    data = form_data()
    response = api_request("PUT", f"/sightings/{sighting_id}", json=data)
    if response.status_code == 422:
        data["id"] = sighting_id
        return render_template(
            "edit.html",
            sighting=data,
            errors=validation_errors(response),
        ), 422
    require_success(response)
    return redirect(url_for("record_details", sighting_id=sighting_id))


@app.post("/sightings/<int:sighting_id>/delete")
def delete_sighting(sighting_id):
    response = api_request("DELETE", f"/sightings/{sighting_id}")
    require_success(response)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
