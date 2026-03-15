"""
Team Portfolio Website - Main Flask Application
"""
import os
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from werkzeug.utils import secure_filename
from jinja2 import TemplateNotFound

from config import (
    SECRET_KEY, DATABASE_PATH, UPLOAD_FOLDER,
    MAX_CONTENT_LENGTH, ALLOWED_IMAGE_EXTENSIONS, ALLOWED_VIDEO_EXTENSIONS
)
from backend.auth import hash_password, verify_password, login_required
from backend.models import (
    get_all_members, get_member_by_slug, get_member_by_id,
    create_member, update_member, delete_member, reorder_members,
    get_all_gallery_items, create_gallery_item, delete_gallery_item,
    get_all_milestones, create_milestone, update_milestone, delete_milestone,
    get_setting, set_setting, get_all_settings,
    get_admin_by_username, save_contact_submission
)
from backend.security import sanitize_string, sanitize_slug, validate_email, allowed_file, secure_filename_custom
from backend.email_service import send_contact_email

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH


@app.context_processor
def inject_settings():
    """Inject site settings into all templates."""
    from datetime import datetime
    try:
        return {'settings': get_all_settings(), 'now': datetime.utcnow}
    except Exception:
        return {'settings': {}, 'now': lambda: __import__('datetime').datetime.utcnow()}


# Ensure upload directories exist
(UPLOAD_FOLDER / 'profiles').mkdir(parents=True, exist_ok=True)
(UPLOAD_FOLDER / 'gallery').mkdir(parents=True, exist_ok=True)


def ensure_db():
    """Create or migrate database and ensure default admin exists."""
    from database.init_db import init_db, create_default_admin, migrate_db
    if not DATABASE_PATH.exists():
        init_db()
        create_default_admin()
    migrate_db()


# --- Public Routes ---
def _parse_member_json(m):
    """Parse JSON fields in member dict."""
    for key in ('achievements', 'projects', 'social_links'):
        if m.get(key) and isinstance(m[key], str):
            try:
                m[key] = json.loads(m[key])
            except (json.JSONDecodeError, TypeError):
                m[key] = [] if key != 'social_links' else {}
    return m


@app.route('/')
def index():
    members = [_parse_member_json(dict(m)) for m in get_all_members()]
    all_tags = set()
    for m in members:
        tags = []
        for p in (m.get('projects') or []):
            tags.extend(p.get('tags') or [])
        m['_tags'] = ','.join(set(tags))
        all_tags.update(tags)
    gallery = get_all_gallery_items()
    milestones = get_all_milestones()
    settings = get_all_settings()
    return render_template('index.html', members=members, gallery=gallery, milestones=milestones,
                          settings=settings, all_tags=sorted(all_tags))


@app.route('/profile/<slug>')
def profile_page(slug):
    member = get_member_by_slug(slug)
    if not member:
        return render_template('404.html'), 404
    member = _parse_member_json(dict(member))
    template_key = member.get('profile_template') or 'template_default'
    template_path = f"profiles/{template_key}.html"
    try:
        return render_template(template_path, member=member)
    except TemplateNotFound:
        return render_template("profiles/template_default.html", member=member)


@app.route('/api/contact', methods=['POST'])
def contact_submit():
    data = request.get_json() or request.form
    name = sanitize_string(data.get('name', ''), 100)
    email = sanitize_string(data.get('email', ''), 254)
    company = sanitize_string(data.get('company', ''), 100)
    message = sanitize_string(data.get('message', ''), 2000)

    if not name or not email or not message:
        return jsonify({'success': False, 'error': 'Name, email and message are required'}), 400
    if not validate_email(email):
        return jsonify({'success': False, 'error': 'Invalid email address'}), 400

    save_contact_submission({'name': name, 'email': email, 'company': company, 'message': message})
    ok, msg = send_contact_email(name, email, company, message)
    return jsonify({'success': True, 'email_sent': ok, 'message': msg})


# --- Admin Routes ---
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'GET':
        if session.get('admin_logged_in'):
            return redirect(url_for('admin_dashboard'))
        return render_template('admin/login.html')

    username = sanitize_string(request.form.get('username', ''), 50)
    password = request.form.get('password', '')
    if not username or not password:
        return render_template('admin/login.html', error='Username and password required')

    admin = get_admin_by_username(username)
    if not admin or not verify_password(admin['password_hash'], password):
        return render_template('admin/login.html', error='Invalid credentials')

    session['admin_logged_in'] = True
    session['admin_id'] = admin['id']
    next_url = request.args.get('next') or url_for('admin_dashboard')
    return redirect(next_url)


@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/admin')
@login_required
def admin_dashboard():
    return render_template('admin/dashboard.html')


# --- Admin API ---
@app.route('/admin/api/members', methods=['GET'])
@login_required
def api_members_list():
    members = get_all_members(active_only=False)
    for m in members:
        m['achievements'] = json.loads(m['achievements']) if isinstance(m['achievements'], str) else m['achievements']
        m['projects'] = json.loads(m['projects']) if isinstance(m['projects'], str) else m['projects']
        m['social_links'] = json.loads(m['social_links']) if isinstance(m['social_links'], str) else m['social_links']
    return jsonify(members)


@app.route('/admin/api/members', methods=['POST'])
@login_required
def api_member_create():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400

    slug = sanitize_slug(data.get('slug') or data.get('name', 'member'))
    member_data = {
        'slug': slug,
        'name': sanitize_string(data.get('name', ''), 100),
        'title': sanitize_string(data.get('title', ''), 100),
        'photo_path': data.get('photo_path', ''),
        'bio': sanitize_string(data.get('bio', ''), 1000),
        'achievements': data.get('achievements', []),
        'projects': data.get('projects', []),
        'social_links': data.get('social_links', {}),
        'profile_template': sanitize_string(
            data.get('profile_template') or 'template_default', 64
        ),
        'display_order': int(data.get('display_order', 0))
    }
    mid = create_member(member_data)
    return jsonify({'id': mid, 'slug': slug})


@app.route('/admin/api/members/<int:mid>', methods=['PUT'])
@login_required
def api_member_update(mid):
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400

    member_data = {
        'slug': sanitize_slug(data.get('slug', '')),
        'name': sanitize_string(data.get('name', ''), 100),
        'title': sanitize_string(data.get('title', ''), 100),
        'photo_path': data.get('photo_path', ''),
        'bio': sanitize_string(data.get('bio', ''), 1000),
        'achievements': data.get('achievements', []),
        'projects': data.get('projects', []),
        'social_links': data.get('social_links', {}),
        'profile_template': sanitize_string(
            data.get('profile_template') or 'template_default', 64
        ),
        'display_order': int(data.get('display_order', 0))
    }
    update_member(mid, member_data)
    return jsonify({'success': True})


@app.route('/admin/api/members/<int:mid>', methods=['DELETE'])
@login_required
def api_member_delete(mid):
    delete_member(mid)
    return jsonify({'success': True})


@app.route('/admin/api/members/reorder', methods=['POST'])
@login_required
def api_members_reorder():
    data = request.get_json()
    order = data.get('order', [])
    if order:
        reorder_members([int(x) for x in order])
    return jsonify({'success': True})


@app.route('/admin/api/upload/profile', methods=['POST'])
@login_required
def api_upload_profile():
    if 'file' not in request.files:
        return jsonify({'error': 'No file'}), 400
    f = request.files['file']
    if not f.filename:
        return jsonify({'error': 'No file selected'}), 400
    if not allowed_file(f.filename, ALLOWED_IMAGE_EXTENSIONS):
        return jsonify({'error': 'Invalid file type'}), 400

    fn = secure_filename_custom(f.filename)
    ext = fn.rsplit('.', 1)[1].lower()
    unique = f"profile_{request.form.get('member_id', 'new')}_{os.urandom(4).hex()}.{ext}"
    path = UPLOAD_FOLDER / 'profiles' / unique
    f.save(path)
    url = f"/static/uploads/profiles/{unique}"
    return jsonify({'url': url, 'path': url})


@app.route('/admin/api/upload/gallery', methods=['POST'])
@login_required
def api_upload_gallery():
    if 'file' not in request.files:
        return jsonify({'error': 'No file'}), 400
    f = request.files['file']
    if not f.filename:
        return jsonify({'error': 'No file selected'}), 400

    ext = f.filename.rsplit('.', 1)[1].lower() if '.' in f.filename else ''
    if ext in ALLOWED_IMAGE_EXTENSIONS:
        media_type = 'photo'
    elif ext in ALLOWED_VIDEO_EXTENSIONS:
        media_type = 'video'
    else:
        return jsonify({'error': 'Invalid file type (images or video only)'}), 400

    fn = secure_filename_custom(f.filename)
    unique = f"gallery_{os.urandom(6).hex()}.{ext}"
    path = UPLOAD_FOLDER / 'gallery' / unique
    f.save(path)
    url = f"/static/uploads/gallery/{unique}"

    data = request.form
    item_id = create_gallery_item({
        'media_type': media_type,
        'file_path': url,
        'thumbnail_path': url if media_type == 'photo' else '',
        'title': sanitize_string(data.get('title', ''), 200),
        'description': sanitize_string(data.get('description', ''), 500),
        'event_date': data.get('event_date', ''),
        'event_type': data.get('event_type', 'team_event'),
        'layout_template': sanitize_string(
            data.get('layout_template') or 'layout_default', 64
        ),
        'display_order': 0
    })
    return jsonify({'id': item_id, 'url': url})


@app.route('/admin/api/gallery', methods=['GET'])
@login_required
def api_gallery_list():
    """Get all gallery items for admin."""
    return jsonify(get_all_gallery_items())


@app.route('/admin/api/gallery/<int:item_id>', methods=['DELETE'])
@login_required
def api_gallery_delete(item_id):
    delete_gallery_item(item_id)
    return jsonify({'success': True})


@app.route('/admin/api/milestones', methods=['GET'])
@login_required
def api_milestones_list():
    return jsonify(get_all_milestones())


@app.route('/admin/api/milestones', methods=['POST'])
@login_required
def api_milestone_create():
    data = request.get_json()
    mid = create_milestone({
        'title': sanitize_string(data.get('title', ''), 200),
        'description': sanitize_string(data.get('description', ''), 500),
        'milestone_date': data.get('milestone_date', ''),
        'icon': data.get('icon', ''),
        'display_order': data.get('display_order', 0)
    })
    return jsonify({'id': mid})


@app.route('/admin/api/milestones/<int:mid>', methods=['PUT'])
@login_required
def api_milestone_update(mid):
    data = request.get_json()
    update_milestone(mid, {
        'title': sanitize_string(data.get('title', ''), 200),
        'description': sanitize_string(data.get('description', ''), 500),
        'milestone_date': data.get('milestone_date', ''),
        'icon': data.get('icon', ''),
        'display_order': data.get('display_order', 0)
    })
    return jsonify({'success': True})


@app.route('/admin/api/milestones/<int:mid>', methods=['DELETE'])
@login_required
def api_milestone_delete(mid):
    delete_milestone(mid)
    return jsonify({'success': True})


@app.route('/admin/api/settings', methods=['GET'])
@login_required
def api_settings_get():
    return jsonify(get_all_settings())


@app.route('/admin/api/settings', methods=['POST'])
@login_required
def api_settings_update():
    data = request.get_json()
    for k, v in data.items():
        set_setting(k, v)
    return jsonify({'success': True})


# --- 404 ---
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


if __name__ == '__main__':
    ensure_db()
    app.run(debug=True, port=5000)
