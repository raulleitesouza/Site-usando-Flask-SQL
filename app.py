import click
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import (
    LoginManager, login_user, logout_user, login_required, current_user
)

from config import Config
from models import db, Admin, Item

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


# ---------- PÁGINAS PÚBLICAS DO SITE ----------

@app.route("/")
def index():
    itens = Item.query.order_by(Item.criado_em.desc()).all()
    return render_template("index.html", itens=itens)


# ---------- LOGIN DO ADMIN ----------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        senha = request.form.get("senha")

        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.checar_senha(senha):
            login_user(admin)
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Usuário ou senha inválidos.")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


# ---------- ÁREA DE ADMIN (protegida por login) ----------

@app.route("/admin")
@login_required
def admin_dashboard():
    itens = Item.query.order_by(Item.criado_em.desc()).all()
    return render_template("admin/dashboard.html", itens=itens)


@app.route("/admin/itens/novo", methods=["GET", "POST"])
@login_required
def admin_novo_item():
    if request.method == "POST":
        titulo = request.form.get("titulo")
        descricao = request.form.get("descricao")

        novo = Item(titulo=titulo, descricao=descricao)
        db.session.add(novo)
        db.session.commit()
        flash("Item criado com sucesso!")
        return redirect(url_for("admin_dashboard"))

    return render_template("admin/form_item.html", item=None)


@app.route("/admin/itens/<int:item_id>/editar", methods=["GET", "POST"])
@login_required
def admin_editar_item(item_id):
    item = Item.query.get_or_404(item_id)

    if request.method == "POST":
        item.titulo = request.form.get("titulo")
        item.descricao = request.form.get("descricao")
        db.session.commit()
        flash("Item atualizado com sucesso!")
        return redirect(url_for("admin_dashboard"))

    return render_template("admin/form_item.html", item=item)


@app.route("/admin/itens/<int:item_id>/excluir", methods=["POST"])
@login_required
def admin_excluir_item(item_id):
    item = Item.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    flash("Item excluído.")
    return redirect(url_for("admin_dashboard"))


# ---------- COMANDO PARA CRIAR O BANCO E O PRIMEIRO ADMIN ----------

@app.cli.command("trocar-senha")
@click.argument("username")
@click.argument("nova_senha")
def trocar_senha(username, nova_senha):
    """Roda: flask --app app trocar-senha admin sua-nova-senha"""
    admin = Admin.query.filter_by(username=username).first()
    if not admin:
        print(f"Usuário '{username}' não encontrado.")
        return
    admin.set_senha(nova_senha)
    db.session.commit()
    print(f"Senha do usuário '{username}' atualizada com sucesso!")


@app.cli.command("init-db")
def init_db():
    """Roda: flask --app app init-db"""
    db.create_all()

    if not Admin.query.filter_by(username="admin").first():
        admin = Admin(username="admin")
        admin.set_senha("mude-esta-senha")
        db.session.add(admin)
        db.session.commit()
        print("Banco criado e admin padrão inserido (usuário: admin / senha: mude-esta-senha)")
    else:
        print("Banco já existia.")


if __name__ == "__main__":
    app.run(debug=True)
