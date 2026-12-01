async def test_criar_cliente_normaliza_cpf_cep_e_campos_vazios(conta):
    r = await conta.post("/api/clientes", json={
        "razao_social": "João da Silva",
        "cpf": "12345678901",
        "cnpj": "   ",
        "endereco": "Rua das Flores",
        "numero": "123",
        "complemento": "Sala 4",
        "bairro": "Centro",
        "cidade": "São Paulo",
        "cep": "01001000",
        "estado": "sp",
        "email": "",
    })
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["cpf"] == "123.456.789-01"
    assert data["cnpj"] is None
    assert data["endereco"] == "Rua das Flores"
    assert data["numero"] == "123"
    assert data["complemento"] == "Sala 4"
    assert data["bairro"] == "Centro"
    assert data["cidade"] == "São Paulo"
    assert data["cep"] == "01001-000"
    assert data["estado"] == "SP"
    assert data["email"] is None

    r_upd = await conta.put(f"/api/clientes/{data['id']}", json={
        "numero": "456",
        "complemento": "   ",
        "bairro": "Bela Vista",
    })
    assert r_upd.status_code == 200, r_upd.text
    upd = r_upd.json()
    assert upd["numero"] == "456"
    assert upd["complemento"] is None
    assert upd["bairro"] == "Bela Vista"


async def test_buscar_cliente_por_cpf(conta):
    await conta.criar_cliente(razao_social="Maria Oliveira", cpf="98765432100")
    await conta.criar_cliente(razao_social="Outro Cliente", cpf="11122233344")

    r = await conta.get("/api/clientes", params={"search": "987.654"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["total"] == 1
    assert body["items"][0]["razao_social"] == "Maria Oliveira"
