from flask import Flask, render_template, jsonify
from database.mongo import mongo, init_db
from routes.filiere import filieres_bp
from routes.stagiaires import stagiaires_bp
import os

app = Flask(__name__)

# Configuration
app.config['MONGO_URI'] = "mongodb://localhost:27017/CentreFormation3"
app.config['SECRET_KEY'] = "centre_formation_secret_2024"
app.config['UPLOAD_FOLDER'] = 'data'

# Créer le dossier data s'il n'existe pas
if not os.path.exists('data'):
    os.makedirs('data')

# Initialiser MongoDB
mongo.init_app(app)

# Enregistrer les Blueprints
app.register_blueprint(filieres_bp, url_prefix='/api')
app.register_blueprint(stagiaires_bp, url_prefix='/api')

# Routes principales
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/add-stagiaire")
def add_stagiaire_page():
    return render_template("add_stagiaire.html")

@app.route("/stagiaires")
def stagiaires_page():
    return render_template("stagiaires.html")  # صفحة جديدة

@app.route("/filieres")
def filieres_page():
    return render_template("index.html")  # Temporaire

@app.route("/stats")
def stats_page():
    return render_template("index.html")  # Temporaire

# Route pour initialiser la base manuellement
@app.route("/init-db")
def initialize_database_route():
    try:
        success = init_db()
        if success:
            return jsonify({"success": True, "message": "Base de données initialisée avec succès"})
        else:
            return jsonify({"success": False, "error": "Erreur lors de l'initialisation"}), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# API pour vérifier la connexion
@app.route("/api/status")
def api_status():
    try:
        # Tester la connexion MongoDB
        mongo.db.command('ping')
        collections = list(mongo.db.list_collection_names())
        
        status = {
            "status": "OK",
            "database": "Connected",
            "collections": collections
        }
        
        # Ajouter les comptes si les collections existent
        if "Filieres" in collections:
            status["count_filieres"] = mongo.db.Filieres.count_documents({})
        
        if "Stagiaires" in collections:
            status["count_stagiaires"] = mongo.db.Stagiaires.count_documents({})
        
        return jsonify(status)
    except Exception as e:
        return jsonify({
            "status": "ERROR",
            "message": str(e)
        }), 500

if __name__ == "__main__":
    print("🚀 Lancement de l'application...")
    print("🌐 Accédez à: http://localhost:5000")
    print("👥 Liste stagiaires: http://localhost:5000/stagiaires")
    print("➕ Ajouter stagiaire: http://localhost:5000/add-stagiaire")
    print("🗄️  Pour initialiser la DB: http://localhost:5000/init-db")
    print("🔍 Vérifier le statut: http://localhost:5000/api/status")
    app.run(debug=True, port=5000)