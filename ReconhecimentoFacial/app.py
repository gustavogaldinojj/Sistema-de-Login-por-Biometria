import os
import json
import base64
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, jsonify
)
from flask_sqlalchemy import SQLAlchemy
import numpy as np
import cv2
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'aps123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///usuarios.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FACES_FOLDER = os.path.join(BASE_DIR, 'faces')
os.makedirs(FACES_FOLDER, exist_ok=True)

db = SQLAlchemy(app)

FACE_CASCADE = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# ------------------ MODELO ------------------
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    sobrenome = db.Column(db.String(100), nullable=False)
    user = db.Column(db.String(80), unique=True, nullable=False)
    nivel = db.Column(db.String(50), nullable=False)
    foto_nome = db.Column(db.String(255), nullable=False)
    face_encodings = db.Column(db.Text, nullable=False)  # JSON de floats

# ------------------ LOGIN REQUIRED ------------------
def login_required(nivel=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            usuario_id = session.get('usuario_id')
            if not usuario_id:
                flash('Faça login primeiro.', 'warning')
                return redirect('/login')
            usuario = Usuario.query.get(usuario_id)
            if not usuario:
                flash('Usuário não encontrado.', 'danger')
                return redirect('/login')
            if nivel and usuario.nivel != nivel:
                flash('Você não tem permissão.', 'danger')
                return redirect('/login')
            return f(*args, **kwargs)
        return wrapper
    return decorator

# ------------------ FUNÇÕES DE RECONHECIMENTO ------------------
def extrair_encoding_rosto_de_bgr(img_bgr):
    if img_bgr is None or img_bgr.size == 0:
        raise ValueError("Imagem inválida.")

    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    faces = FACE_CASCADE.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60)
    )

    if len(faces) == 0:
        raise ValueError("Nenhum rosto detectado.")

    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    face_roi = gray[y:y + h, x:x + w]

    brilho = float(np.mean(face_roi))
    contraste = float(np.std(face_roi))
    if brilho < 40 or contraste < 10:
        raise ValueError("Rosto pouco visível (muito escuro ou sem contraste).")

    face_resized = cv2.resize(face_roi, (100, 100))
    enc = face_resized.astype("float32") / 255.0
    return enc.flatten()

def comparar_encodings(enc_salvo, enc_novo, limite=0.15):
    enc_salvo = np.array(enc_salvo, dtype="float32")
    enc_novo = np.array(enc_novo, dtype="float32")
    if enc_salvo.shape != enc_novo.shape:
        return False
    diff = float(np.mean(np.abs(enc_salvo - enc_novo)))
    return diff <= limite

# ------------------ ROTAS ------------------
@app.route('/')
def index():
    return redirect('/login')

# ---------- CADASTRO COM CAPTURA FACIAL EM TEMPO REAL ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')

    # Dados enviados via JSON (captura Base64)
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False, 'message': 'Nenhum dado recebido.'}), 400

    nome = data.get('nome')
    sobrenome = data.get('sobrenome')
    user = data.get('user')
    nivel = data.get('nivel')
    face_image = data.get('face_image')

    if not all([nome, sobrenome, user, nivel, face_image]):
        return jsonify({'success': False, 'message': 'Preencha todos os campos.'}), 400

    if Usuario.query.filter_by(user=user).first():
        return jsonify({'success': False, 'message': 'Usuário já existe.'}), 400

    try:
        # Decodifica imagem base64 e salva
        img_data = base64.b64decode(face_image.split(',')[1])
        filename = f"{user}.jpg"
        file_path = os.path.join(FACES_FOLDER, filename)

        with open(file_path, 'wb') as f:
            f.write(img_data)

        # Processa o rosto para gerar encoding
        np_arr = np.frombuffer(img_data, np.uint8)
        img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        encoding = extrair_encoding_rosto_de_bgr(img_bgr)
        encoding_json = json.dumps(encoding.tolist())

        usuario = Usuario(
            nome=nome,
            sobrenome=sobrenome,
            user=user,
            nivel=nivel,
            foto_nome=filename,
            face_encodings=encoding_json
        )

        db.session.add(usuario)
        db.session.commit()

        return jsonify({'success': True, 'message': 'Cadastro realizado com sucesso! Faça login com reconhecimento facial.'})

    except ValueError as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    except Exception as e:
        print("Erro:", e)
        return jsonify({'success': False, 'message': 'Erro interno ao cadastrar.'}), 500

# ---------- LOGIN ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form.get('user', '').strip()
        nivel = request.form.get('nivel', '').strip()

        if not user or not nivel:
            flash('Preencha todos os campos.', 'warning')
            return redirect('/login')

        usuario = Usuario.query.filter_by(user=user).first()

        if not usuario:
            flash('Usuário não encontrado.', 'danger')
            return redirect('/login')

        # Verifica se o cargo informado bate com o cadastrado
        if usuario.nivel != nivel:
            flash(f'O cargo informado ({nivel}) não corresponde ao cadastrado ({usuario.nivel}).', 'danger')
            return redirect('/login')

        # Se tudo estiver certo, salva o ID na sessão
        session['usuario_id'] = usuario.id
        flash('Login realizado com sucesso!', 'success')
        return redirect('/face_auth')

    return render_template('login.html')

# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# ---------- AUTENTICAÇÃO FACIAL ----------
@app.route('/face_auth', methods=['GET', 'POST'])
def face_auth():
    usuario_id = session.get('usuario_id')
    if not usuario_id:
        return redirect('/login')

    usuario = Usuario.query.get(usuario_id)
    if not usuario:
        flash('Usuário não encontrado.', 'danger')
        return redirect('/login')

    if request.method == 'POST':
        data = request.get_json(silent=True)
        if not data or 'image' not in data:
            return jsonify({'success': False, 'message': 'Nenhuma imagem recebida.'}), 400

        try:
            b64data = data['image'].split(',')[1]
            img_bytes = base64.b64decode(b64data)
            np_arr = np.frombuffer(img_bytes, np.uint8)
            img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        except Exception:
            return jsonify({'success': False, 'message': 'Erro ao processar imagem.'}), 400

        try:
            encoding_novo = extrair_encoding_rosto_de_bgr(img_bgr)
        except ValueError as e:
            return jsonify({'success': False, 'message': str(e)}), 400

        encoding_salvo = json.loads(usuario.face_encodings)
        if comparar_encodings(encoding_salvo, encoding_novo):
            if usuario.nivel == 'assistente':
                redirect_url = url_for('pagina_assistente')
            elif usuario.nivel == 'coordenador':
                redirect_url = url_for('pagina_coordenador')
            elif usuario.nivel == 'diretor':
                redirect_url = url_for('pagina_diretor')
            else:
                redirect_url = url_for('index')
            return jsonify({'success': True, 'redirect_url': redirect_url})
        else:
            return jsonify({'success': False, 'message': 'Rosto não reconhecido.'}), 401

    return render_template('face_auth.html', usuario=usuario)

# ---------- PÁGINAS DE NÍVEL ----------
@app.route('/assistente')
@login_required(nivel='assistente')
def pagina_assistente():
    return render_template("assistente.html")

@app.route('/coordenador')
@login_required(nivel='coordenador')
def pagina_coordenador():
    return render_template("coordenador.html")

@app.route('/diretor')
@login_required(nivel='diretor')
def pagina_diretor():
    return render_template("diretor.html")

# ------------------ MAIN ------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
