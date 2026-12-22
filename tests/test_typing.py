from __future__ import annotations

from mdrtool.typing import UpdateParams
import mdrtool.typing as typing_mod


def test_typing_exports_are_defined() -> None:
    assert set(typing_mod.__all__) == {
        'Decoder', 'LinkProtocol', 'Message', 'Query', 'ToggleSpec', 'UpdateParams', 'ValueSpec'
    }
    for name in typing_mod.__all__:
        assert getattr(typing_mod, name) is not None


def test_update_params_typed_dict() -> None:
    params: UpdateParams = {'category_id': 'HP002', 'service_id': 'MDRID295400'}
    assert params['category_id'] == 'HP002'
    assert params['service_id'] == 'MDRID295400'
    assert UpdateParams.__required_keys__ == frozenset({'category_id', 'service_id'})
