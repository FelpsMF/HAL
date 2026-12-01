from core.schemas import carregar_frameworks


def test_carrega_8_frameworks() -> None:
    
    assert len(carregar_frameworks()) == 8