# database.py
import sqlite3
import os
import hashlib 
from datetime import datetime

DB_NAME = 'marmitas.db'

# --- DEFINIÇÃO DE ROLES ---
ROLES = ["Super Admin", "Admin", "User"] 
# --------------------------

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    """Cria/Verifica as tabelas. ATENÇÃO: Nova estrutura!"""
    conn = get_connection()
    cursor = conn.cursor()

    # --- Tabela de Usuários ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_completo TEXT, 
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'User' 
        )
    ''')
    
    # Adicionar a coluna 'nome_completo' se ela não existir
    try:
        cursor.execute("SELECT nome_completo FROM usuarios LIMIT 1")
    except sqlite3.OperationalError:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN nome_completo TEXT")

    # Cria o usuário 'superadmin' em MINÚSCULAS na primeira execução
    cursor.execute("SELECT COUNT(*) FROM usuarios WHERE username = 'superadmin'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO usuarios (nome_completo, username, password, role) VALUES (?, ?, ?, ?)", 
                       ('Super Administrador', 'superadmin', 'admin', 'Super Admin'))
        print("Usuário 'superadmin' criado com senha padrão 'admin' e ROLE 'Super Admin'.")

    # --- Tabela de Alunos ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            matricula TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            curso TEXT,
            ano_entrada INTEGER,
            edital TEXT,
            rfid_tag TEXT UNIQUE,
            tamanho_marmita TEXT NOT NULL DEFAULT 'Pequena'
        )
    ''')
    # Adicionar a coluna 'tamanho_marmita' se ela não existir
    try:
        cursor.execute("SELECT tamanho_marmita FROM alunos LIMIT 1")
    except sqlite3.OperationalError:
        cursor.execute("ALTER TABLE alunos ADD COLUMN tamanho_marmita TEXT NOT NULL DEFAULT 'Pequena'")

    # --- Tabela de Cursos ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cursos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT UNIQUE NOT NULL
        )
    ''')
    
    # --- Tabela de Importações ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS importacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_importacao DATETIME NOT NULL,
            nome_arquivo TEXT NOT NULL,
            total_linhas INTEGER,
            novas_solicitacoes INTEGER
        )
    ''')

    # --- Tabela de Configurações (TEMA) ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    
    # --- Tabela de Solicitações ---
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS solicitacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id INTEGER NOT NULL,
            importacao_id INTEGER NOT NULL,
            data_refeicao DATE NOT NULL,
            tipo_proteina TEXT NOT NULL, 
            data_chegada DATETIME,
            data_entrega DATETIME,
            FOREIGN KEY (aluno_id) REFERENCES alunos(id) ON DELETE CASCADE,
            FOREIGN KEY (importacao_id) REFERENCES importacoes(id) ON DELETE CASCADE,
            UNIQUE (aluno_id, data_refeicao) 
        )
    ''')

    cursor.execute("PRAGMA foreign_keys = ON")
    conn.commit()
    conn.close()
    print(f"Banco de dados '{DB_NAME}' verificado/criado com a NOVA ESTRUTURA.")

# --- FUNÇÕES DE PERSISTÊNCIA DE TEMA ---

def save_theme(theme_name):
    """Salva o tema atual no banco de dados."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)", 
        ('theme', theme_name)
    )
    conn.commit()
    conn.close()

def load_theme():
    """Carrega o último tema usado. Retorna 'litera' se não encontrar."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT value FROM config WHERE key = 'theme'")
        result = cursor.fetchone()
        return result['value'] if result else 'litera'
    except sqlite3.OperationalError:
        return 'litera'
    finally:
        conn.close()

# --- Funções de Usuário ---

def validate_login(username, password):
    """Valida o login consultando o banco com o username normalizado (minúsculas)."""
    conn = get_connection()
    cursor = conn.cursor()
    
    username_lower = username.lower() 
    
    cursor.execute("SELECT password FROM usuarios WHERE username = ?", (username_lower,))
    result = cursor.fetchone()
    conn.close()
    
    if result and result['password'] == password:
        return True
    return False

def get_user_info(username):
    """Retorna todas as informações do usuário, incluindo o nome completo."""
    conn = get_connection()
    cursor = conn.cursor()
    username_lower = username.lower()
    cursor.execute("SELECT id, nome_completo, username, role FROM usuarios WHERE username = ?", (username_lower,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def get_user_role(username):
    """Retorna o nível de acesso (role) do usuário."""
    info = get_user_info(username)
    return info['role'] if info else None

def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome_completo, username, role FROM usuarios ORDER BY role, username")
    users = cursor.fetchall()
    conn.close()
    return users

def add_user(nome_completo, username, password, role):
    conn = get_connection()
    cursor = conn.cursor()
    
    username_lower = username.strip().lower()
    
    try:
        cursor.execute(
            "INSERT INTO usuarios (nome_completo, username, password, role) VALUES (?, ?, ?, ?)",
            (nome_completo, username_lower, password, role)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise ValueError("Erro: Usuário já existe.")
    conn.close()

def update_user(user_id, nome_completo, username, password, role):
    conn = get_connection()
    cursor = conn.cursor()
    
    username_lower = username.strip().lower()
    
    try:
        if password:
            cursor.execute(
                "UPDATE usuarios SET nome_completo = ?, username = ?, password = ?, role = ? WHERE id = ?",
                (nome_completo, username_lower, password, role, user_id)
            )
        else:
            cursor.execute(
                "UPDATE usuarios SET nome_completo = ?, username = ?, role = ? WHERE id = ?",
                (nome_completo, username_lower, role, user_id)
            )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise ValueError("Erro: Nome de usuário já existe.")
    conn.close()
    
def delete_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usuarios WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

def get_user_by_id(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome_completo, username, role FROM usuarios WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user

# --- Funções de Aluno ---

def add_student(nome, matricula, email, curso, ano_entrada, edital, rfid_tag=None, tamanho_marmita='Pequena'):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO alunos (nome, matricula, email, curso, ano_entrada, edital, rfid_tag, tamanho_marmita)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (nome, matricula, email, curso, ano_entrada, edital, rfid_tag or None, tamanho_marmita)
        )
        conn.commit()
    except sqlite3.IntegrityError as e:
        conn.close()
        raise ValueError(f"Erro de integridade (Matrícula, Email ou RFID já existem): {e}")
    conn.close()


def update_student(id, nome, matricula, email, curso, ano_entrada, edital, rfid_tag=None, tamanho_marmita='Pequena'):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            UPDATE alunos SET 
            nome = ?, matricula = ?, email = ?, curso = ?, 
            ano_entrada = ?, edital = ?, rfid_tag = ?, tamanho_marmita = ?
            WHERE id = ?
            """,
            (nome, matricula, email, curso, ano_entrada, edital, rfid_tag or None, tamanho_marmita, id)
        )
        conn.commit()
    except sqlite3.IntegrityError as e:
        conn.close()
        raise ValueError(f"Erro de integridade (Matrícula, Email ou RFID já existem): {e}")
    conn.close()

def delete_student(id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM alunos WHERE id = ?", (id,))
    conn.commit()
    conn.close()

def get_all_students():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alunos ORDER BY nome")
    students = cursor.fetchall()
    conn.close()
    return students

def get_student_by_id(id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM alunos WHERE id = ?", (id,))
    student = cursor.fetchone()
    conn.close()
    return student

def get_student_by_rfid(rfid_tag):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, matricula, email FROM alunos WHERE rfid_tag = ?", (rfid_tag,))
    student = cursor.fetchone()
    conn.close()
    return student

def get_student_by_email(email):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, matricula, email FROM alunos WHERE email = ?", (email,))
    student = cursor.fetchone()
    conn.close()
    return student

# --- Funções de Curso ---

def get_all_cursos():
    """Retorna a lista de objetos Row (id, nome) para Treeview."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome FROM cursos ORDER BY id ASC") 
    cursos = cursor.fetchall()
    conn.close()
    return cursos

def get_all_cursos_names():
    """Retorna lista de strings (nomes) para Combobox."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nome FROM cursos ORDER BY nome")
    cursos = [c['nome'] for c in cursor.fetchall()] 
    conn.close()
    return cursos

def add_curso(nome):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO cursos (nome) VALUES (?)", (nome,))
        conn.commit()
        conn.close()
        return True, "Curso adicionado com sucesso."
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Erro: Curso já existe."
    except Exception as e:
        conn.close()
        return False, f"Erro: {e}"

def delete_curso(nome):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cursos WHERE nome = ?", (nome,))
    conn.commit()
    conn.close()

# --- Funções de Importação ---

def insert_import_log(nome_arquivo, total_linhas, novas_solicitacoes):
    conn = get_connection()
    cursor = conn.cursor()
    data_importacao = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute(
        """
        INSERT INTO importacoes (data_importacao, nome_arquivo, total_linhas, novas_solicitacoes)
        VALUES (?, ?, ?, ?)
        """,
        (data_importacao, nome_arquivo, total_linhas, novas_solicitacoes)
    )
    import_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return import_id

def insert_solicitacao(aluno_id, import_id, data_refeicao, tipo_proteina):
    """
    Insere uma nova solicitação de marmita.
    Retorna True em caso de sucesso, False se for duplicada.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO solicitacoes (aluno_id, importacao_id, data_refeicao, tipo_proteina)
            VALUES (?, ?, ?, ?)
            """,
            (aluno_id, import_id, data_refeicao, tipo_proteina)
        )
        conn.commit()
        conn.close()
        return True # Sucesso
    except sqlite3.IntegrityError:
        # Duplicata (aluno_id e data_refeicao já existem)
        conn.close()
        return False 
    except Exception as e:
        conn.close()
        raise e

def get_all_imports():
    """Busca todos os registros de importação."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM importacoes ORDER BY data_importacao DESC")
    imports = cursor.fetchall()
    conn.close()
    return imports

def get_solicitacoes_by_import_id(importacao_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            s.data_refeicao, s.tipo_proteina, s.data_chegada, s.data_entrega,
            a.nome, a.matricula
        FROM solicitacoes s
        JOIN alunos a ON s.aluno_id = a.id
        WHERE s.importacao_id = ?
        ORDER BY a.nome
    """, (importacao_id,))
    solicitacoes = cursor.fetchall()
    conn.close()
    return solicitacoes

# --- Funções de Validação (Chegada/Entrega) ---

def process_rfid_chegada(rfid_tag):
    conn = get_connection()
    cursor = conn.cursor()
    hoje = datetime.now().strftime('%Y-%m-%d')
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    aluno = get_student_by_rfid(rfid_tag)
    if not aluno:
        conn.close()
        return "NAO_CADASTRADO", f"RFID ({rfid_tag}) não cadastrado para nenhum aluno."
    
    aluno_id = aluno['id']
    
    cursor.execute(
        "SELECT id, data_chegada FROM solicitacoes WHERE aluno_id = ? AND data_refeicao = ?",
        (aluno_id, hoje)
    )
    solicitacao = cursor.fetchone()

    if not solicitacao:
        conn.close()
        return "NAO_SOLICITADO", f"Aluno: {aluno['nome']}. Nenhuma marmita solicitada para hoje ({hoje})."

    solicitacao_id = solicitacao['id']
    
    if solicitacao['data_chegada']:
        conn.close()
        data_chegada = datetime.strptime(solicitacao['data_chegada'], '%Y-%m-%d %H:%M:%S').strftime('%H:%M:%S')
        return "JA_VALIDADO", f"Aluno: {aluno['nome']}. Chegada já validada hoje às {data_chegada}."
        
    try:
        cursor.execute(
            "UPDATE solicitacoes SET data_chegada = ? WHERE id = ?",
            (agora, solicitacao_id)
        )
        conn.commit()
        conn.close()
        return "SUCESSO", f"CHEGADA de {aluno['nome']} confirmada às {datetime.now().strftime('%H:%M:%S')}."
    except Exception as e:
        conn.close()
        return "ERRO_DB", f"Erro ao registrar chegada: {e}"

def process_rfid_entrega(rfid_tag):
    conn = get_connection()
    cursor = conn.cursor()
    hoje = datetime.now().strftime('%Y-%m-%d')
    agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    aluno = get_student_by_rfid(rfid_tag)
    if not aluno:
        conn.close()
        return "NAO_CADASTRADO", f"RFID ({rfid_tag}) não cadastrado para nenhum aluno."
    
    aluno_id = aluno['id']
    
    cursor.execute(
        "SELECT id, data_chegada, data_entrega, tipo_proteina FROM solicitacoes WHERE aluno_id = ? AND data_refeicao = ?",
        (aluno_id, hoje)
    )
    solicitacao = cursor.fetchone()

    if not solicitacao:
        conn.close()
        return "NAO_SOLICITADO", f"Aluno: {aluno['nome']}. Nenhuma marmita solicitada para hoje ({hoje})."

    solicitacao_id = solicitacao['id']
    
    if not solicitacao['data_chegada']:
        conn.close()
        return "ALERTA", f"Aluno: {aluno['nome']}. Chegada não confirmada. Validação de Chegada pendente."

    if solicitacao['data_entrega']:
        conn.close()
        data_entrega = datetime.strptime(solicitacao['data_entrega'], '%Y-%m-%d %H:%M:%S').strftime('%H:%M:%S')
        return "JA_VALIDADO", f"Aluno: {aluno['nome']}. Entrega já efetuada hoje às {data_entrega}."
        
    try:
        cursor.execute(
            "UPDATE solicitacoes SET data_entrega = ? WHERE id = ?",
            (agora, solicitacao_id)
        )
        conn.commit()
        conn.close()
        return "SUCESSO", f"ENTREGA de marmita ({solicitacao['tipo_proteina']}) para {aluno['nome']} confirmada às {datetime.now().strftime('%H:%M:%S')}."
    except Exception as e:
        conn.close()
        return "ERRO_DB", f"Erro ao registrar entrega: {e}"

# --- Funções de Dashboard ---

def get_dashboard_stats_hoje():
    conn = get_connection()
    cursor = conn.cursor()
    hoje = datetime.now().strftime('%Y-%m-%d')
    
    cursor.execute(
        "SELECT COUNT(id) FROM solicitacoes WHERE data_refeicao = ?",
        (hoje,)
    )
    solicitados = cursor.fetchone()[0]
    
    cursor.execute(
        "SELECT COUNT(id) FROM solicitacoes WHERE data_refeicao = ? AND data_chegada IS NOT NULL",
        (hoje,)
    )
    chegadas = cursor.fetchone()[0]
    
    cursor.execute(
        "SELECT COUNT(id) FROM solicitacoes WHERE data_refeicao = ? AND data_entrega IS NOT NULL",
        (hoje,)
    )
    entregas = cursor.fetchone()[0]
    
    conn.close()
    return solicitados, chegadas, entregas

def get_solicitacoes_hoje_com_status():
    """
    Retorna a lista de alunos que solicitaram marmita hoje com status de chegada/entrega.
    Usada para o painel em tempo real na MainScreen.
    """
    conn = get_connection()
    cursor = conn.cursor()
    hoje = datetime.now().strftime('%Y-%m-%d')
    
    cursor.execute(f"""
        SELECT 
            a.nome, 
            a.matricula,
            a.tamanho_marmita,
            s.tipo_proteina,
            s.data_chegada IS NOT NULL AS checada,
            s.data_entrega IS NOT NULL AS entregue
        FROM solicitacoes s
        JOIN alunos a ON s.aluno_id = a.id
        WHERE s.data_refeicao = ?
        ORDER BY a.nome
    """, (hoje,))
    
    data = cursor.fetchall()
    conn.close()
    return data

# --- Funções de Relatório ---

def get_monthly_report_data(month_year_str):
    conn = get_connection()
    cursor = conn.cursor()
    query = """
        SELECT 
            a.nome, a.matricula, a.email,
            (SELECT COUNT(*) 
             FROM solicitacoes s 
             WHERE s.aluno_id = a.id AND STRFTIME('%Y-%m', s.data_refeicao) = ?) AS total_solicitadas,
            (SELECT COUNT(*) 
             FROM solicitacoes s 
             WHERE s.aluno_id = a.id AND STRFTIME('%Y-%m', s.data_refeicao) = ? AND s.data_chegada IS NOT NULL) AS total_chegadas,
            (SELECT COUNT(*) 
             FROM solicitacoes s 
             WHERE s.aluno_id = a.id AND STRFTIME('%Y-%m', s.data_refeicao) = ? AND s.data_entrega IS NOT NULL) AS total_entregas,
            -- CORREÇÃO PARA O ERRO DO PDF: total_confirmadas
            (SELECT COUNT(*) 
             FROM solicitacoes s 
             WHERE s.aluno_id = a.id AND STRFTIME('%Y-%m', s.data_refeicao) = ? AND s.data_chegada IS NOT NULL) AS total_confirmadas
        FROM alunos a
        WHERE a.id IN (
            SELECT DISTINCT aluno_id FROM solicitacoes WHERE STRFTIME('%Y-%m', data_refeicao) = ?
        )
        ORDER BY a.nome
    """
    params = (month_year_str, month_year_str, month_year_str, month_year_str, month_year_str)
    cursor.execute(query, params)
    report_data = cursor.fetchall()
    conn.close()
    return report_data

if __name__ == '__main__':
    create_tables()