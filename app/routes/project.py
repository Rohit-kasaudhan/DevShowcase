import os
import uuid
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.models import db, Project, Like, Bookmark

project_bp = Blueprint('project', __name__)

def allowed_file(filename, extensions):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in extensions

def save_uploaded_file(file, extensions):
    if not file or file.filename == '':
        return None
        
    if allowed_file(file.filename, extensions):
        filename = secure_filename(file.filename)
        # Create a unique filename using UUID
        unique_name = f"{uuid.uuid4().hex}_{filename}"
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_name)
        file.save(file_path)
        return unique_name
    return None


@project_bp.route('/project/new', methods=['GET', 'POST'])
@login_required
def create_project():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        tagline = request.form.get('tagline', '').strip()
        description = request.form.get('description', '').strip()
        github_link = request.form.get('github_link', '').strip()
        demo_link = request.form.get('demo_link', '').strip()
        tags = request.form.get('tags', '').strip()  # Comma separated
        
        # Files
        image_file = request.files.get('image')
        video_file = request.files.get('video')
        
        if not title or not tagline or not description:
            flash('Title, tagline, and description are required fields.', 'danger')
            return render_template('create_project.html')
            
        # Upload processing
        image_filename = None
        if image_file:
            image_filename = save_uploaded_file(image_file, current_app.config['ALLOWED_IMAGE_EXTENSIONS'])
            if not image_filename:
                flash('Invalid image format. Supported formats: PNG, JPG, JPEG, GIF, WEBP', 'danger')
                return render_template('create_project.html')
                
        video_filename = None
        if video_file:
            video_filename = save_uploaded_file(video_file, current_app.config['ALLOWED_VIDEO_EXTENSIONS'])
            if not video_filename:
                flash('Invalid video format. Supported formats: MP4, WEBM, OGG, MOV', 'danger')
                # Clean up uploaded image if video upload failed
                if image_filename:
                    try:
                        os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], image_filename))
                    except OSError:
                        pass
                return render_template('create_project.html')
                
        # Create new project
        new_project = Project(
            title=title,
            tagline=tagline,
            description=description,
            github_link=github_link if github_link else None,
            demo_link=demo_link if demo_link else None,
            image_filename=image_filename,
            video_filename=video_filename,
            tags=tags,
            user_id=current_user.id
        )
        
        try:
            db.session.add(new_project)
            db.session.commit()
            flash('Project posted successfully!', 'success')
            return redirect(url_for('project.view_project', project_id=new_project.id))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while saving the project. Please try again.', 'danger')
            print(f"Error creating project: {e}")
            
    return render_template('create_project.html')


@project_bp.route('/project/<int:project_id>')
def view_project(project_id):
    project = Project.query.get_or_404(project_id)
    
    # Check if user liked/bookmarked this project
    is_liked = False
    is_bookmarked = False
    if current_user.is_authenticated:
        is_liked = Like.query.filter_by(user_id=current_user.id, project_id=project.id).first() is not None
        is_bookmarked = Bookmark.query.filter_by(user_id=current_user.id, project_id=project.id).first() is not None
        
    return render_template('project_detail.html', project=project, is_liked=is_liked, is_bookmarked=is_bookmarked)


@project_bp.route('/project/<int:project_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_project(project_id):
    project = Project.query.get_or_404(project_id)
    
    # Authorization check
    if project.user_id != current_user.id:
        flash('You are not authorized to edit this project.', 'danger')
        return redirect(url_for('project.view_project', project_id=project.id))
        
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        tagline = request.form.get('tagline', '').strip()
        description = request.form.get('description', '').strip()
        github_link = request.form.get('github_link', '').strip()
        demo_link = request.form.get('demo_link', '').strip()
        tags = request.form.get('tags', '').strip()
        
        image_file = request.files.get('image')
        video_file = request.files.get('video')
        
        if not title or not tagline or not description:
            flash('Title, tagline, and description are required.', 'danger')
            return render_template('edit_project.html', project=project)
            
        # Handle file replacement
        new_image = None
        if image_file and image_file.filename != '':
            new_image = save_uploaded_file(image_file, current_app.config['ALLOWED_IMAGE_EXTENSIONS'])
            if new_image:
                # Remove old image
                if project.image_filename:
                    try:
                        os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], project.image_filename))
                    except OSError:
                        pass
                project.image_filename = new_image
            else:
                flash('Invalid image format.', 'danger')
                return render_template('edit_project.html', project=project)
                
        new_video = None
        if video_file and video_file.filename != '':
            new_video = save_uploaded_file(video_file, current_app.config['ALLOWED_VIDEO_EXTENSIONS'])
            if new_video:
                # Remove old video
                if project.video_filename:
                    try:
                        os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], project.video_filename))
                    except OSError:
                        pass
                project.video_filename = new_video
            else:
                flash('Invalid video format.', 'danger')
                return render_template('edit_project.html', project=project)
                
        # Update details
        project.title = title
        project.tagline = tagline
        project.description = description
        project.github_link = github_link if github_link else None
        project.demo_link = demo_link if demo_link else None
        project.tags = tags
        
        try:
            db.session.commit()
            flash('Project updated successfully!', 'success')
            return redirect(url_for('project.view_project', project_id=project.id))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the project.', 'danger')
            print(f"Error editing project: {e}")
            
    return render_template('edit_project.html', project=project)


@project_bp.route('/project/<int:project_id>/delete', methods=['POST'])
@login_required
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)
    
    if project.user_id != current_user.id:
        flash('You are not authorized to delete this project.', 'danger')
        return redirect(url_for('project.view_project', project_id=project.id))
        
    # Delete uploaded files from system
    if project.image_filename:
        try:
            os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], project.image_filename))
        except OSError:
            pass
            
    if project.video_filename:
        try:
            os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], project.video_filename))
        except OSError:
            pass
            
    try:
        db.session.delete(project)
        db.session.commit()
        flash('Project has been deleted.', 'success')
        return redirect(url_for('main.index'))
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the project.', 'danger')
        print(f"Error deleting project: {e}")
        return redirect(url_for('project.view_project', project_id=project.id))


@project_bp.route('/project/<int:project_id>/like', methods=['POST'])
@login_required
def toggle_like(project_id):
    project = Project.query.get_or_404(project_id)
    existing_like = Like.query.filter_by(user_id=current_user.id, project_id=project.id).first()
    
    if existing_like:
        db.session.delete(existing_like)
        db.session.commit()
        liked = False
    else:
        new_like = Like(user_id=current_user.id, project_id=project.id)
        db.session.add(new_like)
        db.session.commit()
        liked = True
        
    return jsonify({
        'liked': liked,
        'likes_count': project.get_likes_count()
    })


@project_bp.route('/project/<int:project_id>/bookmark', methods=['POST'])
@login_required
def toggle_bookmark(project_id):
    project = Project.query.get_or_404(project_id)
    existing_bookmark = Bookmark.query.filter_by(user_id=current_user.id, project_id=project.id).first()
    
    if existing_bookmark:
        db.session.delete(existing_bookmark)
        db.session.commit()
        bookmarked = False
    else:
        new_bookmark = Bookmark(user_id=current_user.id, project_id=project.id)
        db.session.add(new_bookmark)
        db.session.commit()
        bookmarked = True
        
    return jsonify({
        'bookmarked': bookmarked,
        'bookmarks_count': project.get_bookmarks_count()
    })
