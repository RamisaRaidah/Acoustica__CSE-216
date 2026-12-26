from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from user_service.services import notifications

notifications_bp = Blueprint("notifications", __name__)

@notifications_bp.get("/api/notifications")
@jwt_required()
def get_notifications_route():
    user_id = get_jwt_identity()
    result = notifications.get_notifications(user_id)
    unread = notifications.get_unread_count(user_id)
    return jsonify({
        "notifications": result,
        "unread_count": unread
    }), 200

@notifications_bp.post("/api/notifications/mark-read")
@jwt_required()
def mark_read_route():
    user_id = get_jwt_identity()
    notifications.mark_all_read(user_id)
    return jsonify({"message": "Marked as read"}), 200
