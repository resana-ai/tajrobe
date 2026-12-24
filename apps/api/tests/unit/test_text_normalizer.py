from tajrobe_api.services.text_normalizer import (
    index_words,
    normalize_search_query,
    search_expression,
    words_of,
)


def test_normalize_persian_tech_terms():
    assert normalize_search_query("گولنگ") == "go"
    assert normalize_search_query("پایتون") == "python"
    assert normalize_search_query("فرانت اند") == "frontend"
    assert normalize_search_query("بک اند") == "backend"
    assert normalize_search_query("داکر") == "docker"
    assert normalize_search_query("کوبرنتیز") == "kubernetes"


def test_normalize_persian_arabic_characters():
    # Persian Yeh and Kaf normalization
    assert normalize_search_query("كاف") == "کاف"
    assert normalize_search_query("علي") == "علی"
    # Half spaces and extra whitespaces
    assert normalize_search_query("سیستم‌ های   توزیع شده") == "سیستم های توزیع شده"


def test_a_name_inside_another_word_stays():
    assert normalize_search_query("گوگل") == "گوگل"  # not "goگل"
    assert normalize_search_query("سبک معماری") == "سبک معماری"
    assert words_of("C و R") == ["c", "r"]


def test_one_spelling_for_the_index():
    assert set(index_words("سیستم‌های آموزش ۱۲")) == {"سیستم", "های", "سیستمهای", "اموزش", "12"}
    assert {"معمار", "architect"} <= set(index_words("معمار"))


def test_an_expression_is_quoted_and_never_empty():
    assert search_expression("Go كلاس") == "('go') & ('کلاس':*)"
    assert (
        search_expression("گولنگ | '); drop", any_word=True)
        == "(('گولنگ':*) | ('go')) | ('drop':*)"
    )
    assert search_expression("!? ' \\") is None
