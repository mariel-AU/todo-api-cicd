"""HTTP layer: receives requests, calls the service, returns JSON."""
from flask import Flask, jsonify, request

from app import config
from app.service import TaskNotFound, TaskService, ValidationError


def read_json():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("request body must be a JSON object")
    return data


def create_app():
    app = Flask(__name__)
    service = TaskService()

    @app.get("/")
    def home():
        return jsonify(message="To-Do List API v2", endpoints=["/health", "/tasks"])

    @app.get("/health")
    def health():
        return jsonify(status="ok", version=config.APP_VERSION)

    @app.get("/tasks")
    def list_tasks():
        return jsonify(service.list_tasks())

    @app.post("/tasks")
    def create_task():
        return jsonify(service.create(read_json().get("title"))), 201

    @app.get("/tasks/<int:task_id>")
    def get_task(task_id):
        return jsonify(service.get(task_id))

    @app.patch("/tasks/<int:task_id>")
    def update_task(task_id):
        return jsonify(service.update(task_id, read_json()))

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id):
        service.delete(task_id)
        return "", 204

    @app.errorhandler(ValidationError)
    def bad_request(error):
        return jsonify(error=str(error)), 400

    @app.errorhandler(TaskNotFound)
    def not_found(error):
        return jsonify(error=str(error)), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(port=config.PORT)
