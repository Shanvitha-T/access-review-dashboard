import pytest

from checks import (
    dormant_accounts,
    excess_privilege,
    load,
    orphaned_accounts,
    terminated_with_access,
)


@pytest.fixture(scope="module")
def data():
    return load()


def test_keys_are_unique(data):
    assert data["employees"]["employee_id"].is_unique
    assert data["accounts"]["account_id"].is_unique
    assert not data["accounts"].duplicated(["employee_id", "app_id"]).any()


def test_every_account_has_one_review(data):
    assert set(data["reviews"]["account_id"]) == set(data["accounts"]["account_id"])
    assert data["reviews"]["account_id"].is_unique


def test_review_decisions_are_valid(data):
    assert set(data["reviews"]["decision"]) <= {"Approved", "Revoked", "Pending"}


def test_terminated_with_access_found(data):
    found = terminated_with_access(data)
    assert found["employee_id"].nunique() == 20


def test_orphaned_accounts_found(data):
    assert len(orphaned_accounts(data)) == 15


def test_excess_privilege_found(data):
    assert len(excess_privilege(data)) == 12


def test_dormant_accounts_match_planted(data):
    planted = data_planted_dormant()
    found = {f"{r.employee_id}|{r.app_id}" for r in dormant_accounts(data).itertuples()}
    assert found <= planted                      # nothing unplanted is flagged
    assert len(found) >= 0.9 * len(planted)      # almost all planted ones are found


def data_planted_dormant():
    import pandas as pd

    p = pd.read_csv("data/planted_issues.csv")
    return set(p[p["issue_type"] == "dormant_account"]["key"])