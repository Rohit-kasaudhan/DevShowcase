from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models import db, User, HelpRequest, HelpReply, ChatMessage, Notification

community_bp = Blueprint('community', __name__)

# ==========================================
# 1. Community Help and Guidance Hub
# ==========================================

HELP_CATEGORIES = ["Frontend", "Backend", "AI/ML", "Database", "CLI/DevOps", "Mobile", "UI/UX", "General"]

@community_bp.route('/community/help')
def help_index():
    search_query = request.args.get('q', '').strip()
    category_filter = request.args.get('category', '').strip()
    
    query = HelpRequest.query
    
    if search_query:
        query = query.filter(
            (HelpRequest.title.like(f"%{search_query}%")) |
            (HelpRequest.content.like(f"%{search_query}%"))
        )
        
    if category_filter and category_filter in HELP_CATEGORIES:
        query = query.filter(HelpRequest.category == category_filter)
        
    help_requests = query.order_by(HelpRequest.created_at.desc()).all()
    
    return render_template(
        'community/help_index.html',
        help_requests=help_requests,
        categories=HELP_CATEGORIES,
        current_category=category_filter,
        search_query=search_query
    )


@community_bp.route('/community/help/new', methods=['GET', 'POST'])
@login_required
def create_help_request():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        content = request.form.get('content', '').strip()
        
        if not title or not category or not content:
            flash('Title, category, and description are required.', 'danger')
            return render_template('community/create_help.html', categories=HELP_CATEGORIES)
            
        if category not in HELP_CATEGORIES:
            flash('Invalid category selected.', 'danger')
            return render_template('community/create_help.html', categories=HELP_CATEGORIES)
            
        new_request = HelpRequest(
            title=title,
            category=category,
            content=content,
            user_id=current_user.id
        )
        
        try:
            db.session.add(new_request)
            db.session.commit()
            flash('Help request posted successfully!', 'success')
            return redirect(url_for('community.view_help_request', request_id=new_request.id))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred. Please try again.', 'danger')
            print(f"Error creating help request: {e}")
            
    return render_template('community/create_help.html', categories=HELP_CATEGORIES)


@community_bp.route('/community/help/<int:request_id>')
def view_help_request(request_id):
    help_request = HelpRequest.query.get_or_404(request_id)
    
    # Fetch all replies, sorting them to build a simple threaded tree in Jinja or Python
    replies = help_request.replies.order_by(HelpReply.created_at.asc()).all()
    
    # Organize replies: top-level replies (parent_id is None) and a map of parent -> child replies
    top_level_replies = [r for r in replies if r.parent_id is None]
    child_replies_map = {}
    for r in replies:
        if r.parent_id is not None:
            if r.parent_id not in child_replies_map:
                child_replies_map[r.parent_id] = []
            child_replies_map[r.parent_id].append(r)
            
    return render_template(
        'community/help_detail.html',
        help_request=help_request,
        top_level_replies=top_level_replies,
        child_replies_map=child_replies_map
    )


@community_bp.route('/community/help/<int:request_id>/reply', methods=['POST'])
@login_required
def post_help_reply(request_id):
    help_request = HelpRequest.query.get_or_404(request_id)
    content = request.form.get('content', '').strip()
    parent_id = request.form.get('parent_id')
    
    if not content:
        flash('Reply content cannot be empty.', 'danger')
        return redirect(url_for('community.view_help_request', request_id=help_request.id))
        
    parsed_parent_id = None
    if parent_id:
        try:
            parsed_parent_id = int(parent_id)
        except ValueError:
            pass
            
    new_reply = HelpReply(
        content=content,
        help_request_id=help_request.id,
        user_id=current_user.id,
        parent_id=parsed_parent_id
    )
    
    try:
        db.session.add(new_reply)
        db.session.commit()
        
        # --- Notifications Logic ---
        notifications_to_send = []
        
        # 1. If replying to a specific threaded reply, notify the author of that reply
        if parsed_parent_id:
            parent_reply = HelpReply.query.get(parsed_parent_id)
            if parent_reply and parent_reply.user_id != current_user.id:
                notif = Notification(
                    user_id=parent_reply.user_id,
                    sender_id=current_user.id,
                    type='reply_threaded',
                    message=f"@{current_user.username} replied to your comment on: '{help_request.title}'",
                    link=url_for('community.view_help_request', request_id=help_request.id) + f"#reply-{new_reply.id}"
                )
                notifications_to_send.append(notif)
                
        # 2. Notify the author of the original Help Request (if not current user)
        # Avoid duplicate notification if the author of the request is also the author of the parent reply
        already_notified = [n.user_id for n in notifications_to_send]
        if help_request.user_id != current_user.id and help_request.user_id not in already_notified:
            notif = Notification(
                user_id=help_request.user_id,
                sender_id=current_user.id,
                type='reply_help',
                message=f"@{current_user.username} replied to your help request: '{help_request.title}'",
                link=url_for('community.view_help_request', request_id=help_request.id) + f"#reply-{new_reply.id}"
            )
            notifications_to_send.append(notif)
            
        for n in notifications_to_send:
            db.session.add(n)
            
        db.session.commit()
        flash('Reply posted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while posting your reply.', 'danger')
        print(f"Error creating help reply: {e}")
        
    return redirect(url_for('community.view_help_request', request_id=help_request.id))


# ==========================================
# 2. Global Community Chat Room
# ==========================================

@community_bp.route('/community/chat')
@login_required
def chatroom():
    return render_template('community/chat.html')


@community_bp.route('/community/chat/messages')
@login_required
def chat_messages():
    after_id = request.args.get('after_id', type=int)
    
    query = ChatMessage.query
    if after_id:
        query = query.filter(ChatMessage.id > after_id)
        
    # If standard fetch, get last 60 messages
    if not after_id:
        messages = query.order_by(ChatMessage.created_at.desc()).limit(60).all()
        messages.reverse()  # chronological order
    else:
        messages = query.order_by(ChatMessage.created_at.asc()).all()
        
    message_list = []
    for msg in messages:
        message_list.append({
            'id': msg.id,
            'content': msg.content,
            'timestamp': msg.created_at.strftime('%I:%M %p'),
            'username': msg.author.username,
            'avatar_initial': msg.author.username[0].upper(),
            'is_me': msg.user_id == current_user.id,
            'can_delete': msg.user_id == current_user.id or current_user.role in ['admin', 'moderator']
        })
        
    return jsonify({'messages': message_list})


@community_bp.route('/community/chat/send', methods=['POST'])
@login_required
def chat_send():
    content = request.json.get('content', '').strip()
    
    if not content:
        return jsonify({'success': False, 'error': 'Message content cannot be empty.'}), 400
        
    # Moderation: Basic Word Filtering / length check
    if len(content) > 1000:
        return jsonify({'success': False, 'error': 'Message exceeds length limit (1000 chars).'}), 400
        
    # Create chat message
    new_msg = ChatMessage(content=content, user_id=current_user.id)
    
    try:
        db.session.add(new_msg)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': {
                'id': new_msg.id,
                'content': new_msg.content,
                'timestamp': new_msg.created_at.strftime('%I:%M %p'),
                'username': current_user.username,
                'avatar_initial': current_user.username[0].upper(),
                'is_me': True,
                'can_delete': True
            }
        })
    except Exception as e:
        db.session.rollback()
        print(f"Chat send error: {e}")
        return jsonify({'success': False, 'error': 'Database saving error.'}), 500


@community_bp.route('/community/chat/delete/<int:message_id>', methods=['POST'])
@login_required
def chat_delete(message_id):
    msg = ChatMessage.query.get_or_404(message_id)
    
    # Basic Moderation: check if author OR admin/moderator
    if msg.user_id != current_user.id and current_user.role not in ['admin', 'moderator']:
        return jsonify({'success': False, 'error': 'Unauthorized to delete this message.'}), 403
        
    try:
        db.session.delete(msg)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        print(f"Chat delete error: {e}")
        return jsonify({'success': False, 'error': 'Database deletion error.'}), 500


@community_bp.route('/community/chat/users')
@login_required
def chat_users():
    # Fetch users seen in the last 2 minutes
    all_users = User.query.all()
    online_usernames = [u.username for u in all_users if u.is_online]
    
    return jsonify({
        'online_users': online_usernames,
        'online_count': len(online_usernames)
    })
