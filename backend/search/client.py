from algoliasearch_django import algolia_engine

def get_client():
    return algolia_engine.client

def get_index(index_name='cfe_Product'):
    client = get_client()
    return client.init_index(index_name)

def perform_search(query, **kwargs):
    """
    perform_search("hello", categories=["electronics"])
    """
    index = get_index()
    params = {}
    tags = ""
    if "categories" in kwargs:
        categories = kwargs.pop("categories") or []
        if len(categories) != 0:
            params['tagFilters'] = categories
    index_filters = [f"{k}:{v}" for k, v in kwargs.items() if v]
    if len(index_filters) != 0:
        params["facetFilters"] = index_filters
    return index.search(query, params)