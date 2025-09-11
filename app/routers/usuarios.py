# app/routers/usuarios.py
from fastapi import APIRouter, Depends, HTTPException
from ..models import UsuarioLogin, UsuarioCadastro
from ..auth import get_usuario, gerar_hash, autenticar_usuario, criar_token, get_usuario_atual
from ..database import usuarios
from ..config import ACCESS_TOKEN_EXPIRE_MINUTES
from datetime import timedelta
from ..viacep import buscar_cep


router = APIRouter(prefix="/usuarios", tags=["Usuários"])

@router.get("/test")
def test():
    return {"mensagem": "OK, tudo certo!"}

@router.post("/registro")
def registrar(usuariox: UsuarioCadastro):
#def registrar(usuariox: UsuarioCadastro, usuario=Depends(get_usuario_atual)):
    userData = get_usuario(usuariox.username)
    if userData:
        raise HTTPException(status_code=400, detail='Usuário já existe')
    hash_senha = gerar_hash(usuariox.password)

    dadosCep = buscar_cep(usuariox.cep)
    # chamar o viacep
    # adicionar no insert_one os demais dados
    usuarios.insert_one({
        "username":usuariox.username, 
        "password": hash_senha,
        "cep": usuariox.cep,
        "numero": usuariox.numero,
        "complemento": usuariox.complemento,
        "logradouro": dadosCep["logradouro"],
        "bairro": dadosCep["bairro"],
        "localidade": dadosCep["localidade"],
        "uf": dadosCep["uf"],
        })

    return {"mensagem": "Usuário registrado com sucesso!"} 

@router.post("/login")
def logar(usuario: UsuarioLogin):
    autenticado = autenticar_usuario(usuario.username, usuario.password)

    if not autenticado:
        raise HTTPException(status_code=400, detail='Usuário ou Senha Inválidos')

    access_token = criar_token(
        data={"sub":autenticado["username"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {"token": access_token, "expires": timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)} 

# necessário estar logado para ver a lista de usuários (omite password)
@router.get("/")
def listar_usuarios(usuario=Depends(get_usuario_atual)):
    lista = []
    for user in usuarios.find({}, {"_id":0, "password":0}):
        lista.append(user)
    return lista

# apagar usuário (não pode apagar a si mesmo)
@router.delete("/{username}")
def deletar_usuario(username: str, usuario=Depends(get_usuario_atual)):
    if username == usuario["username"]:
        raise HTTPException(status_code=403, detail="Usuário não pode deletar a si mesmo")
    result = usuarios.delete_one({"username": username})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return {"mensagem": "Usuário deletado com sucesso"}

# editar usuário (não pode editar o username)
@router.put("/{username}")
def editar_usuario(username: str, usuariox: UsuarioCadastro, usuario=Depends(get_usuario_atual)):
    # não pode alterar o username
    if usuariox.username != username:
        raise HTTPException(status_code=400, detail="Não é permitido alterar o username")

    existente = usuarios.find_one({"username": username})
    if not existente:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    # gerar hash da nova senha
    hash_senha = gerar_hash(usuariox.password)

    # buscar dados do CEP
    dadosCep = buscar_cep(usuariox.cep)

    atualizacao = {
        "password": hash_senha,
        "cep": usuariox.cep,
        "numero": usuariox.numero,
        "complemento": usuariox.complemento,
        "logradouro": dadosCep.get("logradouro"),
        "bairro": dadosCep.get("bairro"),
        "localidade": dadosCep.get("localidade"),
        "uf": dadosCep.get("uf"),
    }

    usuarios.update_one({"username": username}, {"$set": atualizacao})
    return {"mensagem": "Usuário atualizado com sucesso"}