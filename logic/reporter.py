# logic/reporter.py
from fpdf import FPDF
from datetime import datetime
import os
import locale

# Configura o locale para português para formatar o mês corretamente
try:
    locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_TIME, 'Portuguese_Brazil.1252')
    except:
        print("Aviso: Locale 'pt_BR' não encontrado. O mês pode ficar em inglês.")


class PDF(FPDF):
    def __init__(self, month_title, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.month_title = month_title

    def header(self):
        # Logo (opcional - descomente para usar)
        # self.image('logo.png', 10, 8, 33)
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Relatório Mensal de Refeições', 0, 1, 'C')
        self.set_font('Arial', 'I', 12)
        self.cell(0, 10, self.month_title, 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')
        self.cell(0, 10, f'Gerado em: {datetime.now().strftime("%d/%m/%Y %H:%M")}', 0, 0, 'R')

def create_report(month_year_str, data, save_path):
    """
    Gera o PDF com os dados do relatório.
    :param month_year_str: String 'YYYY-MM'
    :param data: Lista de rows do banco de dados
    :param save_path: Caminho completo para salvar o .pdf
    """
    
    try:
        # Tenta formatar a data para o título (ex: Novembro de 2025)
        report_title_date = datetime.strptime(month_year_str, '%Y-%m').strftime('%B de %Y').capitalize()
    except Exception as e:
        print(f"Erro de formatação de data: {e}")
        report_title_date = month_year_str

    pdf = PDF(month_title=report_title_date, orientation='L') # 'L' para paisagem (Landscape)
    pdf.add_page()
    
    # Cabeçalho da Tabela
    pdf.set_font('Arial', 'B', 10)
    pdf.set_fill_color(230, 230, 230) # Cor de fundo cinza claro
    
    # Larguras das colunas (total 277mm em paisagem)
    col_width_nome = 100
    col_width_matricula = 40
    col_width_email = 77
    col_width_num = 30
    
    pdf.cell(col_width_nome, 7, 'Aluno', 1, 0, 'C', True)
    pdf.cell(col_width_matricula, 7, 'Matrícula', 1, 0, 'C', True)
    pdf.cell(col_width_email, 7, 'Email', 1, 0, 'C', True)
    pdf.cell(col_width_num, 7, 'Solicitadas', 1, 0, 'C', True)
    pdf.cell(col_width_num, 7, 'Confirmadas', 1, 1, 'C', True)

    # Dados da Tabela
    pdf.set_font('Arial', '', 9)
    total_geral_solicitadas = 0
    total_geral_confirmadas = 0
    
    for row in data:
        total_geral_solicitadas += row['total_solicitadas']
        total_geral_confirmadas += row['total_confirmadas']
        
        # Trunca nomes/emails longos para não quebrar a célula
        nome_aluno = (row['nome'][:55] + '...') if len(row['nome']) > 55 else row['nome']
        email_aluno = (row['email'][:45] + '...') if len(row['email']) > 45 else row['email']
        matricula = row['matricula'] or 'N/A'

        pdf.cell(col_width_nome, 6, nome_aluno, 1, 0)
        pdf.cell(col_width_matricula, 6, matricula, 1, 0, 'L')
        pdf.cell(col_width_email, 6, email_aluno, 1, 0)
        pdf.cell(col_width_num, 6, str(row['total_solicitadas']), 1, 0, 'C')
        pdf.cell(col_width_num, 6, str(row['total_confirmadas']), 1, 1, 'C')

    # Linha de Totais
    pdf.set_font('Arial', 'B', 10)
    total_label_width = col_width_nome + col_width_matricula + col_width_email
    pdf.cell(total_label_width, 7, 'TOTAL GERAL', 1, 0, 'R', True)
    pdf.cell(col_width_num, 7, str(total_geral_solicitadas), 1, 0, 'C', True)
    pdf.cell(col_width_num, 7, str(total_geral_confirmadas), 1, 1, 'C', True)

    # Salva o arquivo
    try:
        pdf.output(save_path)
        return True, save_path
    except Exception as e:
        # Tenta fechar o arquivo se der erro de permissão
        try:
            pdf.close()
        except:
            pass
        return False, f"Erro ao salvar o PDF: {e}\n(Verifique se o arquivo já está aberto)"