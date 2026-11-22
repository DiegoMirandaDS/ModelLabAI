import json

import pytest

from src.dataset_tuning import EJEMPLOS, chequear_balance, ejemplos_sdk, validar_dataset


def test_dataset_balanceado_convertible_al_formato_del_sdk():
    assert validar_dataset(EJEMPLOS) == []
    assert chequear_balance(EJEMPLOS) == {"preparacion": 4, "modelado": 4, "consulta": 4}
    ejemplos = ejemplos_sdk(EJEMPLOS)
    assert len(ejemplos) == 12
    assert json.loads(ejemplos[0].output) == {"intencion": "preparacion"}


def test_detecta_salida_invalida_y_entrada_duplicada():
    repetida = EJEMPLOS[0][0].upper().replace(" ", "  ")
    ejemplos = [*EJEMPLOS, (repetida, {"categoria": "preparacion"})]
    errores = validar_dataset(ejemplos)
    assert any("duplicado" in error for error in errores)
    assert any("output" in error for error in errores)
    with pytest.raises(ValueError, match="text_input duplicado"):
        ejemplos_sdk(ejemplos)
