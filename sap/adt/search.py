"""Wraps ADT search functionality"""

from typing import Optional

from sap.adt.objects import ADTObjectReferences
import sap.adt.marshalling


class ADTSearch:
    """ADT Search functionality"""

    def __init__(self, connection):
        self._connection = connection

    def quick_search(self, term: str, max_results: int = 5, object_type: Optional[str] = None) -> ADTObjectReferences:
        """Performs the quick object search

           :param object_type: ADT type code of the searched objects; all types are searched by default.
                               ADT does not return descriptions if the code contains the subtype (e.g. CLAS/OC).
        """

        params = {
            'operation': 'quickSearch',
            'maxResults': max_results,
            'query': term
        }

        if object_type is not None:
            params['objectType'] = object_type

        resp = self._connection.execute('GET', 'repository/informationsystem/search', params=params)

        results = ADTObjectReferences()
        marshal = sap.adt.marshalling.Marshal()
        marshal.deserialize(resp.text, results)

        return results
