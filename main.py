import mysql.connector
from mysql.connector import Error
import uuid 

def conectar_banco():
    try:
        conexao = mysql.connector.connect(
            host="localhost",       
            user="root",            
            password="ch2006", 
            database="planora"
        )
        if conexao.is_connected():
            return conexao
    except Error as e:
        print(f"Erro ao conectar ao MySQL: {e}")
        return None

# gerar o link:
def gerar_link_evento(nome_evento):
    codigo_unico = str(uuid.uuid4())[:8]
    return f"planora.com/evento/{codigo_unico}"

# ============
# ORGANIZADOR
# ============

def criar_conta(conexao):
    print("\n--- CRIAR NOVA CONTA (ORGANIZADOR) ---")
    nome = input("Nome completo: ")
    email = input("E-mail: ")
    senha = input("Senha: ")
    
    cursor = conexao.cursor()
    try:
        sql = "INSERT INTO pl_users (nome_users, email_users, senha) VALUES (%s, %s, %s)"
        cursor.execute(sql, (nome, email, senha))
        conexao.commit()
        print(f"\n✓ Conta criada com sucesso para {nome}! Faça o login para continuar.")
    except Error as e:
        print(f"\n✗ Erro ao criar conta (E-mail já pode estar em uso): {e}")
    finally:
        cursor.close()

def fazer_login(conexao):
    print("\n--- LOGIN (ORGANIZADOR) ---")
    email = input("E-mail: ")
    senha = input("Senha: ")
    
    cursor = conexao.cursor(dictionary=True)
    sql = "SELECT * FROM pl_users WHERE email_users = %s AND senha = %s"
    cursor.execute(sql, (email, senha))
    usuario = cursor.fetchone()
    cursor.close()
    
    if usuario:
        print(f"\n✓ Login realizado com sucesso! Seja bem-vindo, {usuario['nome_users']}.")
        menu_usuario_logado(conexao, usuario)
    else:
        print("\n✗ E-mail ou senha incorretos.")

def menu_usuario_logado(conexao, usuario):
    while True:
        print(f"\n--- PAINEL PLANORA ({usuario['nome_users']}) ---")
        print("1. Criar Novo Evento")
        print("2. Ver Meus Eventos")
        print("3. Ver Convidados de um Evento")  # Nova opção adicionada aqui
        print("4. Apagar um Evento")
        print("5. Sair do Painel")
        
        opcao = input("Escolha uma opção: ")
        
        if opcao == "1":
            criar_evento(conexao, usuario['id_us'])
        elif opcao == "2":
            listar_eventos(conexao, usuario['id_us'])
        elif opcao == "3":
            ver_convidados_evento(conexao, usuario['id_us'])  # Chamada da nova função
        elif opcao == "4":
            deletar_evento(conexao, usuario['id_us'])
        elif opcao == "5":
            print("Saindo do painel...")
            break
        else:
            print("Opção inválida.")

def criar_evento(conexao, user_id):
    print("\n--- CRIAR NOVO EVENTO ---")
    nome = input("Nome do Evento: ")
    local = input("Local/Endereço: ")
    descricao = input("Descrição curta: ")

    data_br = input("Data (DD/MM/AAAA): ").strip()
    try:
        dia, mes, ano = data_br.split('/')
        data = f"{ano}-{mes}-{dia}"
    except ValueError:
        print("\n✗ Formato de data inválido! Use o padrão DD/MM/AAAA.")
        return

    horario = input("Horário (HH:MM): ").strip()
    if horario and len(horario) == 5: 
        horario += ":00"
        
    link_maps = input("Link do Google Maps (Opcional - Enter para pular): ")
    
    if not link_maps:
        link_maps = None
        
    link_share = gerar_link_evento(nome)
    
    cursor = conexao.cursor()
    try:
        sql = """
            INSERT INTO pl_events 
            (user_id, nome_events, local_evento, descricao, data_evento, horario, link_maps, link_share) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        valores = (user_id, nome, local, descricao, data, horario, link_maps, link_share)
        cursor.execute(sql, valores)
        conexao.commit()
        
        print("\n✓ Evento criado com sucesso!")
        print(f"🔗 Link único do evento para enviar aos convidados:\n👉 {link_share}")
        
    except Error as e:
        print(f"\n✗ Erro ao criar evento: {e}")
    finally:
        cursor.close()

def listar_eventos(conexao, user_id):
    print("\n--- MEUS EVENTOS CRIADOS ---")
    cursor = conexao.cursor(dictionary=True)
    try:
        sql = "SELECT id_ev, nome_events, data_evento, horario, local_evento, link_share FROM pl_events WHERE user_id = %s"
        cursor.execute(sql, (user_id,))
        eventos = cursor.fetchall()
        
        if not eventos:
            print("Você ainda não criou nenhum evento.")
            return False
        else:
            for ev in eventos:
                print("-" * 40)
                print(f"ID: {ev['id_ev']} | Evento: {ev['nome_events']}")
                print(f"Data: {ev['data_evento']} às {ev['horario']}")
                print(f"Local: {ev['local_evento']}")
                print(f"Link de Convite: {ev['link_share']}")
            print("-" * 40)
            return True
    except Error as e:
        print(f"Erro ao buscar eventos: {e}")
        return False
    finally:
        cursor.close()

# NOVA FUNÇÃO ADICIONADA: VER LISTA DE CONVIVADOS DO EVENTO
def ver_convidados_evento(conexao, user_id):
    tem_eventos = listar_eventos(conexao, user_id)
    if not tem_eventos:
        return
        
    id_evento = input("\nDigite o ID do evento que você deseja ver a lista de convidados: ")
    
    cursor = conexao.cursor(dictionary=True)
    try:
        # Primeiro, garante que o evento pertence ao organizador logado
        sql_verificar = "SELECT nome_events FROM pl_events WHERE id_ev = %s AND user_id = %s"
        cursor.execute(sql_verificar, (id_evento, user_id))
        evento = cursor.fetchone()
        
        if not evento:
            print("\n✗ Evento não encontrado ou você não tem permissão para acessá-lo.")
            return
            
        # Busca os convidados vinculados ao evento selecionado
        sql_guests = "SELECT nome_guest, email_guest, telefone, status_presenca FROM pl_guests WHERE event_id = %s"
        cursor.execute(sql_guests, (id_evento,))
        convidados = cursor.fetchall()
        
        print(f"\n=======================================")
        print(f"👥 LISTA DE CONVIDADOS: {evento['nome_events']}")
        print(f"=======================================")
        
        if not convidados:
            print("Nenhum convidado acessou ou respondeu a este convite ainda.")
        else:
            for g in convidados:
                status = "Não respondido"
                if g['status_presenca'] == 1:
                    status = "✓ Confirmado"
                elif g['status_presenca'] == 0:
                    status = "✗ Recusado"
                
                tel = g['telefone'] if g['telefone'] else "Não informado"
                print(f"Nome: {g['nome_guest']} | E-mail: {g['email_guest']} | Tel: {tel} | Status: {status}")
        print("=======================================")
        
    except Error as e:
        print(f"Erro ao buscar lista de convidados: {e}")
    finally:
        cursor.close()

def deletar_evento(conexao, user_id):
    tem_eventos = listar_eventos(conexao, user_id)
    if not tem_eventos:
        return
        
    id_excluir = input("\nDigite o ID do evento que você deseja APAGAR permanentemente: ")
    confirmacao = input(f"Tem certeza que deseja apagar o evento ID {id_excluir}? (S/N): ").upper()
    
    if confirmacao == 'S':
        cursor = conexao.cursor()
        try:
            sql = "DELETE FROM pl_events WHERE id_ev = %s AND user_id = %s"
            cursor.execute(sql, (id_excluir, user_id))
            conexao.commit()
            if cursor.rowcount > 0:
                print(f"\n✓ Evento ID {id_excluir} deletado com sucesso!")
            else:
                print("\n✗ Evento não encontrado ou permissão negada.")
        except Error as e:
            print(f"\n✗ Erro ao apagar evento: {e}")
        finally:
            cursor.close()

# ===========
# CONVIDADO
# ===========

def painel_convidado(conexao):
    print("\n--- ACESSAR CONVITE DE EVENTO ---")
    link_informado = input("Cole o link único do evento (ex: planora.com/evento/xyz): ").strip()
    
    cursor = conexao.cursor(dictionary=True)
    
    sql_evento = "SELECT * FROM pl_events WHERE link_share = %s"
    cursor.execute(sql_evento, (link_informado,))
    evento = cursor.fetchone()
    
    if not evento:
        print("\n✗ Evento não encontrado! Verifique se o link está correto.")
        cursor.close()
        return

    print(f"\n=======================================")
    print(f"🎉 CONVITE: {evento['nome_events']}")
    print(f"📅 Data: {evento['data_evento']} às {evento['horario']}")
    print(f"📍 Local: {evento['local_evento']}")
    print(f"📝 Descrição: {evento['descricao']}")
    if evento['link_maps']:
        print(f"🗺️ Google Maps: {evento['link_maps']}")
    print(f"=======================================")

    email_convidado = input("\nPara confirmar ou gerenciar sua presença, digite seu e-mail: ").strip()

    sql_guest = "SELECT * FROM pl_guests WHERE event_id = %s AND email_guest = %s"
    cursor.execute(sql_guest, (evento['id_ev'], email_convidado))
    convidado = cursor.fetchone()
    
    if not convidado:
        print("\nIdentificamos que é sua primeira vez acessando este convite. Vamos te registrar:")
        nome_gt = input("Seu nome completo: ")
        telefone_gt = input("Seu telefone (Opcional - Enter para pular): ")
        if not telefone_gt:
            telefone_gt = None
            
        sql_insere_gt = """
            INSERT INTO pl_guests (event_id, nome_guest, telefone, email_guest) 
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql_insere_gt, (evento['id_ev'], nome_gt, telefone_gt, email_convidado))
        conexao.commit()
        
        cursor.execute(sql_guest, (evento['id_ev'], email_convidado))
        convidado = cursor.fetchone()
        print(f"✓ Registro concluído, {nome_gt}!")

    cursor.close()
    
    menu_presenca_convidado(conexao, convidado, evento['nome_events'])


def menu_presenca_convidado(conexao, convidado, nome_evento):
    while True:
        status_atual = "Não respondido"
        if convidado['status_presenca'] == 1:
            status_atual = "✓ Confirmado"
        elif convidado['status_presenca'] == 0:
            status_atual = "✗ Recusado"

        print(f"\n--- GERENCIAR PRESENÇA ({convidado['nome_guest']}) ---")
        print(f"Evento: {nome_evento}")
        print(f"Status Atual: {status_atual}")
        print("1. Confirmar Presença (Vou)")
        print("2. Recusar Presença (Não vou)")
        print("3. Voltar ao Menu Principal")
        
        opcao = input("Escolha uma opção: ")
        cursor = conexao.cursor()
        
        try:
            if opcao == "1":
                sql = "UPDATE pl_guests SET status_presenca = TRUE WHERE id_gt = %s"
                cursor.execute(sql, (convidado['id_gt'],))
                conexao.commit()
                convidado['status_presenca'] = 1
                print("\n✓ Presença CONFIRMADA com sucesso!")
                break  # Sai do loop e volta para o menu principal
                
            elif opcao == "2":
                sql = "UPDATE pl_guests SET status_presenca = FALSE WHERE id_gt = %s"
                cursor.execute(sql, (convidado['id_gt'],))
                conexao.commit()
                convidado['status_presenca'] = 0
                print("\n✗ Presença RECUSADA com sucesso.")
                break  # Sai do loop e volta para o menu principal
                
            elif opcao == "3":
                break
            else:
                print("Opção inválida.")
        except Error as e:
            print(f"Erro ao atualizar presença: {e}")
        finally:
            cursor.close()

# ==========
# MENU 
# ==========
def main():
    conexao = conectar_banco()
    if not conexao:
        print("Não foi possível iniciar o sistema sem conexão com o banco.")
        return

    while True:
        print("\n===============================")
        print("      BEM-VINDO AO PLANORA     ")
        print("===============================")
        print("1. Criar Conta (Organizador)")
        print("2. Fazer Login (Organizador)")
        print("3. Sou um Convidado (Acessar Evento)")
        print("4. Sair")
        
        opcao = input("Escolha uma option: ")
        
        if opcao == "1":
            criar_conta(conexao)
        elif opcao == "2":
            fazer_login(conexao)
        elif opcao == "3":
            painel_convidado(conexao)
        elif opcao == "4":
            print("\nObrigado por usar o Planora! Até logo.")
            conexao.close()
            break
        else:
            print("\nOpção inválida! Tente novamente.")

if __name__ == "__main__":
    main()