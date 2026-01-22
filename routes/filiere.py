from flask import Blueprint, jsonify, request
from database.mongo import mongo, serialize_doc, serialize_cursor, get_filiere_by_id
from bson import ObjectId
import json

filieres_bp = Blueprint("filieres", __name__)

# ============ CRUD Filieres ============

@filieres_bp.route("/filieres", methods=["GET"])
def get_filieres():
    """Récupérer toutes les filières"""
    try:
        filieres = list(mongo.db.Filieres.find())
        
        # Utiliser serialize_cursor pour convertir
        filieres_serialized = serialize_cursor(filieres)
        
        return jsonify({
            "success": True,
            "count": len(filieres),
            "filieres": filieres_serialized
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@filieres_bp.route("/filieres/<filiere_id>", methods=["GET"])
def get_filiere(filiere_id):
    """Récupérer une filière par ID"""
    try:
        filiere = get_filiere_by_id(filiere_id)
        
        if not filiere:
            return jsonify({
                "success": False,
                "error": "Filière non trouvée"
            }), 404
        
        filiere_serialized = serialize_doc(filiere)
        return jsonify({
            "success": True,
            "filiere": filiere_serialized
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@filieres_bp.route("/filieres/add", methods=["POST"])
def add_filiere():
    """Ajouter une nouvelle filière"""
    try:
        data = request.get_json()
        
        required_fields = ["code", "nom", "duree"]
        for field in required_fields:
            if field not in data:
                return jsonify({
                    "success": False,
                    "error": f"Champ manquant: {field}"
                }), 400
        
        filiere = {
            "code": data["code"],
            "nom": data["nom"],
            "duree": data["duree"],
            "prix": data.get("prix", 0),
            "description": data.get("description", ""),
            "modules": data.get("modules", [])
        }
        
        result = mongo.db.Filieres.insert_one(filiere)
        
        return jsonify({
            "success": True,
            "message": "Filière ajoutée",
            "id": str(result.inserted_id)
        }), 201
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@filieres_bp.route("/filieres/<filiere_id>/update", methods=["PUT"])
def update_filiere(filiere_id):
    """Mettre à jour une filière"""
    try:
        data = request.get_json()
        
        update_fields = {}
        allowed_fields = ["nom", "duree", "prix", "description", "modules"]
        
        for field in allowed_fields:
            if field in data:
                update_fields[field] = data[field]
        
        if not update_fields:
            return jsonify({
                "success": False,
                "error": "Aucune donnée à mettre à jour"
            }), 400
        
        result = mongo.db.Filieres.update_one(
            {"_id": ObjectId(filiere_id)},
            {"$set": update_fields}
        )
        
        if result.modified_count == 0:
            return jsonify({
                "success": False,
                "error": "Aucune modification effectuée"
            }), 400
        
        return jsonify({
            "success": True,
            "message": "Filière mise à jour"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@filieres_bp.route("/filieres/<filiere_id>/delete", methods=["DELETE"])
def delete_filiere(filiere_id):
    """Supprimer une filière"""
    try:
        result = mongo.db.Filieres.delete_one({"_id": ObjectId(filiere_id)})
        
        if result.deleted_count == 0:
            return jsonify({
                "success": False,
                "error": "Filière non trouvée"
            }), 404
        
        return jsonify({
            "success": True,
            "message": "Filière supprimée"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# ============ Statistiques ============

@filieres_bp.route("/filieres/stats", methods=["GET"])
def filieres_stats():
    """Statistiques des filières"""
    try:
        # Compter les stagiaires par filière (embedding)
        pipeline = [
            {
                "$group": {
                    "_id": "$filiere_embed.nom",
                    "count": {"$sum": 1}
                }
            },
            {
                "$project": {
                    "filiere": "$_id",
                    "nombre_stagiaires": "$count",
                    "_id": 0
                }
            },
            {
                "$sort": {"nombre_stagiaires": -1}
            }
        ]
        
        stats = list(mongo.db.Stagiaires.aggregate(pipeline))
        
        return jsonify({
            "success": True,
            "stats": stats
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500