from flask import Blueprint, jsonify, request
from database.mongo import mongo, serialize_doc, serialize_cursor, get_stagiaire_by_id
from bson import ObjectId
from datetime import datetime
import json
import os

stagiaires_bp = Blueprint("stagiaires", __name__)

# ============ CRUD Stagiaires ============

@stagiaires_bp.route("/stagiaires", methods=["GET"])
def get_stagiaires():
    """Récupérer tous les stagiaires avec filtres"""
    try:
        nom = request.args.get("nom", "")
        filiere = request.args.get("filiere", "")
        min_note = request.args.get("min_note", type=float)
        max_note = request.args.get("max_note", type=float)
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
        sort_by = request.args.get("sort_by", "nom")
        sort_order = request.args.get("sort_order", "asc")

        filtre = {}

        if nom:
            filtre["nom"] = {"$regex": nom, "$options": "i"}

        if filiere:
            filtre["$or"] = [
                {"filiere_embed.nom": {"$regex": filiere, "$options": "i"}},
                {"filiere_id": {"$exists": True}}
            ]

        if min_note is not None or max_note is not None:
            filtre["note"] = {}
            if min_note is not None:
                filtre["note"]["$gte"] = min_note
            if max_note is not None:
                filtre["note"]["$lte"] = max_note

        total = mongo.db.Stagiaires.count_documents(filtre)
        sort_direction = 1 if sort_order == "asc" else -1
        skip = (page - 1) * per_page

        stagiaires = list(
            mongo.db.Stagiaires.find(filtre)
            .sort(sort_by, sort_direction)
            .skip(skip)
            .limit(per_page)
        )

        return jsonify({
            "success": True,
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": (total + per_page - 1) // per_page if per_page > 0 else 0,
            "stagiaires": serialize_cursor(stagiaires)
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@stagiaires_bp.route("/stagiaires/add", methods=["POST"])
def add_stagiaire():
    """Ajouter un nouveau stagiaire"""
    try:
        data = request.get_json()

        required_fields = ["nom", "prenom", "cin", "email"]
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    "success": False,
                    "error": f"Champ requis: {field}"
                }), 400

        stagiaire_data = {
            "nom": data["nom"],
            "prenom": data["prenom"],
            "cin": data["cin"],
            "email": data["email"], 
            "telephone": data.get("telephone", ""),
            "note": float(data.get("note", 0)),
            "date_inscription": datetime.now(),
            "competences": data.get("competences", []) if isinstance(data.get("competences"), list) else (data.get("competences", "").split(",") if data.get("competences") else []),
            "adresse": {
                "ville": data.get("ville", ""),
                "quartier": data.get("quartier", ""),
                "code_postal": data.get("code_postal", "")
            }
        }

        if data.get("date_naissance"):
            stagiaire_data["date_naissance"] = datetime.strptime(
                data["date_naissance"], "%Y-%m-%d"
            )

        filiere_type = data.get("filiere_type", "embedding")

        if filiere_type == "embedding" and data.get("filiere_code"):
            filiere = mongo.db.Filieres.find_one({"code": data["filiere_code"]})
            if filiere:
                stagiaire_data["filiere_embed"] = {
                    "code": filiere["code"],
                    "nom": filiere["nom"]
                }
                stagiaire_data["type"] = "embedding"

        elif filiere_type == "linking" and data.get("filiere_id"):
            try:
                stagiaire_data["filiere_id"] = ObjectId(data["filiere_id"])
                stagiaire_data["type"] = "linking"
            except:
                return jsonify({
                    "success": False,
                    "error": "ID de filière invalide"
                }), 400

        result = mongo.db.Stagiaires.insert_one(stagiaire_data)

        return jsonify({
            "success": True,
            "message": "Stagiaire ajouté",
            "id": str(result.inserted_id)
        }), 201

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@stagiaires_bp.route("/stagiaires/<stagiaire_id>", methods=["GET"])
def get_stagiaire(stagiaire_id):
    try:
        stagiaire = get_stagiaire_by_id(stagiaire_id)
        if not stagiaire:
            return jsonify({"success": False, "error": "Stagiaire non trouvé"}), 404

        return jsonify({
            "success": True,
            "stagiaire": serialize_doc(stagiaire)
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@stagiaires_bp.route("/stagiaires/<stagiaire_id>", methods=["PUT"])
def update_stagiaire(stagiaire_id):
    try:
        data = request.get_json()
        allowed_fields = ["nom", "prenom", "cin", "email", "telephone", "note", "competences"]
        update_data = {}

        for field in allowed_fields:
            if field in data:
                update_data[field] = float(data[field]) if field == "note" else data[field]

        if not update_data:
            return jsonify({"success": False, "error": "Aucune donnée à mettre à jour"}), 400

        result = mongo.db.Stagiaires.update_one(
            {"_id": ObjectId(stagiaire_id)},
            {"$set": update_data}
        )

        return jsonify({
            "success": True,
            "message": "Stagiaire mis à jour",
            "modified_count": result.modified_count
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@stagiaires_bp.route("/stagiaires/<stagiaire_id>", methods=["DELETE"])
def delete_stagiaire(stagiaire_id):
    try:
        result = mongo.db.Stagiaires.delete_one({"_id": ObjectId(stagiaire_id)})
        if result.deleted_count == 0:
            return jsonify({"success": False, "error": "Stagiaire non trouvé"}), 404

        return jsonify({"success": True, "message": "Stagiaire supprimé"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500



@stagiaires_bp.route("/stagiaires/stats/globales", methods=["GET"])
def stats_globales():
    try:
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total": {"$sum": 1},
                    "moyenne": {"$avg": "$note"},
                    "note_max": {"$max": "$note"},
                    "note_min": {"$min": "$note"}
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "total": 1,
                    "moyenne": {"$round": ["$moyenne", 2]},
                    "note_max": 1,
                    "note_min": 1
                }
            }
        ]

        result = list(mongo.db.Stagiaires.aggregate(pipeline))

        return jsonify({
            "success": True,
            "stats": result[0] if result else {}
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
    

#Henaa kayziiid be $addToSet competence ghi lamakantch deja kayna Snn b $push katzad wakha deja kayna#####
@stagiaires_bp.route("/stagiaires/<id>/competences", methods=["POST"])
def add_competence(id):
    data = request.json
    competence = data.get("competence")

    if not competence:
        return jsonify({"success": False, "message": "Competenc"
        "e manquante"}), 400

    mongo.db.Stagiaires.update_one(
        {"_id": ObjectId(id)}, #kay9eleeb be id 
        {"$addToSet": {"competences": competence}}  #kayziiideha gha lamakanetech dejaa 
    )

    return jsonify({
        "success": True,
        "message": "Compétence ajoutée avec succès"
    })


#####supp competence#####
#-1 kateheyed awal 3onsol 1 kateheyed akhir p
@stagiaires_bp.route("/stagiaires/<id>/competences", methods=["DELETE"])
def remove_competence(id):
    data = request.json
    competence = data.get("competence")

    if not competence:
        return jsonify({"success": False, "message": "Competence manquante"}), 400

    mongo.db.Stagiaires.update_one(
        {"_id": ObjectId(id)},
        {"$pull": {"competences": competence}} # kayemese7 kolshiii
    )

    return jsonify({
        "success": True,
        "message": "Compétence supprimée"
    })


    
