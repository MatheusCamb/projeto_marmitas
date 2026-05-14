# logic/importer.py
import pandas as pd
from database import get_connection
from datetime import datetime
import os

COL_DATA = "Carimbo de data/hora"
COL_EMAIL = "Endereço de e-mail"
COL_PROTEINA = "PROTEINA"

def import_forms_sheet(filepath):
    """
    Processa a planilha do Forms, registra a importação e insere no banco
    usando uma transação única.
    """
    
    try:
        # Lendo o arquivo (XLSX ou CSV)
        if filepath.endswith('.xlsx'):
            df = pd.read_excel(filepath)
        elif filepath.endswith('.csv'):
            # Lógica de tentativa de delimitadores para CSV (Prioriza ponto e vírgula)
            try:
                # 1. Tenta Delimitador PONTO E VÍRGULA (Comum no Brasil) com UTF-8
                df = pd.read_csv(filepath, encoding='utf-8', sep=';')
            except Exception:
                try:
                    # 2. Tenta Delimitador PONTO E VÍRGULA com LATIN1 (para problemas de acentuação)
                    df = pd.read_csv(filepath, encoding='latin1', sep=';')
                except Exception:
                    # 3. Se falhar, tenta Delimitador VÍRGULA (Padrão Americano) com UTF-8
                    df = pd.read_csv(filepath, encoding='utf-8', sep=',')
        else:
            raise ValueError("Formato de arquivo não suportado (use .xlsx ou .csv)")
    except Exception as e:
        return {"error": f"Erro ao ler o arquivo: {e}"}

    # 1. Limpa e normaliza os nomes das colunas
    df.columns = [col.strip() for col in df.columns] 
    
    COLUNAS_ESPERADAS = [COL_DATA, COL_EMAIL, COL_PROTEINA]
    colunas_lidas = set(df.columns)
    
    # 2. Verifica a existência das colunas
    if not set(COLUNAS_ESPERADAS).issubset(colunas_lidas):
        # Retorna o erro de coluna com a primeira coluna lida para diagnóstico
        primeira_coluna = df.columns[0] if len(df.columns) > 0 else "NENHUMA"
        return {
            "error": (
                f"Erro: A planilha não contém as colunas esperadas.\n\n"
                f"Esperadas: {COLUNAS_ESPERADAS}\n"
                f"Primeira coluna lida: '{primeira_coluna}'"
            )
        }
    
    # 3. TRATAMENTO DE DATA CRÍTICO
    try:
        # Converte a coluna inteira para datetime, substituindo formatos inválidos por NaT
        df[COL_DATA] = pd.to_datetime(df[COL_DATA], errors='coerce')
        # Remove linhas com datas inválidas (NaT)
        df.dropna(subset=[COL_DATA], inplace=True)
        
    except Exception as e:
        return {"error": f"Erro crítico na conversão de datas (coluna '{COL_DATA}'): {e}"}
    
    # Verifica se restou alguma linha após a limpeza de datas inválidas
    if df.empty:
         return {"error": "Nenhuma linha válida restou. Certifique-se de que a coluna 'Carimbo de data/hora' não está vazia ou com formato inválido."}
         
    # Fim do tratamento de data
    
    conn = get_connection()
    cursor = conn.cursor()

    novas_solicitacoes = 0
    solicitacoes_duplicadas = 0
    emails_nao_encontrados = []
    solicitacoes_para_inserir = []

    try:
        for index, row in df.iterrows():
            try:
                email = str(row[COL_EMAIL]).strip()
                tipo_proteina = str(row[COL_PROTEINA])
                
                # data_solicitacao_dt JÁ é um Timestamp (datetime) do Pandas
                data_solicitacao_dt = row[COL_DATA]
                
                # Formata para strings para inserção no SQLite
                data_solicitacao_str = data_solicitacao_dt.strftime('%Y-%m-%d %H:%M:%S')
                data_refeicao_str = data_solicitacao_dt.strftime('%Y-%m-%d')
                
            except Exception as e:
                # Esta linha ignora o registro no caso de algum erro de conversão residual
                print(f"Erro ao ler dados na linha {index}: {e}")
                continue 

            # 4. Lógica de Inserção no Banco de Dados
            cursor.execute("SELECT id FROM alunos WHERE email = ?", (email,))
            aluno_result = cursor.fetchone()

            if aluno_result:
                aluno_id = aluno_result['id']
                cursor.execute(
                    "SELECT id FROM solicitacoes WHERE aluno_id = ? AND data_refeicao = ?",
                    (aluno_id, data_refeicao_str) 
                )
                if not cursor.fetchone():
                    solicitacoes_para_inserir.append(
                        (aluno_id, data_solicitacao_str, data_refeicao_str, tipo_proteina) 
                    )
                    novas_solicitacoes += 1
                else:
                    solicitacoes_duplicadas += 1
            else:
                if email not in emails_nao_encontrados:
                    emails_nao_encontrados.append(email)

        # 5. Inserção do Log de Importação
        filename = os.path.basename(filepath)
        
        cursor.execute(
            """INSERT INTO importacoes (data_importacao, nome_arquivo, total_linhas, novas_solicitacoes)
               VALUES (DATETIME('now', 'localtime'), ?, ?, ?)""",
            (filename, len(df), novas_solicitacoes)
        )
        importacao_id = cursor.lastrowid 

        # 6. Inserção em Massa das Solicitações
        if novas_solicitacoes > 0:
            insert_batch = [
                (s[0], importacao_id, s[1], s[2], s[3]) 
                for s in solicitacoes_para_inserir
            ]
            cursor.executemany(
                """INSERT INTO solicitacoes 
                   (aluno_id, importacao_id, data_solicitacao, data_refeicao, tipo_proteina)
                   VALUES (?, ?, ?, ?, ?)""",
                insert_batch
            )
        
        conn.commit()
            
    except Exception as e:
        conn.rollback() 
        return {"error": f"Erro ao salvar no banco: {e}"}
    finally:
        conn.close() 
            
    # Retorna o resultado da importação
    return {
        "total_linhas": len(df), 
        "novas_solicitacoes": novas_solicitacoes, 
        "solicitacoes_duplicadas": solicitacoes_duplicadas,
        "emails_nao_encontrados": emails_nao_encontrados
    }