import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from pymongo import MongoClient
from pymongo.errors import PyMongoError

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "chave-local-desenvolvimento")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chamados.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# SQL: dados principais e estruturados
class Usuario(db.Model):
    __tablename__ = "usuarios"
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    chamados = db.relationship("Chamado", backref="solicitante", lazy=True)

class Categoria(db.Model):
    __tablename__ = "categorias"
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), unique=True, nullable=False)
    chamados = db.relationship("Chamado", backref="categoria", lazy=True)

class Chamado(db.Model):
    __tablename__ = "chamados"
    id = db.Column(db.Integer, primary_key=True)
    equipamento = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), nullable=False, default="Aberto")
    data_criacao = db.Column(db.DateTime, default=datetime.now, nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias.id"), nullable=False)

# NoSQL: histórico flexível de cada chamado
mongo_client = None
historicos = None
mongo_status = "Não conectado"

def conectar_mongo():
    global mongo_client, historicos, mongo_status
    uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    try:
        mongo_client = MongoClient(uri, serverSelectionTimeoutMS=2000)
        mongo_client.admin.command("ping")
        historicos = mongo_client["sistema_suporte"]["historicos"]
        mongo_status = "Conectado"
    except PyMongoError:
        mongo_client = None
        historicos = None
        mongo_status = "Desconectado"

def registrar_historico(chamado_id, responsavel, acao, observacao):
    if historicos is None:
        return False
    documento = {
        "chamado_id": chamado_id,
        "data": datetime.now(),
        "responsavel": responsavel,
        "acao": acao,
        "observacao": observacao
    }
    try:
        historicos.insert_one(documento)
        return True
    except PyMongoError:
        return False

@app.context_processor
def status_mongo():
    return {"mongo_status": mongo_status}

@app.route("/")
def index():
    chamados = Chamado.query.order_by(Chamado.data_criacao.desc()).all()
    return render_template("index.html", chamados=chamados)

@app.route("/novo", methods=["GET", "POST"])
def novo():
    usuarios = Usuario.query.order_by(Usuario.nome).all()
    categorias = Categoria.query.order_by(Categoria.nome).all()
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        equipamento = request.form.get("equipamento", "").strip()
        descricao = request.form.get("descricao", "").strip()
        categoria_id = request.form.get("categoria_id", type=int)

        if not all([nome, email, equipamento, descricao, categoria_id]):
            flash("Preencha todos os campos.", "erro")
            return render_template("novo.html", usuarios=usuarios, categorias=categorias)

        usuario = Usuario.query.filter_by(email=email).first()
        if usuario is None:
            usuario = Usuario(nome=nome, email=email)
            db.session.add(usuario)
            db.session.flush()
        chamado = Chamado(
            equipamento=equipamento,
            descricao=descricao,
            usuario_id=usuario.id,
            categoria_id=categoria_id,
            status="Aberto"
        )
        db.session.add(chamado)
        db.session.commit()
        registrar_historico(chamado.id, nome, "Chamado criado", descricao)
        flash("Chamado cadastrado com sucesso!", "sucesso")
        return redirect(url_for("detalhe", chamado_id=chamado.id))
    return render_template("novo.html", usuarios=usuarios, categorias=categorias)

@app.route("/chamado/<int:chamado_id>")
def detalhe(chamado_id):
    chamado = Chamado.query.get_or_404(chamado_id)
    historico = []
    if historicos is not None:
        try:
            historico = list(historicos.find(
                {"chamado_id": chamado_id}
            ).sort("data", 1))
        except PyMongoError:
            flash("Não foi possível consultar o histórico no MongoDB.", "erro")
    return render_template("detalhe.html", chamado=chamado, historico=historico)

@app.route("/chamado/<int:chamado_id>/atualizar", methods=["POST"])
def atualizar(chamado_id):
    chamado = Chamado.query.get_or_404(chamado_id)
    novo_status = request.form.get("status", "")
    comentario = request.form.get("comentario", "").strip()
    responsavel = request.form.get("responsavel", "").strip() or "Equipe de suporte"
    permitidos = ["Aberto", "Em andamento", "Concluído"]
    if novo_status not in permitidos:
        flash("Status inválido.", "erro")
        return redirect(url_for("detalhe", chamado_id=chamado.id))

    status_anterior = chamado.status
    chamado.status = novo_status
    db.session.commit()

    if status_anterior != novo_status:
        registrar_historico(
            chamado.id, responsavel, "Status alterado",
            f"Status anterior: {status_anterior}. Novo status: {novo_status}."
        )
    if comentario:
        registrar_historico(chamado.id, responsavel, "Comentário", comentario)

    flash("Informações do chamado atualizadas.", "sucesso")
    return redirect(url_for("detalhe", chamado_id=chamado.id))

def preparar_banco():
    with app.app_context():
        db.create_all()
        if Categoria.query.count() == 0:
            db.session.add_all([
                Categoria(nome="Hardware"),
                Categoria(nome="Software"),
                Categoria(nome="Rede/Internet"),
                Categoria(nome="Outros")
            ])
            db.session.commit()

conectar_mongo()
preparar_banco()

if __name__ == "__main__":
    app.run(debug=True)
