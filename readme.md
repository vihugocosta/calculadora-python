# readme.md
```
Estrutura das pastas:

calculadorav6/
| --app/
|  | --__init__.py
|  | --main.py
|  | --config.py
|  | --auth.py
|  | --database.py
|  | --models.py
|  | --routers/
|  |   | -- __init__.py
|  |   | -- calculadora.py
|  |   | -- usuarios.py
|--requirements.txt
|--readme.md


Instruções:

Além deste README, existe também o swagger desta API, basta rodar esta API e abrir em seu navegador de preferência com um (/docs)

A API disponibiliza duas funções principais para sua utilização: Usuarios e Calculadora.

Usuários é responsável por todas as funções relacionadas a gestão dos mesmos.

Use: (/usuarios/{aqui irá o comando})

=== POST ===

/registro - registre um novo usuário com os campos:

"username": "string",  
"password": "string",
"cep": "string",
"numero": "string",
"complemento": "string"

--> Será retornado uma mensagem com o alerta sobre o fracasso ou o sucesso da operação.

/login - logue com um usuário já cadastrado:

Exemplo:
"username": "victor",
"password": "123"

Em caso de sucesso, um token será retornado, use-o para fazer as operações que necessitam de autenticação

=== GET ===

/usuarios - lista os usuarios e os dados (exceto senhas)

=== DELETE ===

/{username} - apaga o usuário relacionado ao username inserido (inválido excluir usuário atual logado)

=== PUT ===

/{username} - permite alterar os dados de um usuário, exceto o username

Use (/calc) para as funções de calculadora (Necessita autenticação!):

/somar
/subtrair
/multiplicar
/dividir
/potencia
/raiz

Os nomes são autoexplicativos para as operações matemáticas que as exercem.

A API possui chamadas para o ViaCEP, assim, será salvo o endereço completo no ato do registro.

Caso queira testar, dê

GET /viacep/cep/{cep}
```