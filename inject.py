import sys

file_path = "src/admin/routes.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Add import
if "from src.audit import log_action_in_db" not in content:
    content = content.replace("from werkzeug.utils import secure_filename\nfrom src.decorators import admin_required", "from werkzeug.utils import secure_filename\nfrom src.decorators import admin_required\nfrom src.audit import log_action_in_db")

# Substitutions
replacements = [
    # upload_voters
    ("load_voters_from_excel(filepath, period_id)\n            flash('Votantes cargados correctamente!', 'success')", 
     "load_voters_from_excel(filepath, period_id)\n            log_action_in_db('Carga masiva de votantes', target=f'Periodo ID: {period_id}')\n            flash('Votantes cargados correctamente!', 'success')"),
    
    # add_election_period
    ("db.session.commit()\n        flash('¡Nuevo periodo electoral creado!', 'success')",
     "db.session.commit()\n        log_action_in_db('Creó periodo electoral', target=f'{new_period.name}')\n        flash('¡Nuevo periodo electoral creado!', 'success')"),
     
    # delete_voter_from_period
    ("db.session.commit()\n        flash(f'El votante {voter.name} {voter.lastname} ha sido removido del periodo.', 'success')",
     "db.session.commit()\n        log_action_in_db('Removió votante de periodo', target=f'{voter.name} de {period.name}')\n        flash(f'El votante {voter.name} {voter.lastname} ha sido removido del periodo.', 'success')"),
     
    # edit_election_period
    ("db.session.commit()\n        flash('El periodo electoral ha sido actualizado.', 'success')",
     "db.session.commit()\n        log_action_in_db('Editó periodo electoral', target=f'{period.name}')\n        flash('El periodo electoral ha sido actualizado.', 'success')"),
     
    # delete_election_period
    ("db.session.commit()\n    flash('El periodo electoral ha sido eliminado.', 'success')",
     "db.session.commit()\n    log_action_in_db('Eliminó periodo electoral', target=f'{period.name}')\n    flash('El periodo electoral ha sido eliminado.', 'success')"),
     
    # toggle_active_period
    ("db.session.commit()\n    flash(f'El estado de \"{period.name}\" ha sido cambiado a {\"Activo\" if period.is_active else \"Inactivo\"}.', 'success')",
     "db.session.commit()\n    log_action_in_db('Cambió estado de periodo', target=f'{period.name} a {\"Activo\" if period.is_active else \"Inactivo\"}')\n    flash(f'El estado de \"{period.name}\" ha sido cambiado a {\"Activo\" if period.is_active else \"Inactivo\"}.', 'success')"),
     
    # add_list
    ("db.session.commit()\n        flash('Nueva lista creada con éxito.', 'success')",
     "db.session.commit()\n        log_action_in_db('Creó lista de candidatos', target=f'{new_list.name}')\n        flash('Nueva lista creada con éxito.', 'success')"),
     
    # edit_list
    ("db.session.commit()\n        flash('La lista ha sido actualizada.', 'success')",
     "db.session.commit()\n        log_action_in_db('Editó lista de candidatos', target=f'{candidate_list.name}')\n        flash('La lista ha sido actualizada.', 'success')"),
     
    # delete_list
    ("db.session.commit()\n    flash('La lista ha sido eliminada.', 'success')",
     "db.session.commit()\n    log_action_in_db('Eliminó lista de candidatos', target=f'{candidate_list.name}')\n    flash('La lista ha sido eliminada.', 'success')"),
     
    # add_candidate
    ("db.session.commit()\n        flash('Nuevo candidato añadido con éxito.', 'success')",
     "db.session.commit()\n        log_action_in_db('Añadió candidato', target=f'{new_candidate.name} a Lista ID: {list_id}')\n        flash('Nuevo candidato añadido con éxito.', 'success')"),
     
    # edit_candidate
    ("db.session.commit()\n        flash('El candidato ha sido actualizado.', 'success')",
     "db.session.commit()\n        log_action_in_db('Editó candidato', target=f'{candidate.name}')\n        flash('El candidato ha sido actualizado.', 'success')"),
     
    # delete_candidate
    ("db.session.commit()\n    flash('El candidato ha sido eliminado.', 'success')",
     "db.session.commit()\n    log_action_in_db('Eliminó candidato', target=f'{candidate.name}')\n    flash('El candidato ha sido eliminado.', 'success')"),
     
    # edit_voter
    ("db.session.commit()\n        flash('Información del votante actualizada.', 'success')",
     "db.session.commit()\n        log_action_in_db('Editó votante', target=f'{voter.name} (cédula {voter.cedula})')\n        flash('Información del votante actualizada.', 'success')"),
     
    # toggle_admin
    ("db.session.commit()\n        flash(f'{user.username} es ahora {\"un administrador\" if user.is_admin else \"un usuario normal\"}.', 'success')",
     "db.session.commit()\n        log_action_in_db('Cambió privilegios admin', target=f'{user.username} a {\"Administrador\" if user.is_admin else \"Usuario\"}')\n        flash(f'{user.username} es ahora {\"un administrador\" if user.is_admin else \"un usuario normal\"}.', 'success')")
]

for target, replacement in replacements:
    if target in content:
        content = content.replace(target, replacement)
    else:
        print(f"FAILED TO MATCH: {repr(target)}")

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Injections successful!")
