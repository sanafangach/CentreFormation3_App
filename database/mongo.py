from flask_pymongo import PyMongo
from pymongo import ASCENDING, DESCENDING
from bson import ObjectId, json_util
from datetime import datetime
import json

mongo = PyMongo()

# ============ Fonctions de sérialisation ============
def serialize_doc(doc):
    """Convertir un document MongoDB en dictionnaire JSON-serialisable"""
    if not doc:
        return None
    
    # kayete7eweeel l  string
    if '_id' in doc:
        doc['_id'] = str(doc['_id'])
    
    # Convertir datetime en string ISO format
    for key, value in doc.items(): #### kollaa value fe doc 
        if isinstance(value, datetime):
            doc[key] = value.isoformat()
        elif isinstance(value, ObjectId):
            doc[key] = str(value)
        elif isinstance(value, dict):
            doc[key] = serialize_doc(value)
        elif isinstance(value, list):
            doc[key] = [serialize_doc(item) if isinstance(item, dict) else 
                       (str(item) if isinstance(item, ObjectId) else 
                       (item.isoformat() if isinstance(item, datetime) else item)) 
                       for item in value]
    
    return doc

def serialize_cursor(cursor):
    """Convertir un curseur MongoDB en liste de dictionnaires JSON-serialisables"""
    return [serialize_doc(doc) for doc in cursor]

def json_encoder(obj):
    """Encodeur JSON personnalisé pour MongoDB"""
    if isinstance(obj, ObjectId):
        return str(obj)
    if isinstance(obj, datetime):
        return obj.isoformat()
    return json_util.default(obj)

# ============ Fonctions d'initialisation ============
def init_db():
    """Initialiser la base de données avec des données d'exemple"""
    try:
        db = mongo.db
        
        # Vérifier et créer les collections
        collections = db.list_collection_names()
        
        # Créer la collection Filieres si elle n'existe pas
        if "Filieres" not in collections:
            filieres = [
                {
                    "code": "DEV_WEB",
                    "nom": "Développement Web",
                    "duree": "6 mois",
                    "prix": 5000,
                    "description": "Formation en développement web fullstack",
                    "modules": ["HTML/CSS", "JavaScript", "React", "Node.js", "MongoDB"]
                },
                {
                    "code": "RESEAUX",
                    "nom": "Réseaux Informatiques",
                    "duree": "4 mois",
                    "prix": 4000,
                    "description": "Administration des réseaux informatiques",
                    "modules": ["Routage", "Switching", "Sécurité", "TCP/IP"]
                },
                {
                    "code": "BDD",
                    "nom": "Base de Données",
                    "duree": "3 mois",
                    "prix": 3500,
                    "description": "Gestion des bases de données",
                    "modules": ["SQL", "NoSQL", "Optimisation", "Sécurité"]
                },
                {
                    "code": "SECU",
                    "nom": "Sécurité Informatique",
                    "duree": "5 mois",
                    "prix": 6000,
                    "description": "Sécurité des systèmes d'information",
                    "modules": ["Ethical Hacking", "Cryptographie", "Pentesting"]
                },
                {
                    "code": "IA",
                    "nom": "Intelligence Artificielle",
                    "duree": "8 mois",
                    "prix": 8000,
                    "description": "Machine Learning et Deep Learning",
                    "modules": ["Python", "TensorFlow", "Data Science", "Neural Networks"]
                }
            ]
            db.Filieres.insert_many(filieres)
            print("✅ 5 filières créées")
        
        # Créer la collection Stagiaires si elle n'existe pas
        if "Stagiaires" not in collections:
            # Récupérer les IDs des filières
            filieres_list = list(db.Filieres.find())
            
            stagiaires = []
            
            # Stagiaires avec embedding (5 premiers)
            for i in range(5):
                filiere = filieres_list[i % 5]
                stagiaire = {
                    "nom": f"Benali",
                    "prenom": f"Ahmed{i+1}",
                    "cin": f"AB{i+1:06d}",
                    "email": f"ahmed{i+1}@email.com",
                    "telephone": f"06{10000000 + i}",
                    "date_naissance": datetime(1995 + i, 1, 1),
                    "note": 12.5 + i,
                    "date_inscription": datetime.now(),
                    "filiere_embed": {
                        "code": filiere["code"],
                        "nom": filiere["nom"],
                        "duree": filiere["duree"]
                    },
                    "competences": ["Python", "JavaScript", "HTML"] if i < 3 else ["Java", "C++"],
                    "adresse": {
                        "ville": "Casablanca",
                        "quartier": "Maarif",
                        "code_postal": 20000
                    },
                    "type": "embedding"
                }
                stagiaires.append(stagiaire)
            
            # Stagiaires avec linking (5 derniers)
            for i in range(5, 10):
                filiere = filieres_list[i % 5]
                stagiaire = {
                    "nom": f"Alaoui",
                    "prenom": f"Fatima{i-4}",
                    "cin": f"CD{i-4:06d}",
                    "email": f"fatima{i-4}@email.com",
                    "telephone": f"06{20000000 + i}",
                    "date_naissance": datetime(1998 + i, 3, 15),
                    "note": 14.0 + (i-5) * 0.5,
                    "date_inscription": datetime.now(),
                    "filiere_id": filiere["_id"],
                    "competences": ["React", "Node.js"] if i < 8 else ["Angular", "Vue.js"],
                    "adresse": {
                        "ville": "Rabat",
                        "quartier": "Agdal",
                        "code_postal": 10000
                    },
                    "type": "linking"
                }
                stagiaires.append(stagiaire)
            
            db.Stagiaires.insert_many(stagiaires)
            print("✅ 10 stagiaires créés (5 embedding, 5 linking)")
        

        # Créer des indexxxxxxxxxxxxxxxx
        try:
            db.Stagiaires.create_index([("nom", ASCENDING)])
            db.Stagiaires.create_index([("filiere_embed.nom", ASCENDING)])
            db.Stagiaires.create_index([("note", DESCENDING)])
            db.Filieres.create_index([("nom", ASCENDING)])
            print("✅ Index créés")
        except Exception as e:
            print(f"⚠️ Erreur index: {e}")
        
        return True
    except Exception as e:
        print(f"❌ Erreur initialisation DB: {e}")
        return False

def export_to_json(collection_name):
    """Exporter une collection vers JSON"""
    db = mongo.db
    data = list(db[collection_name].find())
    
    # Convertir ObjectId et datetime
    json_data = json.loads(json_util.dumps(data))
    
    return json_data

def import_from_json(collection_name, json_data):
    """Importer des données JSON dans une collection"""
    db = mongo.db
    
    # Nettoyer la collection existante
    db[collection_name].delete_many({})
    
    # Insérer les nouvelles données
    if json_data:
        db[collection_name].insert_many(json_data)
    
    return True

# Fonctions utilitaires pour MongoDB
def get_stagiaire_by_id(stagiaire_id):
    try:
        return mongo.db.Stagiaires.find_one({"_id": ObjectId(stagiaire_id)})
    except:
        return None

def get_filiere_by_id(filiere_id):
    try:
        return mongo.db.Filieres.find_one({"_id": ObjectId(filiere_id)})
    except:
        return None