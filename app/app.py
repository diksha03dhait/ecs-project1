
from flask import Flask, jsonify, request
import os
import socket
import time
import hashlib

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

# Sample employee data
employees = [
    {
        "id": 101,
        "name": "Rahul",
        "department": "DevOps",
        "salary": 60000
    },
    {
        "id": 102,
        "name": "Priya",
        "department": "Cloud",
        "salary": 70000
    },
    {
        "id": 103,
        "name": "Amit",
        "department": "Platform Engineering",
        "salary": 80000
    }
]


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "application": "Employee Management API",
        "status": "running",
        "version": APP_VERSION,
        "environment": ENVIRONMENT
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy"
    }), 200


@app.route("/version", methods=["GET"])
def version():
    return jsonify({
        "version": APP_VERSION,
        "hostname": socket.gethostname()
    })


@app.route("/api/employees", methods=["GET"])
def get_employees():
    return jsonify({
        "count": len(employees),
        "employees": employees,
        "hostname": socket.gethostname()
    })


@app.route("/api/employees/<int:employee_id>", methods=["GET"])
def get_employee(employee_id):
    for employee in employees:
        if employee["id"] == employee_id:
            return jsonify(employee), 200

    return jsonify({
        "error": "Employee not found",
        "employee_id": employee_id
    }), 404


# Temporary secured CPU load test endpoint
@app.route("/cpu-test", methods=["GET"])
def cpu_test():
    expected_token = os.getenv("CPU_TEST_TOKEN")
    supplied_token = request.headers.get("X-Load-Test-Token")

    if not expected_token or supplied_token != expected_token:
        return jsonify({"error": "Unauthorized"}), 401

    end_time = time.monotonic() + 2
    result = 0
    iterations = 0

    while time.monotonic() < end_time:
        result ^= int(
            hashlib.sha256(str(iterations).encode()).hexdigest(),
            16
        )
        iterations += 1

    return jsonify({
        "message": "CPU test completed",
        "iterations": iterations,
        "hostname": socket.gethostname()
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
