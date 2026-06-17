from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash
from flask_login import login_required, current_user
from app.models import db, Project, User, Like, Bookmark, Notification

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    search_query = request.args.get('q', '').strip()
    tag_filter = request.args.get('tag', '').strip()
    sort_by = request.args.get('sort', 'latest')  # 'latest' or 'popular'
    
    query = Project.query
    
    # Apply search filter
    if search_query:
        query = query.filter(
            (Project.title.like(f"%{search_query}%")) |
            (Project.tagline.like(f"%{search_query}%")) |
            (Project.description.like(f"%{search_query}%")) |
            (Project.tags.like(f"%{search_query}%"))
        )
        
    # Apply tag filter
    if tag_filter:
        query = query.filter(Project.tags.like(f"%{tag_filter}%"))
        
    # Apply sorting
    if sort_by == 'popular':
        # Join with Like and order by count of likes
        query = query.outerjoin(Like).group_by(Project.id).order_by(db.func.count(Like.id).desc(), Project.created_at.desc())
    else:
        # Default: latest
        query = query.order_by(Project.created_at.desc())
        
    projects = query.all()
    
    # Collect all unique tags for the sidebar filter
    all_projects = Project.query.all()
    tag_set = set()
    for proj in all_projects:
        for tag in proj.tag_list:
            if tag:
                tag_set.add(tag)
                
    return render_template(
        'index.html',
        projects=projects,
        tags=sorted(list(tag_set)),
        current_sort=sort_by,
        current_tag=tag_filter,
        search_query=search_query
    )


@main_bp.route('/dashboard')
@login_required
def dashboard():
    # User's own projects
    my_projects = Project.query.filter_by(user_id=current_user.id).order_by(Project.created_at.desc()).all()
    
    # User's bookmarked projects
    bookmarked_projects = Project.query.join(Bookmark).filter(Bookmark.user_id == current_user.id).order_by(Bookmark.created_at.desc()).all()
    
    return render_template(
        'dashboard.html',
        my_projects=my_projects,
        bookmarked_projects=bookmarked_projects
    )


@main_bp.route('/student/<string:username>')
def student_profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    projects = Project.query.filter_by(user_id=user.id).order_by(Project.created_at.desc()).all()
    return render_template('profile.html', student=user, projects=projects)


# ==========================================
# New Routes: About Developer & Notifications
# ==========================================

@main_bp.route('/about')
def about():
    # Developer details are statically rendered in the template as requested
    return render_template('about.html')


@main_bp.route('/notifications')
@login_required
def notifications_list():
    notifs = current_user.notifications.order_by(Notification.created_at.desc()).all()
    return render_template('notifications.html', notifications=notifs)


@main_bp.route('/notifications/read/<int:notification_id>', methods=['POST'])
@login_required
def mark_notification_read(notification_id):
    notif = Notification.query.get_or_404(notification_id)
    
    if notif.user_id != current_user.id:
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
    notif.is_read = True
    try:
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        print(f"Error marking notification read: {e}")
        return jsonify({'success': False, 'error': 'Database error'}), 500


@main_bp.route('/notifications/read-all', methods=['POST'])
@login_required
def mark_all_notifications_read():
    unread_notifs = current_user.notifications.filter_by(is_read=False).all()
    
    for notif in unread_notifs:
        notif.is_read = True
        
    try:
        db.session.commit()
        flash('All notifications marked as read.', 'success')
    except Exception as e:
        db.session.rollback()
        print(f"Error marking all notifications read: {e}")
        flash('An error occurred. Please try again.', 'danger')
        
    return redirect(url_for('main.notifications_list'))
