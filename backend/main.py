from flask import Flask, request, jsonify  # ✅ Fix: add `request`
import os

app = Flask(__name__)

# Configuration: folder for raw uploads (not used yet)
UPLOAD_FOLDER = os.path.expanduser("~/My Drive/Health/HealthDataUploads")

@app.route("/")
def home():
    return "Health Sync SaaS is running."

@app.route("/upload-records", methods=["POST"])
def upload_records():
    try:
        data = request.get_json(force=True)  # ✅ Explicit parsing
        records = data.get("records", [])
        print(f"✅ Received {len(records)} records.")

        # Optional: Save to file, DB, etc.

        return jsonify({"status": "success", "received": len(records)})
    except Exception as e:
        print(f"❌ Error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 400

if __name__ == "__main__":
    print("🚀 Launching Flask server...")
    app.run(debug=True)
