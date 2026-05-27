from dotenv import load_dotenv
import os
import mysql.connector
from mysql.connector import Error
import base64

load_dotenv()

HOST = os.getenv('MYSQL_HOST', '127.0.0.1')
PORT = int(os.getenv('MYSQL_PORT', '3306'))
USER = os.getenv('MYSQL_USER', 'root')
PASSWORD = os.getenv('MYSQL_PASSWORD', '')
DATABASE = os.getenv('MYSQL_DATABASE', 'controlfinc')

EMAIL_TEST = 'teste@example.com'
PLAIN_PASSWORD = 'senha123'
HASHED_PASSWORD = base64.b64encode(PLAIN_PASSWORD.encode()).decode()


def get_connection():
    return mysql.connector.connect(
        host=HOST,
        port=PORT,
        user=USER,
        password=PASSWORD,
        database=DATABASE
    )


def insert_user(cursor):
    cursor.execute('SELECT id FROM usuarios WHERE email = %s', (EMAIL_TEST,))
    row = cursor.fetchone()
    if row:
        print('Usuário de teste já existe, usando id existente:', row[0])
        return row[0]

    cursor.execute(
        '''
        INSERT INTO usuarios (nome, email, senha, orcamento, data_cadastro, ativo)
        VALUES (%s, %s, %s, %s, NOW(), %s)
        ''',
        ('Usuário Teste', EMAIL_TEST, HASHED_PASSWORD, 2000, 1)
    )
    cursor.execute('SELECT LAST_INSERT_ID()')
    uid = cursor.fetchone()[0]
    print('Usuário de teste inserido com id:', uid)
    return uid


def insert_gastos(cursor, usuario_id):
    gastos = [
        ('Almoço teste', 25.50, 'Alimentação', '2026-05-27'),
        ('Táxi para reunião', 18.75, 'Transporte', '2026-05-26'),
        ('Cinema', 40.00, 'Lazer', '2026-05-25')
    ]

    cursor.execute('SELECT COUNT(*) FROM gastos WHERE usuario_id = %s', (usuario_id,))
    existing = cursor.fetchone()[0]
    if existing >= len(gastos):
        print('Gastos de teste já existentes para este usuário; nenhum gasto novo será inserido.')
        return

    for descricao, valor, categoria, data in gastos:
        cursor.execute(
            '''
            INSERT INTO gastos (usuario_id, descricao, valor, categoria, data, data_criacao)
            VALUES (%s, %s, %s, %s, %s, NOW())
            ''',
            (usuario_id, descricao, valor, categoria, data)
        )
    print('Gastos de teste inseridos para usuário id:', usuario_id)


def show_data(cursor, usuario_id):
    cursor.execute('SELECT * FROM usuarios WHERE id = %s', (usuario_id,))
    print('\nUsuario inserido:')
    for row in cursor.fetchall():
        print(row)

    cursor.execute('SELECT * FROM gastos WHERE usuario_id = %s ORDER BY data_criacao DESC', (usuario_id,))
    print('\nGastos inseridos:')
    for row in cursor.fetchall():
        print(row)


def main():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        conn.start_transaction()

        usuario_id = insert_user(cursor)
        insert_gastos(cursor, usuario_id)

        conn.commit()
        show_data(cursor, usuario_id)

    except Error as e:
        print('Erro ao inserir dados:', e)
        try:
            conn.rollback()
        except Exception:
            pass
    finally:
        try:
            cursor.close()
            conn.close()
        except Exception:
            pass


if __name__ == '__main__':
    main()
