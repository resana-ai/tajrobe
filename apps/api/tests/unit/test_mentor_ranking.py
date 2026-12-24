from tajrobe_api.services.mentor_service import calculate_bayesian_rating, calculate_discovery_score


def test_bayesian_rating_zero_reviews():
    # Prior mean m=5.0, C=5
    rating = calculate_bayesian_rating(ratings=[], prior_m=5.0, prior_c=5)
    assert rating == 5.0


def test_bayesian_rating_with_reviews():
    # 5 ratings of 4.0: (5*5.0 + 20.0) / (5 + 5) = 45 / 10 = 4.5
    rating = calculate_bayesian_rating(ratings=[4.0, 4.0, 4.0, 4.0, 4.0], prior_m=5.0, prior_c=5)
    assert rating == 4.5


def test_bayesian_rating_single_bad_review():
    # 1 rating of 1.0: (5*5.0 + 1.0) / (5 + 1) = 26 / 6 = 4.33
    rating = calculate_bayesian_rating(ratings=[1.0], prior_m=5.0, prior_c=5)
    assert round(rating, 2) == 4.33


def test_new_mentor_discovery_rotation():
    # New mentor with < 5 completed sessions should receive cold-start exposure boost
    score_new = calculate_discovery_score(
        bayesian_rating=5.0,
        completed_sessions=1,
        has_verified_email=True,
        has_open_slots=True,
    )
    score_established = calculate_discovery_score(
        bayesian_rating=5.0,
        completed_sessions=20,
        has_verified_email=True,
        has_open_slots=True,
    )
    # Both should have strong visibility
    assert score_new > 0.7
    assert score_established > 0.7
