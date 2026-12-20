# Sistema de Biblioteca Comunitária Digital (MVP — Atividade 3)

MVP web desenvolvido em **Python (Flask)**, **SQLite**, **HTML5** e **CSS3** para cadastro, consulta, empréstimo e devolução de livros.

## Estrutura do Projeto
- `app.py`: rotas, regras de negócio e criação/acesso ao banco `biblioteca.db`
- `biblioteca.db`: banco SQLite com tabelas `livros` e `emprestimos`
- `templates/index.html`: interface de cadastro, busca e controle de empréstimos
- `static/style.css`: estilos da interface
- `README.md`: documentação e instruções de execução

## Como Executar
1. Abra o terminal na pasta do projeto (`C:\sistema-biblioteca`).
2. Instale o Flask: `python -m pip install flask`
3. Inicie o servidor: `python app.py`
4. Acesse `http://127.0.0.1:5000` no navegador.

## Regras de Negócio (MVP)
| Código | Regra de Negócio |
| :--- | :--- |
| RN01 | Não permitir campos obrigatórios vazios no cadastro de livros/empréstimos |
| RN02 | Impedir novo empréstimo enquanto o livro estiver indisponível |
| RN03 | Atualizar automaticamente disponibilidade e status na devolução |

Repositório: [https://github.com/StevenOliveira/sistema-biblioteca](https://github.com/StevenOliveira/sistema-biblioteca)
