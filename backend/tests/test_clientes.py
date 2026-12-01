async def test_criar_cliente_normaliza_cpf_cep_e_campos_vazios(conta):
    r = await conta.post("/api/clientes", json={
        "razao_social": "João da Silva",
        "cpf": "12345678901",
        "cnpj": "   ",
        "cep": "01001000",
        "estado": "sp",
        "email": "",
    })
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["cpf"] == "123.456.789-01"
    assert data["cnpj"] is None
    assert data["cep"] == "01001-000"
    assert data["estado"] == "SP"
    assert data["email"] is None


async def test_buscar_cliente_por_cpf(conta):
    await conta.criar_cliente(razao_social="Maria Oliveira", cpf="98765432100")
    await conta.criar_cliente(razao_social="Outro Cliente", cpf="11122233344")

    r = await conta.get("/api/clientes", params={"search": "987.654"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["total"] == 1
    assert body["items"][0]["razao_social"] == "Maria Oliveira"
