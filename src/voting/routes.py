
from flask import render_template, flash, redirect, url_for, abort, request, jsonify
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError
from src.voting import bp
from src import db
from src.models import ElectionPeriod, CandidateList, Vote, Voter
import os
import base64
import uuid

@bp.route('/<int:period_id>/lists', methods=['GET'])
@login_required
def show_lists(period_id):
    period = ElectionPeriod.query.get_or_404(period_id)
    if not period.is_active:
        flash('Esta elección no está activa actualmente.', 'warning')
        return redirect(url_for('main.index'))

    # Pre-check: Ensure the user is a valid voter.
    if not current_user.voter_id:
        flash('Tu cuenta de usuario no está asociada a un votante registrado. Contacta al administrador.', 'danger')
        return redirect(url_for('main.index'))

    # Check if the current user (as a voter) has already voted in this period
    existing_vote = Vote.query.filter_by(
        voter_id=current_user.voter_id, 
        election_period_id=period.id
    ).first()

    if existing_vote:
        flash('Ya has emitido tu voto en este proceso electoral.', 'info')
        return redirect(url_for('main.index'))

    lists = CandidateList.query.filter_by(election_period_id=period.id).all()
    return render_template('voting/show_lists.html', period=period, lists=lists)

@bp.route('/<int:period_id>/cast_vote', methods=['POST'])
@login_required
def cast_vote(period_id):
    # Explicitly access voter_id at the beginning to ensure it's loaded.
    voter_id = current_user.voter_id
    if not voter_id:
        return jsonify({'success': False, 'message': 'Error: Tu usuario no está asociado a un votante.'}), 403

    try:
        # Check if voter has already voted
        existing_vote = Vote.query.filter_by(
            voter_id=voter_id, 
            election_period_id=period_id
        ).first()

        if existing_vote:
            return jsonify({'success': False, 'message': 'Ya has votado en esta elección.'}), 400

        data = request.get_json()
        list_id = data.get('listId')
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        photo_data = data.get('photo')

        if not all([list_id, latitude, longitude, photo_data]):
            return jsonify({'success': False, 'message': 'Faltan datos en la solicitud.'}), 400

        # Handle photo storage
        photo_dir = os.path.join('src', 'static', 'uploads', 'vote_photos')
        os.makedirs(photo_dir, exist_ok=True)
        
        # Decode the base64 string
        try:
            header, encoded = photo_data.split(',', 1)
            photo_binary = base64.b64decode(encoded)
        except (ValueError, TypeError):
            return jsonify({'success': False, 'message': 'Formato de imagen inválido.'}), 400

        # Generate a unique filename
        photo_filename = f"{uuid.uuid4()}.jpg"
        photo_path = os.path.join(photo_dir, photo_filename)
        with open(photo_path, 'wb') as f:
            f.write(photo_binary)
        
        # The path to be stored in DB should be relative to the static folder
        db_photo_path = os.path.join('uploads', 'vote_photos', photo_filename)

        new_vote = Vote(
            voter_id=voter_id,
            election_period_id=period_id,
            candidate_list_id=list_id,
            latitude=latitude,
            longitude=longitude,
            photo_path=db_photo_path
        )
        db.session.add(new_vote)
        db.session.commit()
        
        flash('¡Gracias por tu voto! Tu elección ha sido registrada exitosamente.', 'success')
        return jsonify({'success': True})

    except SQLAlchemyError as e:
        db.session.rollback()
        print(f"SQLAlchemyError in cast_vote: {e}") # Keep detailed log for admins
        return jsonify({'success': False, 'message': 'Error de base de datos al guardar el voto.'}), 500
    except Exception as e:
        db.session.rollback()
        print(f"Unexpected error in cast_vote: {e}") # Keep detailed log for admins
        return jsonify({'success': False, 'message': 'Ocurrió un error inesperado al procesar tu voto.'}), 500
