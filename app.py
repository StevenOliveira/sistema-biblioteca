import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'chave-secreta-biblioteca'
DB_NAME = 'biblioteca.db'

def conectar():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with conectar() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS livros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                autor TEXT NOT NULL,
                categoria TEXT NOT NULL,
                disponivel INTEGER NOT NULL DEFAULT 1
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS emprestimos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                livro_id INTEGER NOT NULL,
                leitor TEXT NOT NULL,
                data_emprestimo TEXT NOT NULL,
                data_devolucao TEXT,
                status TEXT NOT NULL DEFAULT 'Em andamento',
                FOREIGN KEY (livro_id) REFERENCES livros (id)
            )
        ''')
        conn.commit()

@app.route('/')
def index():
    busca = request.args.get('busca', '').strip()
    with conectar() as conn:
        if busca:
            livros = conn.execute(
                "SELECT * FROM livros WHERE titulo LIKE ? OR autor LIKE ? ORDER BY id DESC",
                (f'%{busca}%', f'%{busca}%')
            ).fetchall()
        else:
            livros = conn.execute("SELECT * FROM livros ORDER BY id DESC").fetchall()

        emprestimos = conn.execute('''
            SELECT e.id, l.titulo, e.leitor, e.data_emprestimo, e.data_devolucao, e.status
            FROM emprestimos e
            JOIN livros l ON l.id = e.livro_id
            ORDER BY e.id DESC
        ''').fetchall()

    return render_template('index.html', livros=livros, emprestimos=emprestimos, busca=busca)

@app.route('/cadastrar_livro', methods=['POST'])
def cadastrar_livro():
    titulo = request.form['titulo'].strip()
    autor = request.form['autor'].strip()
    categoria = request.form['categoria'].strip()

    if not titulo or not autor or not categoria:
        flash('Preencha todos os campos para cadastrar o livro.', 'erro')
        return redirect(url_for('index'))

    with conectar() as conn:
        conn.execute(
            "INSERT INTO livros (titulo, autor, categoria, disponivel) VALUES (?, ?, ?, 1)",
            (titulo, autor, categoria)
        )
        conn.commit()
    flash(f'Livro "{titulo}" cadastrado com sucesso!', 'sucesso')
    return redirect(url_for('index'))

@app.route('/emprestar/<int:livro_id>', methods=['POST'])
def emprestar(livro_id):
    leitor = request.form['leitor'].strip()
    if not leitor:
        flash('Informe o nome do leitor para registrar o empréstimo.', 'erro')
        return redirect(url_for('index'))

    with conectar() as conn:
        livro = conn.execute("SELECT * FROM livros WHERE id = ?", (livro_id,)).fetchone()
        if not livro or livro['disponivel'] == 0:
            flash('Este livro não está disponível para empréstimo.', 'erro')
            return redirect(url_for('index'))

        data_atual = datetime.now().strftime('%d/%m/%Y %H:%M')
        conn.execute(
            "INSERT INTO emprestimos (livro_id, leitor, data_emprestimo, status) VALUES (?, ?, ?, 'Em andamento')",
            (livro_id, leitor, data_atual)
        )
        conn.execute("UPDATE livros SET disponivel = 0 WHERE id = ?", (livro_id,))
        conn.commit()

    flash(f'Empréstimo registrado para {leitor}!', 'sucesso')
    return redirect(url_for('index'))

@app.route('/devolver/<int:emprestimo_id>', methods=['POST'])
def devolver(emprestimo_id):
    with conectar() as conn:
        emp = conn.execute("SELECT * FROM emprestimos WHERE id = ?", (emprestimo_id,)).fetchone()
        if emp and emp['status'] == 'Em andamento':
            data_dev = datetime.now().strftime('%d/%m/%Y %H:%M')
            conn.execute(
                "UPDATE emprestimos SET status = 'Devolvido', data_devolucao = ? WHERE id = ?",
                (data_dev, emprestimo_id)
            )
            conn.execute("UPDATE livros SET disponivel = 1 WHERE id = ?", (emp['livro_id'],))
            conn.commit()
            flash('Livro devolvido e disponível novamente no acervo!', 'sucesso')
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)