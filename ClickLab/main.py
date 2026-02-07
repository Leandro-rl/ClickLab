from flask import Flask, render_template, request, redirect, flash, session, g
import sqlite3
import hashlib
import os
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = '123'
app.config['DATABASE'] = 'laboratorio.db'



#BANCO DE DADOS ↓ ↓ ↓ ↓ 

#Função para conectar ao banco de dados
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory=sqlite3.Row
    return g.db

#Função para fechar o banco de dados
@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()
        
# salting + hashlib ↓

#encripta a senha com salt aleatorio
def hash_senha(senha):
    salt = os.urandom(32)
    senha_hash = hashlib.sha256(salt + senha.encode()).hexdigest()
    return salt.hex(), senha_hash

# verifica a tentativa de login em relacao ao hash armazenado
def verificar_senha(login, senha_tentativa):
    db = get_db()
    cur = db.execute("SELECT salt, senha_hash FROM identificador WHERE login = ?"), (login)
    result = cur.fetchone()

    if result is None:
        return False
    
    salt_guardado = result['salt']
    hash_guardado = result['senha_hash']
    
# encripta a tentativa de senha com o salt guardado acima ↑
    salt = bytes.fromhex(salt_guardado)
    senha_hash = hashlib.sha256(salt + senha_tentativa.encode()).hexdigest()
    
# compara com o hash guardado ↓
    return senha_hash == hash_guardado

#Criação da tabela do banco de dados
def create_table():
    db = get_db()
    db.execute('''
        CREATE TABLE IF NOT EXISTS identificador(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT NOT NULL,
            senha TEXT NOT NULL,
            perm TEXT NOT NULL,
            salt TEXT NOT NULL,
            senha_hash TEXT NOT NULL
        );    
    ''')

    db.execute('''
        CREATE TABLE IF NOT EXISTS acessos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT NOT NULL,
            tipo TEXT NOT NULL,
            data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')

    db.execute('''
        CREATE TABLE IF NOT EXISTS forum (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            relatorio TEXT NOT NULL,
            login TEXT NOT NULL
        );
    ''')

#Verifica se a tabela esta vazia e insere os registros na tabela
    cur = db.execute("SELECT COUNT(*) FROM identificador")
    count = cur.fetchone()[0]

    if count == 0:
        # encripta a senha padrao e gera o salt
        salt, senha_hash = hash_senha('hostclicklab')
        db.execute(
            "INSERT INTO identificador (login, senha, perm, salt, senha_hash) VALUES (?, ?, ?, ?, ?)",
            ('diretor', 'hostclicklab', 'diretor', salt, senha_hash),
        )
        db.execute(
            "INSERT INTO identificador (login, senha, perm, salt, senha_hash) VALUES (?, ?, ?, ?, ?)",
            ('supervisor', 'hostclicklab', 'supervisor', salt, senha_hash),
        )
        db.execute(
            "INSERT INTO identificador (login, senha, perm, salt, senha_hash) VALUES (?, ?, ?, ?, ?)",
            ('pesquisador', 'hostclicklab', 'pesquisador', salt, senha_hash),
        )
        db.commit()

#Executa a função create table
with app.app_context():
    create_table()



#CRUD ↓ ↓ ↓ ↓  

#Pegar todos os login da database
def pegar_login():
    db = get_db()
    cur = db.execute("SELECT * FROM identificador")
    registros = cur.fetchall()
    return registros

#Atualizar os logins
def atualizar_login(id, login, senha, perm, salt, senha_hash):
    db = get_db()
    db.execute(
        "UPDATE identificador SET login = ?, senha = ?, perm = ?, salt = ?, senha_hash = ? WHERE id = ?", 
        (login,senha,perm,salt,senha_hash,id)
    )
    db.commit()

#Deletar os logins
def deletar_login(id):
    db = get_db()
    db.execute(
        "DELETE FROM identificador WHERE id = ?", 
        (id,)
    )
    db.commit()

    
#Verifica se login e senha sao válidos
# def checar_login(login, senha, perm):
#     db = get_db()
#     cur = db.execute("SELECT * FROM identificador WHERE login = ? AND senha = ? AND perm = ?", (login,senha,perm))
#     return cur.fetchone()

#Registro de acesso data e hora
def registrar_acesso(login, tipo):
    db = get_db()
    db.execute(
        "INSERT INTO acessos (login, tipo, data_hora) VALUES (?, ?, ?)",
        (login, tipo, datetime.now())
    )
    db.commit()




#Função para verificar qual profissional que esta entrando
def diretor(login, senha):
    db = get_db()
    cur = db.execute(
        "SELECT * FROM identificador WHERE login = ? AND senha = ? AND perm = ?",
        (login, senha, 'diretor')
    )
    return cur.fetchone()
def supervisor(login, senha):
    db = get_db()
    cur = db.execute(
        "SELECT * FROM identificador WHERE login = ? AND senha = ? AND perm = ?",
        (login, senha, 'supervisor')
    )
    return cur.fetchone()
def pesquisador(login, senha):
    db = get_db()
    cur = db.execute(
        "SELECT * FROM identificador WHERE login = ? AND senha = ? AND perm = ?",
        (login, senha, 'pesquisador')
    )
    return cur.fetchone()




#FORUM

#Pegar todos os relatorios da database
def pegar_relatorios():
    db = get_db()
    cur = db.execute("SELECT * FROM forum")
    relatorios = cur.fetchall()
    return relatorios

#Atualizar os relatorios
def atualizar_relatorios(id, titulo, relatorio):
    db = get_db()
    db.execute(
        "UPDATE forum SET titulo = ?, relatorio = ? WHERE id = ?",
        (titulo, relatorio, id)
    )
    db.commit()

#Deletar os relatorios
def deletar_relatorios(id):
    db = get_db()
    db.execute(
        "DELETE FROM forum WHERE id = ?", 
        (id,)
    )
    db.commit()



#LOGIN
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/historicoAcessos', methods=['POST'])
def historicoAcessos():
    login = request.form.get('login')
    senha = request.form.get('senha')
    perm = request.form.get('funcao')

    if perm == 'diretor' and diretor(login, senha):
        session['diretor'] = login 
        registrar_acesso(login, 'Entrada') 
        return redirect('/cadastro')
    elif perm == 'supervisor' and supervisor(login,senha):
        session['supervisor'] = login 
        registrar_acesso(login, 'Entrada') 
        return redirect('/acessos')
    elif perm == 'pesquisador' and pesquisador(login,senha):
        session['pesquisador'] = login 
        registrar_acesso(login, 'Entrada') 
        return redirect('/forum')
    else:
        flash('Dados Inválidos', 'error')
        registrar_acesso(login, 'Acesso Negado!')
        return redirect('/')




#CADASTRO CRUD
@app.route('/cadastro')
def Cadastro():
    if 'diretor' not in session:
        return redirect('/logout')
    registros = pegar_login()
    return render_template('cadastro.html', registros=registros)
    
@app.route('/cadastrar', methods=['POST'])
def Cadastrar():
    identificador = request.form.get('identificador')
    senha = request.form.get('senha')
    perm = request.form.get('funcao')
    
    # encripta a senha antes de armazenar
    salt, senha_hash = hash_senha(senha)

    db = get_db()
    db.execute(
        "INSERT INTO identificador (login, senha, perm, salt, senha_hash) VALUES (?, ?, ?, ?, ?)",
        (identificador, senha, perm, salt, senha_hash))
    
    db.commit()
    flash(f'{perm} cadastrado com sucesso!')
    return redirect('cadastro')

@app.route('/atualizar/<int:id>', methods=['POST'])
def atualizar(id):
    login = request.form.get('identificador')
    senha = request.form.get('senha')
    perm = request.form.get('funcao')

    salt, senha_hash = hash_senha(senha)

    if not senha == '':
        atualizar_login(id, login, senha, perm, salt, senha_hash)
    else:
        db = get_db()
        db.execute(
            "UPDATE identificador SET login = ?, perm = ? WHERE id = ?", 
            (login, perm, id)
        )
        db.commit()
    flash(f'{login} atualizado com sucesso!')
    return redirect('/cadastro')


@app.route('/deletar/<int:id>', methods=['POST'])
def deletar(id):
    deletar_login(id)
    flash(f'Deletado com sucesso!')
    return redirect('/cadastro')




#ACESSO DATA E HORA
@app.route('/acessos')
def acessos():
    if 'supervisor' not in session and 'diretor' not in session:
        return redirect('/logout')
    login_atual = session.get('diretor') or session.get('supervisor')
    db = get_db()

    cur = db.execute("SELECT login, tipo, data_hora FROM acessos ORDER BY data_hora DESC")
    historico = cur.fetchall()
    historico_formatado = []
    for reg in historico:
        data_formatada = reg['data_hora'].strftime('%d/%m/%Y %H:%M:%S')
        historico_formatado.append({
            'login': reg['login'],
            'tipo': reg['tipo'],
            'data_hora': data_formatada
        })

    return render_template('acessos.html', login=login_atual, historico=historico_formatado)




#FUNCIONALIDADES FORUM
@app.route('/forum')
def forum():
    if 'pesquisador' not in session and 'supervisor' not in session and 'diretor' not in session:
        return redirect('/logout')
    login_atual = session.get('diretor') or session.get('supervisor') or session.get('pesquisador')

    relatorios = pegar_relatorios()
    return render_template('forum.html', login=login_atual, relatorios=relatorios)


@app.route('/adicionar', methods=['POST'])
def adicionarForum():
    titulo = request.form.get('titulo')
    relatorio = request.form.get('relatorio')
    login_atual = session.get('diretor') or session.get('supervisor') or session.get('pesquisador')

    db = get_db()
    db.execute(
        "INSERT INTO forum (titulo, relatorio, login) VALUES (?, ?, ?)",
        (titulo, relatorio, login_atual))
    
    db.commit()
    
    flash(f'Relatorio Adicionado!')
    return redirect('forum')


@app.route('/atualizarRel/<int:id>', methods=['POST'])
def atualizarRel(id):
    titulo = request.form.get('titulo')
    relatorio = request.form.get('relatorio')


    db = get_db()
    db.execute(
        "UPDATE forum SET titulo = ?, relatorio = ? WHERE id = ?", 
        (titulo, relatorio, id)
    )
    db.commit()

    flash(f'{titulo} atualizado com sucesso!')
    return redirect('/forum')


@app.route('/deletarRel/<int:id>', methods=['POST'])
def deletarRel(id):
    deletar_relatorios(id)
    flash(f'Deletado com sucesso!')
    return redirect('/forum')



#SAIR
@app.route('/logout')
def logout():
    login = session.get('diretor') or session.get('supervisor') or session.get('pesquisador')
    if login:
        registrar_acesso(login, 'Saída')
    session.pop('diretor', None)
    session.pop('supervisor', None)
    session.pop('pesquisador', None)
    return redirect('/')











#Desativar modo debug

if __name__ == '__main__':
    app.run(debug=True)