import ast
import asyncio
import importlib
import inspect
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterator, List, Tuple

import pytest

from yandex_music import Client

DOCS = Path(__file__).parent.parent / 'docs'
HTTP_METHODS = {'get', 'post', 'put', 'delete'}

Schema = Dict[str, Any]

if not (DOCS / 'openapi_generator').is_dir():
    pytest.skip('генератора нет в sdist', allow_module_level=True)

if sys.version_info < (3, 9):
    pytest.skip('os.PathLike[str] в аннотациях вычисляется с Python 3.9', allow_module_level=True)


@pytest.fixture(scope='module')
def spec() -> Iterator[Schema]:
    sys.path.insert(0, str(DOCS))
    try:
        module: Any = importlib.import_module('openapi_generator.spec')
        yield asyncio.run(module.SpecBuilder().build())
    finally:
        sys.path.remove(str(DOCS))


def operations(spec: Schema) -> List[Tuple[str, str, Schema]]:
    return [(path, method, item) for path, methods in spec['paths'].items() for method, item in methods.items()]


def find(spec: Schema, operation_id: str) -> Schema:
    return next(item for _, _, item in operations(spec) if item['operationId'] == operation_id)


def parameters(operation: Schema) -> Dict[str, Schema]:
    return {item['name']: item for item in operation.get('parameters', []) if 'name' in item}


def body(operation: Schema, media_type: str = 'application/json') -> Schema:
    schema: Schema = operation['requestBody']['content'][media_type]['schema']
    return schema


def result(operation: Schema) -> Schema:
    schema: Schema = operation['responses']['200']['content']['application/json']['schema']
    return schema['properties']['result']


def walk(node: Any) -> Iterator[Schema]:
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def test_committed_spec_is_up_to_date(spec: Schema) -> None:
    committed = (DOCS / 'source' / '_extra' / 'api' / 'openapi.json').read_text(encoding='UTF-8')
    assert json.loads(committed) == spec


def test_references_are_resolved(spec: Schema) -> None:
    for node in walk(spec):
        if '$ref' in node:
            _, section, name = node['$ref'].lstrip('#/').split('/')
            assert name in spec['components'][section]


def test_every_schema_is_used(spec: Schema) -> None:
    used = {node['$ref'] for node in walk(spec) if '$ref' in node}
    assert {f'#/components/schemas/{name}' for name in spec['components']['schemas']} <= used


def test_operations_are_consistent(spec: Schema) -> None:
    items = operations(spec)
    ids = [item['operationId'] for _, _, item in items]
    assert len(ids) == len(set(ids))

    for path, method, item in items:
        assert method in HTTP_METHODS
        in_path = {name for name, value in parameters(item).items() if value['in'] == 'path'}
        assert in_path == set(re.findall(r'{(\w+)}', path))


def test_placeholders_do_not_leak(spec: Schema) -> None:
    text = json.dumps(spec, ensure_ascii=False)
    assert re.search(r'arg\d{4}z|(?<!\d)9000\d{5}(?!\d)|\*args', text) is None


def test_texts_have_no_em_dash(spec: Schema) -> None:
    assert '\u2014' not in json.dumps(spec, ensure_ascii=False)


def test_required_properties_exist(spec: Schema) -> None:
    for node in walk(spec):
        if isinstance(node.get('properties'), dict) and isinstance(node.get('required'), list):
            assert set(node['required']) <= set(node['properties'])


def test_everything_in_requests_is_described(spec: Schema) -> None:
    for path, _, item in operations(spec):
        for name, value in parameters(item).items():
            assert value.get('description', '') != '', (path, name)
        for media in item.get('requestBody', {}).get('content', {}).values():
            for name, value in media['schema'].get('properties', {}).items():
                assert value.get('description', '') != '', (path, name)


def test_query_types(spec: Schema) -> None:
    tracks = parameters(find(spec, 'artists_tracks'))
    assert tracks['page-size']['schema'] == {'type': 'integer', 'format': 'int64'}
    assert tracks['page-size']['required'] is False

    search = parameters(find(spec, 'search'))
    assert search['text']['required'] is True
    assert search['nocorrect']['schema'] == {'type': 'boolean'}


def test_array_serialization(spec: Schema) -> None:
    repeated = parameters(find(spec, 'landing'))['blocks']
    joined = parameters(find(spec, 'clips'))['clipIds']
    assert (repeated['schema']['type'], repeated['explode']) == ('array', True)
    assert (joined['schema']['type'], joined['explode']) == ('array', False)


def test_json_body_types(spec: Schema) -> None:
    schema = body(find(spec, 'rotor_session_new'))
    assert schema['required'] == ['seeds']
    assert schema['properties']['seeds']['type'] == 'array'
    assert schema['properties']['incognito']['type'] == 'boolean'

    plays = body(find(spec, 'plays'))['properties']['plays']
    assert plays['items'] == {'$ref': '#/components/schemas/Play'}


def test_playlist_diff_operations(spec: Schema) -> None:
    form = body(find(spec, 'users_playlists_change'), 'application/x-www-form-urlencoded')
    options = form['properties']['diff']['contentSchema']['items']['anyOf']
    assert {option['properties']['op']['const'] for option in options} == {'insert', 'delete'}


def test_file_upload(spec: Schema) -> None:
    schema = body(find(spec, 'users_playlists_cover_upload'), 'multipart/form-data')
    assert schema['required'] == ['image']


def test_method_with_two_endpoints(spec: Schema) -> None:
    assert result(find(spec, 'users_playlists'))['type'] == 'array'
    assert result(find(spec, 'users_playlists_by_kind')) == {'$ref': '#/components/schemas/Playlist'}


def test_methods_with_shared_endpoint(spec: Schema) -> None:
    operation = find(spec, 'ads_after_track')

    assert operation['x-library-methods'] == ['after_track']
    assert parameters(operation)['types']['schema'] == {'type': 'string'}
    assert {'$ref': '#/components/schemas/AfterTrackAd'} in result(operation)['anyOf']


def test_result_matches_what_library_reads(spec: Schema) -> None:
    assert result(find(spec, 'users_presaves_add')) == {'type': 'string', 'const': 'ok'}
    assert result(find(spec, 'users_likes_tracks'))['properties'] == {
        'library': {'$ref': '#/components/schemas/TracksList'}
    }
    assert result(find(spec, 'plays')) == {}


def test_model_fields(spec: Schema) -> None:
    schemas = spec['components']['schemas']
    assert set(schemas['Images']['properties']) == {'208x208', '300x300'}
    assert schemas['Search']['properties']['tracks']['anyOf'][0] == {'$ref': '#/components/schemas/SearchResultTrack'}
    assert schemas['Artist']['properties']['name']['type'] == ['string', 'null']
    assert 'type' not in schemas['Like']['properties']


def test_always_sent_fields_are_explained(spec: Schema) -> None:
    operation = find(spec, 'request_device_code')
    form = body(operation, 'application/x-www-form-urlencoded')
    assert form['required'] == ['client_id', 'device_id', 'device_name']
    assert all('поле отправляется всегда' in item['description'] for item in form['properties'].values())
    assert 'отправляется всегда' not in parameters(find(spec, 'search'))['text']['description']


def test_oauth_samples_do_not_need_token(spec: Schema) -> None:
    for name in ('request_device_code', 'poll_device_token'):
        assert all('TOKEN' not in sample['source'] for sample in find(spec, name)['x-codeSamples'])
    assert "Client('TOKEN')" in find(spec, 'search')['x-codeSamples'][0]['source']


def test_oauth_endpoints_use_own_server(spec: Schema) -> None:
    operation = find(spec, 'request_device_code')
    schema = operation['responses']['200']['content']['application/json']['schema']
    assert operation['security'] == []
    assert schema == {'$ref': '#/components/schemas/DeviceCode'}


def test_path_parameters_are_camel_case(spec: Schema) -> None:
    assert '/metatags/{metatagId}' in spec['paths']
    assert [path for path in spec['paths'] if re.search(r'{\w*_\w*}', path) is not None] == []


def test_code_samples_match_signatures(spec: Schema) -> None:
    for path, _, item in operations(spec):
        for sample in item['x-codeSamples']:
            tree = ast.parse(sample['source'], mode='exec', type_comments=False)
            statement = tree.body[-1]
            assert isinstance(statement, ast.Expr)
            call = statement.value.value if isinstance(statement.value, ast.Await) else statement.value
            assert isinstance(call, ast.Call)
            assert isinstance(call.func, ast.Attribute)
            names = {keyword.arg: ... for keyword in call.keywords if keyword.arg is not None}
            signature = inspect.signature(getattr(Client, call.func.attr))
            assert set(names) <= set(signature.parameters), path
            _ = signature.bind(None, **names)


def test_code_sample_shows_optional_arguments(spec: Schema) -> None:
    source = find(spec, 'metatag')['x-codeSamples'][0]['source']
    assert 'tracks_count=...,' in source
    assert "tracks_sort_by='popular'," in source
    assert 'with_likes_count=True,' in source
    assert 'chart_option' not in find(spec, 'chart')['x-codeSamples'][0]['source']
    assert 'chart_option' in find(spec, 'chart_by_chart_option')['x-codeSamples'][0]['source']
