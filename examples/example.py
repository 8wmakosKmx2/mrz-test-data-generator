import pathlib
import sys

# lets `python examples/example.py` run from a fresh clone, no install needed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from mrz_gen import build_mrz

result = build_mrz(
    {'document_type': 'P',
     'issuing_country': 'UTO',
     'surname': 'Eriksson',
     'given_names': 'Anna Maria',
     'document_number': 'L898902C3',
     'nationality': 'UTO',
     'birth_date': '1974-08-12',
     'sex': 'F',
     'expiry_date': '2012-04-15',
     'optional_data': 'ZE184226B'},
    'TD3',
)
print(result)
