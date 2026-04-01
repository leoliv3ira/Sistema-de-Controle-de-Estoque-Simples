# IMPORTAÇÕES

#    -> Flask: cria o servidor web
#    -> render_template: envia o HTML para o navegador
#    -> request: pega os dados do formulário
#    -> redirect: redireciona a página
#    -> flash: mostra mensagens na tela
#    -> sqlite3: conecta com o banco de dados

from flask import Flask, render_template, request, redirect, flash
import sqlite3


# CONFIGURAÇÃO DA APLICAÇÃO
app = Flask(__name__)

# Chave secreta necessária para funcionamento do flash (sessão
app.secret_key = "chave_secreta"


# Função para conectar com o banco de dados
def conectar_bd():
    return sqlite3.connect("database.db")


# Criação do banco de dados e tabela
def criar_banco():
    conn = conectar_bd() # conn(variável de conexão)
    cursor = conn.cursor() # cursor(variável de controle e execução do SQL)

# criando a tabela caso ela nao exista 
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS produtos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        quantidade INTEGER NOT NULL
    )
    """)
# commit salva as mudanças , e close termina a conexão
    conn.commit()
    conn.close()


# ROTA PRINCIPAL (HOME)
@app.route("/", methods=["GET", "POST"])

# função que pega os produtos inseridos no formulário
def home():
    if request.method == "POST":
        nome = request.form.get("nome")
        quantidade = request.form.get("quantidade")
        
        # Verifica se os campos foram preenchidos
        if not nome or not quantidade:
            flash("Preencha todos os campos!", "erro")
            return redirect("/")
        # Verifica se quantidade é número
        try:
            quantidade = int(quantidade)
        except:
            flash("Quantidade inválida, cadastre novamente!", "erro")
            return redirect("/")
        if quantidade <= 0 :
            flash("Quantidade deve ser mior que zero, cadastre novamente!", "erro")
            return redirect("/")
        else:
            conn = conectar_bd()
            cursor = conn.cursor()

            # INSERÇÃO NO BANCO
            cursor.execute(
                "INSERT INTO produtos (nome, quantidade) VALUES(?, ?)",
                (nome, quantidade)
                )
            
            #BUSCAR PRODUTOS (GET)
            conn.commit()
            conn.close()

        # mensagem após função concluida
            flash("Produto cadastrado com sucesso!", "sucesso")

            return redirect("/")


    # NOVO: buscar produtos
    conn = conectar_bd()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM produtos")

    # retorna a lista de produtos do SELECT
    produtos = cursor.fetchall()

    conn.close()
    # envia dados para o HTML
    return render_template("index.html", produtos=produtos)


# DELETAR PRODUTO
@app.route("/deletar/<int:id>")
def deletar(id):
    conn = conectar_bd()
    cursor = conn.cursor()
    # comando SQL para deletar itens do banco
    cursor.execute("DELETE FROM produtos WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    flash("Produto deletado com sucesso!", "sucesso")

    return redirect("/")


# EDITAR PRODUTO
@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    conn = conectar_bd()
    cursor = conn.cursor()

    if request.method == "POST":
        nome = request.form.get("nome")
        quantidade = request.form.get("quantidade")

        # Comando SQL para editar itens do banco
        cursor.execute(
            "UPDATE produtos SET nome = ?, quantidade = ? WHERE id = ?",
            (nome, quantidade, id)
        )

        conn.commit()
        conn.close()

        flash("Produto atualizado com sucesso!", "sucesso")

        return redirect("/")

# GET carregar dados de produtos
    cursor.execute("SELECT * FROM produtos WHERE id = ?", (id,))
    produto = cursor.fetchone()

    conn.close()

    return render_template("editar.html", produtos=produto)



# EXECUÇÃO DA APLICAÇÃO
if __name__ == "__main__":
    # Garante que o banco será criado ao iniciar o sistema
    criar_banco()
    # Inicia o servidor Flask em modo debug
    app.run(debug=True)

