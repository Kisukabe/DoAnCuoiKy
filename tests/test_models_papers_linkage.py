import pandas as pd

from src.tac_vu_hf.lam_sach import tao_models_papers_linkage


def test_tao_models_papers_linkage():
    models = pd.DataFrame({
        'id': ['model-a', 'model-b', 'model-c'],
        'arxiv_ids': ["['2101.00001']", "['2101.00002', '2101.00003']", '[]'],
    })
    papers = pd.DataFrame({
        'work_id': ['paper-a', 'paper-b', 'paper-c'],
        'arxiv_ids': ["['2101.00001', '2101.00003']", "['2101.00001']", "['2101.99999']"],
    })

    result = tao_models_papers_linkage(models, papers)

    assert result.shape == (3, 4)
    assert result['n_linked_papers'].tolist() == [2, 1, 0]
    assert result['research_status'].tolist() == ['linked', 'linked', 'unlinked']
