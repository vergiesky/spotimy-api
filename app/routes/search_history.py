from uuid import UUID

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import SearchHistory
from app.routes.auth import token_required

search_history_bp = Blueprint("search_history", __name__)

MAX_SEARCH_HISTORY = 10


def _user_history(user):
    return (
        SearchHistory.query
        .filter_by(user_id=user.id)
        .order_by(SearchHistory.searched_at.desc(), SearchHistory.id.asc())
    )


def _history_response(user):
    return jsonify({
        "history": [item.to_dict() for item in _user_history(user).limit(MAX_SEARCH_HISTORY)]
    })


@search_history_bp.get("")
@token_required
def list_search_history(current_user):
    return _history_response(current_user), 200

@search_history_bp.post("")
@token_required
def add_search_history(current_user):
    data = request.get_json(silent=True) or {}
    query = data.get("query")

    if not isinstance(query, str) or not 1 <= len(query.strip()) <= 255:
        return jsonify({"error": "Query must contain 1-255 characters"}), 400

    query = query.strip()

    # Kata yang sudah ada dihapus dulu, supaya pindah ke urutan paling atas
    SearchHistory.query.filter(
        SearchHistory.user_id == current_user.id,
        db.func.lower(SearchHistory.query_text) == db.func.lower(query),
    ).delete(synchronize_session=False)

    db.session.add(SearchHistory(user_id=current_user.id, query_text=query))

    try:
        db.session.flush()

        for item in _user_history(current_user).offset(MAX_SEARCH_HISTORY).all():
            db.session.delete(item)

        db.session.commit()
    except IntegrityError:
        # Request lain dengan kata yang sama sudah tersimpan lebih dulu
        db.session.rollback()

    return _history_response(current_user), 200

@search_history_bp.delete("/<history_id>")
@token_required
def delete_search_history(current_user, history_id):
    try:
        history_uuid = UUID(history_id)
    except ValueError:
        return jsonify({"error": "Invalid search history id"}), 400

    item = SearchHistory.query.filter_by(
        id=history_uuid,
        user_id=current_user.id
    ).first()

    if not item:
        return jsonify({"error": "Search history not found"}), 404

    db.session.delete(item)
    db.session.commit()

    return _history_response(current_user), 200

@search_history_bp.delete("")
@token_required
def clear_search_history(current_user):
    SearchHistory.query.filter_by(user_id=current_user.id).delete(synchronize_session=False)
    db.session.commit()

    return _history_response(current_user), 200
