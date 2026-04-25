from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import os

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from pymongo import DESCENDING, MongoClient
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
DATABASE_NAME = os.getenv("MONGO_DB_NAME", "registrationDB")
COLLECTION_NAME = os.getenv("MONGO_COLLECTION_NAME", "users")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@hackathon.local")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}

client = MongoClient(MONGO_URI)
db = client[DATABASE_NAME]
collection = db[COLLECTION_NAME]


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_required_field(field_name, label):
    value = request.form.get(field_name, "").strip()
    if not value:
        raise ValueError(f"{label} is required.")
    return value


def get_team_size():
    raw_value = request.form.get("team_size", "").strip() or request.form.get("member_count", "").strip()
    if not raw_value:
        raise ValueError("Please select the total team size.")

    try:
        team_size = int(raw_value)
    except ValueError as exc:
        raise ValueError("Selected team size is invalid.") from exc

    if team_size < 2 or team_size > 4:
        raise ValueError("Please select between 2 and 4 total members.")

    return team_size


def save_resume(file_storage, participant_key):
    if file_storage is None or not file_storage.filename:
        raise ValueError("Every participant must upload a resume.")

    original_name = secure_filename(file_storage.filename)
    if not original_name:
        raise ValueError("One of the uploaded resume filenames is invalid.")

    if not allowed_file(original_name):
        raise ValueError("Resume must be in PDF, DOC, or DOCX format.")

    stored_name = f"{participant_key}_{uuid4().hex}_{original_name}"
    saved_path = UPLOAD_FOLDER / stored_name
    file_storage.save(saved_path)

    return {
        "original_name": original_name,
        "stored_name": stored_name,
        "content_type": file_storage.mimetype,
        "size_bytes": saved_path.stat().st_size,
        "path": str(saved_path),
        "url": f"/uploads/{stored_name}",
    }


def build_participant(name, uid, stream, resume):
    return {
        "name": name,
        "uid": uid,
        "stream": stream,
        "resume": resume,
    }


def serialize_registration(document):
    item = dict(document)
    item["_id"] = str(item["_id"])

    created_at = item.get("created_at")
    if isinstance(created_at, datetime):
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        item["created_at"] = created_at.astimezone(timezone.utc).isoformat()

    if "project_title" not in item and "idea" in item:
        item["project_title"] = item["idea"]

    return item


@app.route("/", methods=["GET"])
def home():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/admin.html", methods=["GET"])
def admin_page():
    return send_from_directory(BASE_DIR, "admin.html")


@app.route("/admin_login.html", methods=["GET"])
def admin_login_page():
    return send_from_directory(BASE_DIR, "admin_login.html")


@app.route("/uploads/<path:filename>", methods=["GET"])
def get_uploaded_resume(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)


@app.route("/register", methods=["POST"])
def register():
    try:
        team_name = get_required_field("team_name", "Team name")
        project_title = get_required_field("project_title", "Project title")
        team_size = get_team_size()

        leader_name = get_required_field("leader_name", "Leader name")
        leader_uid = get_required_field("leader_uid", "Leader UID")
        leader_stream = get_required_field("leader_stream", "Leader stream")
        leader_resume = save_resume(request.files.get("leader_resume"), "leader")

        member_names = [value.strip() for value in request.form.getlist("member_name[]")]
        member_uids = [value.strip() for value in request.form.getlist("member_uid[]")]
        member_streams = [value.strip() for value in request.form.getlist("member_stream[]")]
        member_resumes = request.files.getlist("member_resume[]")

        if not (len(member_names) == len(member_uids) == len(member_streams) == len(member_resumes)):
            raise ValueError("Member details are incomplete. Please review the team member fields.")

        expected_other_members = team_size - 1
        if len(member_names) != expected_other_members:
            raise ValueError("Selected team size does not match the entered participant details.")

        if any(not name for name in member_names):
            raise ValueError("Each member name is required.")

        if any(not uid for uid in member_uids):
            raise ValueError("Each member UID is required.")

        if any(not stream for stream in member_streams):
            raise ValueError("Each member stream is required.")

        total_participants = team_size

        all_uids = [leader_uid] + member_uids
        if len({uid.lower() for uid in all_uids}) != len(all_uids):
            raise ValueError("Each participant must have a unique UID.")

        members = []
        for index, (name, uid, stream, resume_file) in enumerate(
            zip(member_names, member_uids, member_streams, member_resumes),
            start=2,
        ):
            resume = save_resume(resume_file, f"member_{index}")
            members.append(build_participant(name, uid, stream, resume))

        document = {
            "team_name": team_name,
            "project_title": project_title,
            "idea": project_title,
            "leader": build_participant(leader_name, leader_uid, leader_stream, leader_resume),
            "members": members,
            "member_count": len(members),
            "team_size": total_participants,
            "created_at": datetime.now(timezone.utc),
        }

        result = collection.insert_one(document)

        return jsonify(
            {
                "message": "Registration submitted successfully.",
                "registration_id": str(result.inserted_id),
            }
        ), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return (
            jsonify(
                {
                    "error": "Unable to save registration. Please confirm MongoDB Compass is connected to the local MongoDB server.",
                    "details": str(exc),
                }
            ),
            500,
        )


@app.route("/teams", methods=["GET"])
def get_teams():
    registrations = collection.find().sort("created_at", DESCENDING)
    return jsonify([serialize_registration(item) for item in registrations])


@app.route("/admin/login", methods=["POST"])
def admin_login():
    payload = request.get_json(silent=True) or {}
    email = str(payload.get("email", "")).strip()
    password = str(payload.get("password", ""))

    if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
        return jsonify({"token": "demo-admin-token"})

    return jsonify({"error": "Invalid admin credentials."}), 401


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
