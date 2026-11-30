"""In-app endpoint for the durable inject-board export (white team only).

Exposes the same serialization core as ``bin/export_injects.py`` and the
standalone export: GET ``/api/admin/injects/export?format=json|csv|md`` (alias
``markdown``). No caching decorator -- it must always reflect the current board
state so the artifact is a faithful snapshot at export time.
"""

from datetime import datetime

from flask import Response, jsonify, request
from flask_login import current_user, login_required

from scoring_engine.export_injects import board_to_csv, board_to_json, board_to_markdown, build_board, normalize_format

from . import mod

_MIME = {"json": "application/json", "md": "text/markdown", "csv": "text/csv"}
_EXT = {"json": "json", "md": "md", "csv": "csv"}


@mod.route("/api/admin/injects/export")
@login_required
def admin_export_injects():
    """Serialize and return the entire inject board as a downloadable file."""
    if not current_user.is_white_team:
        return {"status": "Unauthorized"}, 403

    fmt = normalize_format(request.args.get("format", "json"))
    if fmt is None:
        return jsonify({"status": "Invalid format", "message": "format must be one of json, md, csv (or markdown)"}), 400

    board = build_board()
    if fmt == "json":
        body = board_to_json(board)
    elif fmt == "csv":
        body = board_to_csv(board)
    else:
        body = board_to_markdown(board)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"injects_board_{stamp}.{_EXT[fmt]}"
    response = Response(body, mimetype=_MIME[fmt])
    response.headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response
