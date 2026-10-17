from flask import Blueprint, jsonify

eval_bp = Blueprint('evaluation', __name__)

@eval_bp.route('/api/evaluation/results', methods=['GET'])
def get_results():
    return jsonify({
        "answers": [
            {"player": "محمد", "score": 95},
            {"player": "أحمد", "score": 87}
        ]
    })